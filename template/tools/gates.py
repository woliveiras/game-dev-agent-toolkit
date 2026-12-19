#!/usr/bin/env python3
"""Run Godot project checks from the terminal or CI."""
import argparse
import configparser
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from checks import catalog_checks, inventory, local_path, review_items, script_boundaries
from engine import Blocked, EngineError, ImportDiagnostics, call, confined_editor, executable, result_marker
from visual import approve, capture_sequence, visual_gate, write_json

GATES = ("Asset validation", "Playground coverage", "Component testing", "Integration testing",
         "Visual validation", "Project health", "Production isolation", "Human review")
COMMANDS = {
    "quality-gate": range(1, 9), "validate": range(1, 9), "validate-assets": (1, 2),
    "validate-ui": (2, 3, 6), "test": (3, 4), "test-unit": (3,), "test-integration": (4,),
    "test-visual": (5,), "screenshots": (5,), "health": (6,), "candidate": (7,), "production": (7,), "review": (8,),
}
PRIORITY = {"SKIPPED": 0, "PASS": 1, "PENDING_REVIEW": 2, "BLOCKED": 3, "FAIL": 4}
EXIT_CODES = {"PASS": 0, "SKIPPED": 0, "FAIL": 1, "BLOCKED": 2, "PENDING_REVIEW": 3}
LAB_ALIASES = {"ui": "components"}


class Result:
    def __init__(self, number):
        self.id = number
        self.name = GATES[number - 1]
        self.status = "PASS"
        self.items = []
        self.evidence = []
        self.duration_seconds = 0

    def record(self, status, message):
        self.status = max((self.status, status), key=PRIORITY.get)
        self.items.append(message)

    def artifact(self, run, path):
        self.evidence.append(path.relative_to(run.root).as_posix())


class Run:
    def __init__(self, args):
        self.args = args
        self.root = Path(args.project).resolve()
        if not (self.root / "project.godot").is_file():
            raise ValueError(f"No project.godot in {self.root}.")
        self.reports = self.root / ".game-dev/reports"
        self.logs = None
        self.import_failure = None
        self.import_done = False
        self.log_paths = []

    @property
    def policy(self):
        return json.loads((self.root / "tools/validation.json").read_text())

    @property
    def catalog(self):
        return json.loads((self.root / "playgrounds/catalog.json").read_text())

    def engine(self, label, args, project=True):
        binary = executable()
        if self.logs is None:
            self.reports.mkdir(parents=True, exist_ok=True)
            self.logs = Path(tempfile.mkdtemp(prefix="run-", dir=self.reports))
        log = self.logs / (label + ".log")
        self.log_paths.append(log)
        return call(binary, (["--path", str(self.root)] if project else []) + args,
                    self.root, log, self.args.timeout)

    marker = staticmethod(result_marker)

    def import_project(self):
        # A cold editor can load configured translations before importing their CSV.
        settings = (self.root / "project.godot").read_text()
        missing = {}
        for uri in re.findall(r'"(res://[^"\n]+[.]translation)"', settings):
            path = local_path(self.root, uri)
            if not path.exists() and path.with_suffix("").with_suffix(".csv").is_file():
                missing[uri] = path
        args = ["--headless", "--import"]
        try:
            self.engine("import", args)
        except ImportDiagnostics as exc:
            allowed = set()
            for uri, path in missing.items():
                if path.is_file() and path.stat().st_size:
                    allowed.update((f"ERROR: Cannot open file '{uri}'.",
                                    f"ERROR: Failed loading resource: {uri}."))
            if not exc.errors or not allowed.issuperset(exc.errors):
                raise
            print("Verifying newly generated CSV translations with a second import. See import.log.")
            self.engine("import-verify", args)

    def do_import(self):
        if not self.import_done:
            self.import_done = True
            try:
                self.import_project()
            except (Blocked, EngineError) as exc:
                self.import_failure = exc
        if self.import_failure:
            raise self.import_failure

    def native(self, mode, result):
        self.do_import()
        text = self.engine("test-" + mode, ["--headless", "--script", "res://tests/run.gd", "--", mode])
        skipped = re.findall(r"^HARNESS_SKIPPED (.+)$", text, re.MULTILINE)
        if mode in ("components", "integration") and len(skipped) == 1 and "HARNESS_CHECKS " not in text:
            result.status = "SKIPPED"
            result.items.extend(skipped)
            suite = "unit" if mode == "components" else "integration"
            if suite in self.args.require_tests:
                result.record("BLOCKED", f"Required suite tests/{suite}.gd did not run.")
            result.items.append("Run any standalone project tests separately.")
            for script in sorted((self.root / "tests").glob("*.gd")):
                if script.name not in {"run.gd", "harness.gd"} and not script.is_symlink() and script.is_file():
                    if re.search(rb"(?m)^extends[ \t]+SceneTree\b", script.read_bytes()[:4096]):
                        result.items.append(f"Possible standalone entry point (not run): tests/{script.name}")
            return
        counts = re.findall(r"^HARNESS_CHECKS (\d+)$", text, re.MULTILINE)
        if len(counts) != 1 or int(counts[0]) < 1:
            raise EngineError(f"No completed assertions for {mode}.")
        result.items.append(f"{mode}: {counts[0]} native checks")
        suite = {"components": "unit", "integration": "integration"}.get(mode)
        if suite in self.args.require_tests and f"HARNESS_SUITE {suite}" not in text.splitlines():
            result.record("BLOCKED", f"Required suite tests/{suite}.gd did not report assertions.")

    def production(self, result):
        policy = self.policy
        self.do_import()
        audit = self.marker(self.engine("boundaries", ["--headless", "--script", "res://tools/audit.gd",
                                                       "--", json.dumps(policy)]), "AUDIT")
        boundary_errors = script_boundaries(self.root, policy, audit["required"])
        boundary_errors.extend(audit["errors"])
        result.items.extend(audit["checked"])
        if boundary_errors:
            for item in boundary_errors:
                result.record("FAIL", item)
            return
        preset = self.args.preset or policy["export_preset"]
        preset_file = self.root / "export_presets.cfg"
        if not preset_file.exists():
            raise Blocked("Configure a production export preset in export_presets.cfg.")
        presets = configparser.ConfigParser(interpolation=None, strict=False)
        presets.read(preset_file)
        if not any(presets.get(s, "name", fallback="").strip('"') == preset for s in presets.sections()):
            raise Blocked(f"Production preset {preset!r} missing. Select the project's preset via --preset.")
        filename = self.args.export_filename or policy["export_filename"]
        if not filename or Path(filename).name != filename or filename in {".", ".."}:
            raise ValueError("export_filename must be a plain filename for the selected target.")
        with tempfile.TemporaryDirectory(prefix="game-release-", dir=self.logs if confined_editor() else None) as tmp:
            output = Path(tmp) / filename
            self.engine("export-release", ["--headless", "--export-release", preset, str(output)])
            if not output.is_file() or output.stat().st_size == 0:
                raise EngineError("Export finished without the requested release artifact.")
            pack = output.with_suffix(".pck")
            if not pack.is_file():
                raise Blocked("Release exported; inspection requires an external PCK. Configure a non-embedded release preset.")
            dev_dirs = tuple("res://" + folder + "/" for folder in policy["development_roots"])
            registered = {row["path"] for row in self.catalog["assets"]}
            registered.update(row["scene"] for kind in ("components", "screens", "assets") for row in self.catalog[kind])
            expected = sorted(set(audit["required"]) | {uri for uri in registered if not uri.startswith(dev_dirs)})
            inspected = self.marker(self.engine("inspect-pack", ["--headless", "--main-pack", str(pack),
                "--script", str(self.root / "tools/inspect_pack.gd"), "--", *expected], project=False), "PACK")
            if not inspected["files"] or not inspected["main"]:
                raise EngineError("The release PCK contains no inspectable game.")
            root_tooling = {"res://AGENTS.md", "res://CLAUDE.md", "res://GEMINI.md",
                            "res://.github/copilot-instructions.md", "res://README.md", "res://game-dev", "res://export_presets.cfg"}
            leaked = [s for s in inspected["files"] if s.startswith(dev_dirs) or s in root_tooling]
            # Imported binary paths may survive even when the source path is absent.
            imported_hashes = {hashlib.md5(uri[:-len(".import")].encode()).hexdigest() for uri in
                               inventory(self.root, policy["development_roots"], {".import"})}
            leaked.extend(p for p in inspected["files"] if p.startswith("res://.godot/imported/")
                          and any(digest in p for digest in imported_hashes))
            for path in leaked:
                result.record("FAIL", f"Development content shipped: {path}")
            for path in inspected["missing"]:
                result.record("FAIL", f"Required production resource missing from release: {path}")
            manifest = self.logs / "production.json"
            write_json(manifest, {"preset": preset, "release_files": sorted(p.name for p in Path(tmp).iterdir()),
                                  "pck_sha256": hashlib.sha256(pack.read_bytes()).hexdigest(), **inspected})
            result.artifact(self, manifest)
            if self.args.command == "candidate" and result.status == "PASS":
                from candidate import retain, verify
                section = next(s for s in presets.sections() if presets.get(s, "name", fallback="").strip('"') == preset)
                version = self.engine("version", ["--version"], project=False).strip()
                retained = retain(Path(tmp), self.args.output, self.root, {
                    "revision": self.args.revision, "game_version": self.args.game_version,
                    "preset": preset, "target": presets.get(section,"platform",fallback="").strip('"'),
                    "entry": filename, "godot": version, "template": "verify against editor or document custom template",
                    "licenses": "review separately", "build": "export-release",
                    "preset_sha256": hashlib.sha256(preset_file.read_bytes()).hexdigest()})
                print("Candidate SHA-256:", verify(retained)["identity"])
            result.items.append(f"Exported {preset!r}; inspected {len(inspected['files'])} PCK entries and loaded {inspected['main']}.")

    def check(self, number, result):
        if number in (1, 2):
            items, errors = catalog_checks(self.root, self.catalog, self.policy, coverage=number == 2)
            result.items.extend(items)
            for item in errors:
                result.record("FAIL", item)
            if number == 1 and not errors:
                if self.catalog["assets"]:
                    self.native("assets", result)
                else:
                    result.status = "SKIPPED"
                    result.items.append("No assets registered. Playground coverage checks the asset directories.")
        elif number in (3, 4, 6):
            self.native({3: "components", 4: "integration", 6: "health"}[number], result)
        elif number == 5:
            capture_only = self.args.command == "screenshots"
            visual_gate(self, result, capture_only)
            if capture_only and result.status == "PASS":
                result.status = "SKIPPED"
                result.items.append("Candidates captured. Visual comparison was outside this command.")
        elif number == 7:
            self.production(result)
        else:
            if not self.catalog["assets"] and not self.catalog.get("reviews"):
                result.status = "SKIPPED"
                result.items.append("No assets or project decisions awaiting review.")
                return
            pending = review_items(self.root, self.catalog)
            for message in pending:
                result.record("PENDING_REVIEW", message)
            result.items.append(f"Checked {len(self.catalog['assets'])} asset review records and {len(self.catalog.get('reviews', []))} project reviews.")

    def execute(self):
        results = []
        requested = COMMANDS[self.args.command]
        for number in range(1, 9):
            result = Result(number)
            results.append(result)
            if number not in requested:
                result.status = "SKIPPED"
                result.items.append("Outside the selected command.")
                continue
            start = time.monotonic()
            before = len(self.log_paths)
            try:
                self.check(number, result)
            except Blocked as exc:
                result.record("BLOCKED", str(exc))
            except (EngineError, OSError, KeyError, TypeError, ValueError, configparser.Error) as exc:
                result.record("FAIL", str(exc))
            result.duration_seconds = round(time.monotonic() - start, 3)
            for path in self.log_paths[before:]:
                if path.exists():
                    result.artifact(self, path)
            print(f"{number}. {result.name}: {result.status}", flush=True)
            if result.status != "PASS" or self.args.command == "screenshots":
                for item in result.items:
                    print("   " + item)
        status = max((r.status for r in results), key=PRIORITY.get)
        if self.args.command == "screenshots" and status == "SKIPPED" and any(
                path.endswith(".png") for path in results[4].evidence):
            status = "PASS"  # The capture job completed; the comparison gate is still skipped.
        report = {"command": self.args.command, "status": status, "gates": [vars(r) for r in results]}
        write_json(self.reports / "latest.json", report)
        if self.logs:
            write_json(self.logs / "report.json", report)
        print("Report: .game-dev/reports/latest.json")
        return EXIT_CODES[status]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["frame-budget"]:
        from frame_budget import main as frame_main
        return frame_main(argv[1:])
    if argv[:1] == ["video"]:
        from video import main as video_main
        return video_main(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__, epilog="See also ./game-dev frame-budget --help and ./game-dev video --help.")
    parser.add_argument("command", nargs="?", default="quality-gate",
                        choices=[*COMMANDS, "verify-candidate", "capture-sequence", "doctor", "playground", "approve-baseline"])
    parser.add_argument("lab", nargs="?", help="Registered lab ID, or hub.")
    parser.add_argument("--project", default=Path(__file__).resolve().parents[1], help="Godot project root.")
    parser.add_argument("--case", help="Single visual fixture ID for screenshots, test-visual or approval.")
    parser.add_argument("--reviewer", help="Human who explicitly approved these exact pixels.")
    parser.add_argument("--sha256", help="Digest of the reviewed candidate.")
    parser.add_argument("--fixture", help="Open a playground on a named fixture.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--game-version")
    parser.add_argument("--preset", help="Existing production export preset.")
    parser.add_argument("--export-filename", help="Filename expected by the target, such as index.html.")
    parser.add_argument("--require-tests", action="append", default=[], choices=("unit", "integration"),
                        help="Block if the selected registered suite skips. Repeat for both.")
    parser.add_argument("--timeout", type=int, default=120, help="Maximum seconds per non-interactive Godot process.")
    parser.add_argument("--duration", type=float, default=1, help="Sequence duration in seconds")
    parser.add_argument("--fps", type=int, default=30, help="Sequence frames per second")
    args = parser.parse_args(argv)
    for suite in args.require_tests:
        if (3 if suite == "unit" else 4) not in COMMANDS.get(args.command, ()):
            parser.error(f"{args.command} does not run {suite} tests.")
    if args.timeout <= 0 or (args.case and args.command not in ("approve-baseline", "screenshots", "test-visual", "capture-sequence")):
        parser.error("Use a positive timeout and select cases only for visual subcommands.")
    try:
        if args.command == "verify-candidate":
            from candidate import verify
            if not args.manifest:
                parser.error("Provide --manifest and optionally --sha256 from your trusted record.")
            print("Verified SHA-256:", verify(args.manifest, args.sha256)["identity"])
            return 0
        if args.command == "candidate" and not (args.output and args.revision and args.game_version):
            parser.error("Provide --output, --revision and --game-version.")
        run = Run(args)
        if args.command == "capture-sequence":
            print(capture_sequence(run))
            return 0
        if args.command == "doctor":
            with tempfile.TemporaryDirectory() as logs:
                text = call(executable(), ["--version"], run.root, Path(logs) / "version.log",
                            args.timeout).strip()
            print(f"Godot editor: {text}\nPython: {sys.version.split()[0]}\nProject: {run.root.name}")
            return 0
        if args.command == "approve-baseline":
            approve(run)
            return 0
        if args.command == "playground":
            lab_id = LAB_ALIASES.get(args.lab, args.lab) or "hub"
            scene = "res://playgrounds/hub.tscn" if lab_id == "hub" else next(
                (lab["scene"] for lab in run.catalog["labs"] if lab["id"] == lab_id), "")
            if not scene or not local_path(run.root, scene).is_file():
                raise ValueError(f"Unknown or missing playground: {lab_id}")
            run.do_import()
            options = ["--", "--fixture=" + args.fixture] if args.fixture else []
            return subprocess.call([executable(), "--path", str(run.root), scene, *options])
        return run.execute()
    except Blocked as exc:
        print("BLOCKED:", exc, file=sys.stderr)
        return 2
    except (EngineError, OSError, ValueError, KeyError, TypeError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
