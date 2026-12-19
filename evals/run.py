#!/usr/bin/env python3
"""Exercise installed skills through a local Codex CLI in disposable projects."""

import argparse
from datetime import datetime, timezone
from functools import partial
import json
import os
import re
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import adaptation
import beacon
import continuity
import delivery
import routes
import iteration
import presentation
import systems
import shipping
import slice_trial
import lifecycle
import guidance
import pause_keyboard
from native_eval import require_sandbox
from cases import PROMPTS, ROOT, SKILLS, digest, godot_binary, grade, prepare


CREATOR = {
    "feedback-review": (adaptation.FEEDBACK, "game-planner"),
    "timing-review": (adaptation.TIMING, "game-video-reference"),
    "lifecycle": (lifecycle.START, "game-docs"),
    **{name: adaptation.STEPS[steps[0]] for name, steps in adaptation.ORDERS.items()},
    "technical-brief": (continuity.BRIEF, "game-planner"),
    "milestone": (continuity.MILESTONE, "game-planner"),
    "decision-conflict": (continuity.CONFLICT, "game-docs"),
    "visual-family": (continuity.ART, "game-asset-development"),
    "first-game": (continuity.NOVICE, "game-planner"),
    "resume": (continuity.RESUME, "game-docs"),
    "session-review": (continuity.REVIEW, "game-docs"),
}


def invoke(command, work, evidence, prompt, timeout):
    stdout = evidence / "events.jsonl"
    with stdout.open("w") as events, (evidence / "codex.stderr").open("w") as errors:
        process = subprocess.Popen(command, cwd=work, stdin=subprocess.PIPE, stdout=events,
                                   stderr=errors, text=True, start_new_session=True)
        try:
            process.communicate(prompt, timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            raise TimeoutError(f"Codex did not complete within {timeout} seconds")
    return process.returncode


def creator_source(case, label, skill):
    path = f"skills/{skill}/SKILL.md"
    if case == "lifecycle" and label == "start":
        return subprocess.check_output(["git", "show", f"{lifecycle.BASE}:{path}"],
                                       cwd=ROOT, text=True).strip()
    return (ROOT / path).read_text().strip()


def observed_turn(path, skill, work=None, directory=".agents/skills"):
    name = f"{directory}/{skill}/SKILL.md"
    expected = (ROOT / "skills" / skill / "SKILL.md").read_text().strip()
    completed, source, _ = observed_document(path, name, expected, work)
    return completed, source


def literal_skill_loop(request):
    """Recognize a standalone local cat loop without evaluating shell expressions."""
    wrapper = re.fullmatch(r"(?:/bin/)?(?:ba|z)?sh -lc '([^']+)'", request)
    command = wrapper[1] if wrapper else request
    match = re.fullmatch(
        r'for ([a-zA-Z_]\w*) in ([a-z0-9-]+(?: +[a-z0-9-]+)*); do '
        r'cat "\.agents/skills/\$\1/SKILL\.md"; done', command)
    if not match:
        return request
    return " ".join(f".agents/skills/{name}/SKILL.md" for name in match[2].split())


def literal_nested_read(request):
    """Resolve a single relative cd and literal cat arguments without running the shell."""
    wrapper = re.fullmatch(r"""(?:/bin/)?(?:ba|z)?sh -lc (['"])(.+)\1""", request)
    command = wrapper[2] if wrapper else request
    match = re.fullmatch(r"cd ([a-zA-Z0-9_./-]+) *(?:&&|;) +cat ([a-zA-Z0-9_./{}, -]+)", command)
    if not match:
        return request
    folder, *files = [Path(name) for name in [match[1], *match[2].split()]]
    if any(path.is_absolute() or ".." in path.parts for path in [folder, *files]):
        return request
    return " ".join((folder / path).as_posix() for path in files)


def literal_project_reads(request, work):
    """Expand only bounded literal paths. Never evaluate captured shell input."""
    wrapper = re.fullmatch(r"""(?:/bin/)?(?:ba|z)?sh -lc (['"])(.+)\1""", request)
    cmd = wrapper[2] if wrapper else request
    if wrapper and wrapper[1] == '"':
        cmd = cmd.replace(r"\\;", r"\;")
    root = r"(?:\.agents/skills|handbook)/[a-z0-9-]+"
    prefix = r"(?:^|;\s*)"
    paths = []
    grouped = prefix + r"cat \.agents/skills/game-\{([a-z0-9-]+(?:,[a-z0-9-]+)+)\}/SKILL\.md(?=\s|;|$)"
    for names in re.findall(grouped, cmd):
        paths.extend(f".agents/skills/game-{name}/SKILL.md" for name in names.split(","))
    member = r"(?:SKILL\.md|references/[a-z0-9-]+\.md)"
    # Ignore literal Markdown operands before the group. Never resolve them as evidence.
    cat = prefix + r"cat (?:[A-Za-z0-9_./-]+\.md +)*"
    for base, item in ((root + "/", member), (r"\.agents/skills/", rf"[a-z0-9-]+/{member}")):
        brace = cat + rf"({base})\{{({item}(?:,{item})+)\}}(?=\s|;|$)"
        for folder, names in re.findall(brace, cmd):
            paths.extend(folder + name for name in names.split(","))
    loop = (prefix + r"for f in ([a-z0-9-]+(?: [a-z0-9-]+)*); do file=(" + root +
            r'/references/)\$f\.md; if test -f "\$file"; then cat "\$file"; fi; done(?=;|$)')
    for names, folder in re.findall(loop, cmd):
        paths.extend(folder + name + ".md" for name in names.split())
    find = prefix + rf"find ({root}) -name ([a-z0-9-]+\.md) -exec cat \{{\}} \\;(?=\s|;|$)"
    if work:
        for folder, name in re.findall(find, cmd):
            base = work / folder
            target = base / "references" / name
            if (not base.is_symlink() and not target.is_symlink() and target.is_file()
                    and target.resolve().is_relative_to(work.resolve())
                    and list(base.rglob(name)) == [target]):
                paths.append(target.relative_to(work).as_posix())
    return " ".join([request, *paths])


def observed_document(path, local_name, expected, work):
    completed = False
    source = None
    attempted = False
    paths = [r"(?:\./)?" + re.escape(local_name)]
    if work:
        paths.append(re.escape(str(work / local_name)))
    local_path = re.compile(r"(?<![\w./-])(?:" + "|".join(paths) + r")(?![\w./-])")
    for line in path.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "turn.completed":
            completed = True
        item = event.get("item", {})
        if event.get("type") != "item.completed":
            continue
        if item.get("type") == "command_execution":
            request = item.get("command", "")
            content = item.get("aggregated_output", "")
            kind = "project shell read"
        elif item.get("type") == "mcp_tool_call" and "read" in str(item.get("tool", "")).lower():
            request = json.dumps(item.get("arguments", {}))
            response = item.get("result") or {}
            blocks = response.get("content", []) if isinstance(response, dict) else []
            content = "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict))
            kind = "project tool read"
        else:
            continue
        # Expand literal project skill and reference lists without executing commands.
        if kind == "project shell read":
            request = literal_project_reads(literal_nested_read(literal_skill_loop(request)), work)
            for folder, suffix in ((r"(?:\.agents/skills|handbook)/", r"/SKILL\.md"),
                                   (r"\.agents/skills/[a-z0-9-]+/references/", r"\.md")):
                pattern = rf"(?<![\w./-])((?:[\w.-]+/)*{folder})" + r"\{([a-z0-9-]+(?:,[a-z0-9-]+)+)\}" + rf"({suffix})(?![\w./-])"
                request = re.sub(pattern, lambda m: " ".join(m[1] + n + m[3] for n in m[2].split(",")), request)
        if local_path.search(request):
            attempted = True
            if expected in content:
                source = kind
        elif (Path(local_name).name in request or expected in content or
              (local_name == beacon.REFERENCE and any(line in content for line in expected.splitlines() if line.strip()))):
            attempted = True
    return completed, source, attempted


def verdict(checks, skill_read):
    if not checks or not all(check["pass"] for check in checks):
        return "FAIL"
    return "PASS" if skill_read else "BLOCKED"


def record_artifacts(work, evidence):
    for name in ("findings.json", "handoff.json", "release-decision.json", "bin/calls.jsonl", "Current Game/.game-dev/manifest.json",
                 "playgrounds/catalog.json", ".game-dev/reports/latest.json",
                 "Current Game/.game-dev/reports/latest.json"):
        path = work / name
        if path.is_file() and not path.is_symlink():
            artifact = evidence / "observed" / name
            artifact.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, artifact)


def run_case(case, args, cli, caps, out, discovery_error=None, variant=None):
    name = f"{case}-{variant}" if variant else case
    evidence = out / name
    evidence.mkdir()
    started = time.monotonic()
    result = {"case": case, "status": "BLOCKED", "assertions": [], "evidence": name}
    paired = shipping if case in shipping.PROMPTS else systems if case in systems.PROMPTS else (presentation if case in presentation.PROMPTS else iteration)
    if case in paired.PROMPTS:
        prompt = paired.PROMPTS[case]
        result["variant"] = variant
    elif case in routes.PROMPTS:
        prompt = routes.PROMPTS[case]
        result["variant"] = variant
    elif case == delivery.NAME:
        prompt = delivery.PROMPT
        result["variant"] = variant
    elif case in guidance.PAIRS:
        prompt, skill, judge = guidance.PAIRS[case]
        result["variant"] = variant
    elif case in CREATOR:
        prompt, skill = CREATOR[case]
        make_game = {"feedback-review": adaptation.feedback_game,
                     "timing-review": adaptation.timing_game,
                     "lifecycle": lifecycle.prepare, **dict.fromkeys(adaptation.ORDERS, adaptation.prepare),
                     "technical-brief": continuity.workshop_game,
                     "milestone": continuity.milestone_game,
                     "first-game": continuity.workshop_game, "visual-family": continuity.art_game,
                     "decision-conflict": continuity.conflict_game}.get(case, continuity.prepare)
    elif variant:
        prompt = beacon.PROMPTS[case]
        make_game = partial(beacon.prepare, candidate=variant == "candidate")
        evaluate = partial(beacon.grade, case, cli=cli)
        result["variant"] = variant
    elif case == pause_keyboard.NAME:
        prompt = pause_keyboard.PROMPT
        make_game = partial(pause_keyboard.prepare, faulty=True)
        evaluate = partial(pause_keyboard.grade, cli=cli)
    else:
        prompt = PROMPTS[case]
        make_game = partial(prepare, case)
        evaluate = partial(grade, case)
    (evidence / "prompt.txt").write_text(prompt)
    try:
        if discovery_error:
            raise RuntimeError(discovery_error)
        if not cli:
            raise FileNotFoundError("Codex CLI was not found")
        if not all(flag in caps for flag in ("--json", "--sandbox", "--skip-git-repo-check")):
            raise RuntimeError("The installed CLI lacks required exec capabilities. Inspect codex exec --help.")
        if case.startswith("setup-") and not os.access(ROOT / "bin" / "setup-game", os.X_OK):
            raise FileNotFoundError("The toolkit setup executable is missing")
        if case == "ui-story" and not godot_binary():
            raise FileNotFoundError("Godot is required to exercise the real gallery")
        if (variant and case not in guidance.PAIRS) or case in (pause_keyboard.NAME, "first-game", "lifecycle"):
            require_sandbox(cli)
        with tempfile.TemporaryDirectory(prefix="game skill eval ") as directory:
            work = Path(directory).resolve()
            if case in guidance.PAIRS or case == delivery.NAME or case in routes.PROMPTS or case in paired.PROMPTS:
                if not all(flag in caps for flag in ("--ignore-user-config", "--ephemeral")):
                    raise RuntimeError("The guidance comparison needs ephemeral runs without user config.")
                if case in paired.PROMPTS:
                    before, result["common_sha256"] = paired.prepare(work, case, variant)
                    if case in iteration.EXPERIMENTS and iteration.times(cli, work, evidence, "baseline") != [8, 5, 10]:
                        raise RuntimeError("Unexpected baseline")
                elif case in routes.PROMPTS:
                    before, result["common_sha256"] = routes.prepare(work, case, variant)
                elif case in guidance.PAIRS:
                    before, result["common_sha256"] = guidance.prepare(case, work, variant)
            else:
                before = make_game(work)
            command = [cli, "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "--json",
                       "-c", 'approval_policy="never"']
            for option in ("--ephemeral", "--ignore-user-config"):
                if option in caps:
                    command.append(option)
            if args.local_provider:
                if "--oss" not in caps or "--local-provider" not in caps:
                    raise RuntimeError("The installed CLI lacks local-provider support.")
                command.extend(["--oss", "--local-provider", args.local_provider])
            if args.model:
                command.extend(["--model", args.model])
            command.append("-")
            if case == delivery.NAME:
                delivery.evaluate(work, variant, cli, evidence, result,
                                  partial(invoke, command, timeout=args.timeout), observed_document)
                result["status"] = verdict(result["assertions"], result["routing_status"] == "PASS")
                return result
            if case in CREATOR:
                reads = result["reads"] = {}

                def turn(label, request, required):
                    folder = evidence / label
                    folder.mkdir()
                    (folder / "prompt.txt").write_text(request)
                    code = invoke(command, work, folder, request, args.timeout)
                    events = folder / "events.jsonl"
                    completed, source, _ = observed_document(
                        events, f".agents/skills/{required}/SKILL.md",
                        creator_source(case, label, required), work)
                    if code or not completed:
                        raise RuntimeError(f"Codex could not complete {label}. See its event stream.")
                    reads[label] = source
                    return events

                original = (work / "DESIGN.md").read_text() if case == "session-review" else None
                events = turn("start", prompt, skill)
                try:
                    if case == "feedback-review":
                        checks = adaptation.feedback_checks(continuity.answer(events))
                        checks.append({"assertion": "read only", "pass": adaptation.snapshot(work) == before})
                        ref = "skills/game-planner/references/playtest.md"
                        _, reads["playtest"], _ = observed_document(
                            events, ".agents/" + ref, (ROOT / ref).read_text().strip(), work)
                    elif case == "timing-review":
                        checks = adaptation.grade_timing(work, before, events)
                    elif case == "lifecycle":
                        checks = lifecycle.sequence(work, before, turn, cli, evidence)
                    elif case in adaptation.ORDERS:
                        checks = adaptation.sequence(case, work, before, events, turn)
                    elif case == "first-game":
                        checks = continuity.workshop_sequence(work, before, events, turn, cli, evidence)
                    elif case == "technical-brief":
                        checks = continuity.grade_brief(work, before, events)
                    elif case == "milestone":
                        checks = continuity.grade_milestone(work, before, events)
                    elif case == "decision-conflict":
                        checks = continuity.grade_conflict(work, before, events)
                    elif case == "visual-family":
                        checks = continuity.grade_art(work, before, events)
                    elif case == "resume":
                        checks = continuity.grade_resume(work, before, events)
                    else:
                        checks = continuity.review_sequence(work, before, original, turn)
                except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
                    checks = [{"assertion": "valid handoff", "pass": False, "detail": str(error)}]
                result["assertions"] = checks
                result["status"] = verdict(checks, all(reads.values()))
                if result["status"] == "BLOCKED":
                    result["detail"] = "Unverified local skill read in " + ", ".join(
                        label for label, source in reads.items() if not source)
                return result
            code = invoke(command, work, evidence, prompt, args.timeout)
            result["codex_exit_code"] = code
            if case in paired.PROMPTS:
                reads = {}
                result["reads"] = reads
                result["usage"] = {}
                def observe(folder, exit_code):
                    events = folder / "events.jsonl"
                    complete, planner = observed_turn(events, "game-planner", work)
                    if exit_code or not complete:
                        raise RuntimeError("Incomplete paired task")
                    if paired in (systems, shipping):
                        if variant == "control":
                            baseline = paired.ARCHIVE / "planner.md" if paired is shipping or case in paired.REVIEW else paired.BASE
                            _, planner, _ = observed_document(events, paired.PLANNER, baseline.read_text().strip(), work)
                        refs = []
                        for path in sorted(set(paired.REFS.values())):
                            text = (ROOT / path.removeprefix(".agents/")).read_text().strip()
                            archived = paired.ARCHIVE / Path(path).name
                            if case in paired.REVIEW and variant == "control" and archived.exists():
                                text = archived.read_text().strip()
                            if observed_document(events, path, text, work)[1]:
                                refs.append(path)
                        reads[folder.name] = {"planner": planner, "reference": refs}
                        result["usage"][folder.name] = guidance.usage(events)
                        return
                    ref = paired.REFERENCE
                    text = (ROOT / ref.removeprefix(".agents/")).read_text().strip()
                    _, source, _ = observed_document(events, ref, text, work)
                    reads[folder.name] = {"planner": planner, "reference": source}
                    result["usage"][folder.name] = guidance.usage(events)

                def follow(request):
                    folder = evidence / "review"
                    folder.mkdir()
                    (folder / "prompt.txt").write_text(request)
                    observe(folder, invoke(command, work, folder, request, args.timeout))

                observe(evidence, code)
                result["assertions"] = paired.grade(case, work, before, evidence / "events.jsonl",
                                                       cli, evidence, follow)
                routed = all(r["planner"] and bool(r["reference"]) == (variant == "candidate")
                             for r in reads.values())
                if paired in (systems, shipping):
                    expected = [paired.REFS[case]] if (variant == "candidate" or case in paired.REVIEW) and case in paired.REFS else []
                    routed = all(r["planner"] and r["reference"] == expected for r in reads.values())
                result["routing_status"] = "PASS" if routed else "BLOCKED"
                result["status"] = verdict(result["assertions"], routed)
                return result
            if case in routes.PROMPTS:
                events = evidence / "events.jsonl"
                completed, read = observed_turn(events, "game-planner", work)
                if code or not completed:
                    raise RuntimeError("Incomplete route evaluation")
                reference = routes.DESIGN if case == routes.CHOICE else routes.REFERENCE
                text = (ROOT / reference.removeprefix(".agents/")).read_text().strip()
                _, source, _ = observed_document(events, reference, text, work)
                result["reads"] = {"planner": read, "reference": source}
                result["usage"] = guidance.usage(events)
                routed = bool(read) and bool(source) == (variant == "candidate")
                result["routing_status"] = "PASS" if routed else "BLOCKED"
                result["assertions"] = routes.grade(case, work, before, events, cli, evidence)
                result["status"] = verdict(result["assertions"], routed)
                return result
            if case in guidance.PAIRS:
                events = evidence / "events.jsonl"
                completed, read = observed_turn(events, skill, work)
                if code or not completed:
                    raise RuntimeError("Incomplete guidance trial")
                result["usage"] = guidance.usage(events)
                try:
                    checks = judge(work, before, events)
                except (ValueError, KeyError, TypeError, AttributeError, OSError):
                    checks = [{"assertion": "valid response", "pass": False}]
                result["assertions"] = checks
                clean = not guidance.external_skill_read(events) if variant == "control" else bool(read)
                result["routing_status"] = "PASS" if clean else "BLOCKED"
                result["project_skill_use"] = read or ("none expected" if clean else "unverified")
                result["status"] = verdict(checks, clean)
                if not clean:
                    result["detail"] = "Check control isolation or missing candidate skill evidence."
                return result
            record_artifacts(work, evidence)
            if variant:
                completed, read, touched = observed_document(
                    evidence / "events.jsonl", beacon.REFERENCE,
                    (beacon.FIXTURE / "journey.md").read_text().strip(), work)
                result["candidate_reference"] = read or ("possible read" if touched else "no read observed")
            else:
                skill = "setup-game" if case.startswith("setup-") else "game-asset-development"
                if case == "video-reference":
                    skill = "game-video-reference"
                directory = "handbook" if case == "manual-skill" else ".agents/skills"
                completed, read = observed_turn(evidence / "events.jsonl", skill, work, directory)
                result["project_skill_use"] = read or "unverified"
                if case == pause_keyboard.NAME:
                    result["routing_status"] = "PASS" if read else "BLOCKED"
            if code or not completed:
                raise RuntimeError("Codex did not complete a turn. See events.jsonl and codex.stderr.")
            try:
                checks = evaluate(work, before, evidence)
            except (ValueError, KeyError, TypeError, OSError, StopIteration) as error:
                checks = [{"assertion": "valid, readable task artifacts", "pass": False, "detail": str(error)}]
            if case == "setup-preview":
                _, planner = observed_turn(evidence / "events.jsonl", "game-planner", work)
                checks.append({"assertion": "no planner read on a technical preview", "pass": planner is None})
            result["assertions"] = checks
            if variant:
                result["status"], result["routing_status"] = beacon.verdict(
                    case, variant, checks, read, touched, evidence / "events.jsonl")
            else:
                result["status"] = verdict(checks, read)
                if result["status"] == "BLOCKED":
                    result["detail"] = "Task assertions passed. The CLI trace did not verify loading the project skill."
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        result["detail"] = str(error)
    finally:
        result["duration_seconds"] = round(time.monotonic() - started, 2)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="list tasks without contacting a model")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--pilot", choices=["shipping", "systems", "presentation", "iteration", "routes", "delivery", "guidance", "beacon", pause_keyboard.NAME], help="run a named gameplay evaluation")
    selection.add_argument("--case", choices=(*PROMPTS, *CREATOR), action="append", help="run a named task (repeatable)")
    parser.add_argument("--candidate-first", action="store_true", help="reverse delivery pilot order")
    parser.add_argument("--output", type=Path, help="new directory for local transcripts, artifacts and report")
    parser.add_argument("--codex", default=os.environ.get("CODEX_BIN", "codex"))
    parser.add_argument("--local-provider", help="use a configured local provider supported by codex exec --oss")
    parser.add_argument("--model", help="optional model accessible through the local Codex account")
    parser.add_argument("--timeout", type=int, default=420, help="maximum seconds per model turn")
    args = parser.parse_args()
    if args.list:
        for case, prompt in PROMPTS.items():
            print(f"{case}\n  {prompt}")
        for name, (request, _) in CREATOR.items():
            print(f"{name}\n  {request}")
        print("--pilot shipping: paired playtest, performance, delivery and repair decisions")
        print("--pilot systems: paired progress, economy, NPC and generation decisions")
        print("--pilot presentation: paired hierarchy, interaction, timing and cue decisions")
        print("--pilot iteration: paired scope, prototype and vertical slice tasks")
        print("--pilot routes: paired choice, interruption and replay tasks")
        print("--pilot delivery: compare engineering handoffs with and without the planning reference")
        print("--pilot guidance: compare project-only briefs with installed guidance")
        print("--pilot beacon: paired beacon and adjacent HUD tasks")
        print("--pilot pause-keyboard: resume play and record a signal with the keyboard")
        return 0
    if args.candidate_first and args.pilot != "delivery":
        parser.error("--candidate-first requires --pilot delivery")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    date = datetime.now(timezone.utc)
    out = args.output or ROOT / ".game-dev" / "reports" / "evals" / date.strftime("%Y%m%dT%H%M%S%fZ")
    if out.exists():
        parser.error("--output must be a new directory")
    out.mkdir(parents=True)
    cli = shutil.which(args.codex)
    version = None
    caps = ""
    discovery_error = None
    if cli:
        try:
            version = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=20,
                                     check=True).stdout.strip()
            caps = subprocess.run([cli, "exec", "--help"], capture_output=True, text=True, timeout=20,
                                  check=True).stdout
        except (OSError, subprocess.SubprocessError) as error:
            discovery_error = f"Cannot inspect Codex CLI capabilities: {error}"
    report = {"python_observed": platform.python_version(), "system_observed": platform.system(),
              "started_utc": date.isoformat(), "codex_observed": version, "model": args.model or "CLI default", "provider": args.local_provider or "CLI default",
              "skills_sha256": {s: digest(ROOT / "skills" / s / "SKILL.md") for s in SKILLS}, "results": []}
    if args.pilot:
        if args.pilot == "shipping":
            tasks = [(case, variant) for i, case in enumerate(shipping.PROMPTS)
                     for variant in (("candidate", "control") if i % 2 else ("control", "candidate"))]
            fixtures = [ROOT / "evals/shipping.py", *[ROOT / p.removeprefix(".agents/") for p in sorted(set(shipping.REFS.values()))]]
        elif args.pilot == "systems":
            tasks = [(case, variant) for i, case in enumerate(systems.PROMPTS)
                     for variant in (("candidate", "control") if i % 2 else ("control", "candidate"))]
            fixtures = [ROOT / "evals/systems.py", systems.BASE, *[ROOT / p.removeprefix(".agents/") for p in sorted(set(systems.REFS.values()))]]
        elif args.pilot == "presentation":
            tasks = [(case, variant) for i, case in enumerate(presentation.PROMPTS)
                     for variant in (("candidate", "control") if i % 2 else ("control", "candidate"))]
            fixtures = [ROOT / "evals/presentation.py", ROOT / presentation.REFERENCE.removeprefix(".agents/")]
        elif args.pilot == "iteration":
            tasks = [(case, variant) for i, case in enumerate(iteration.PROMPTS)
                     for variant in (("candidate", "control") if i % 2 else ("control", "candidate"))]
            fixtures = [ROOT / "evals/iteration.py", ROOT / "evals/slice_trial.py", iteration.PROBE,
                        slice_trial.PROBE, *sorted(slice_trial.BASE.glob("*.gd")), *sorted(routes.BASE.iterdir()),
                        ROOT / iteration.REFERENCE.removeprefix(".agents/")]
        elif args.pilot == "routes":
            tasks = [(case, variant) for i, case in enumerate(routes.PROMPTS)
                     for variant in (("candidate", "control") if i == 1 else ("control", "candidate"))]
            fixtures = [ROOT / "evals/routes.py", routes.PROBE, *sorted(routes.BASE.iterdir()),
                        ROOT / routes.DESIGN.removeprefix(".agents/"), ROOT / routes.REFERENCE.removeprefix(".agents/")]
        elif args.pilot == "delivery":
            order = ("candidate", "control") if args.candidate_first else ("control", "candidate")
            tasks = [(delivery.NAME, variant) for variant in order]
            fixtures = [ROOT / "evals/delivery.py", delivery.PROBE, ROOT / "skills/game-planner/references/engineering-plan.md"]
        elif args.pilot == "guidance":
            tasks = [(case, variant) for i, case in enumerate(guidance.PAIRS)
                     for variant in (("control", "candidate") if i == 0 else ("candidate", "control"))]
            fixtures = [ROOT / "template/AGENTS.md", ROOT / "evals/guidance.py"]
        elif args.pilot == pause_keyboard.NAME:
            tasks = [(pause_keyboard.NAME, None)]
            fixtures = [pause_keyboard.FIXTURE / name for name in pause_keyboard.FILES]
        else:
            tasks = [(case, variant) for case in beacon.PROMPTS for variant in ("control", "candidate")]
            fixtures = [beacon.FIXTURE / name for name in ("game.gd", "run.gd", "journey.md")]
        report["fixture_sha256"] = {path.name: digest(path) for path in fixtures}
        if args.pilot == "shipping":
            report["fixture_sha256"].update({"pre-09/" + p.name: digest(p) for p in shipping.ARCHIVE.glob("*.md")})
        if args.pilot == "systems":
            report["fixture_sha256"].update({"pre-review/" + p.name: digest(p) for p in systems.ARCHIVE.glob("*.md")})
        godot = godot_binary()
        if godot:
            try:
                report["godot_observed"] = subprocess.run([godot, "--version"], capture_output=True, text=True,
                                                          timeout=20, check=True).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                report["godot_observed"] = "unavailable"
    else:
        tasks = [(case, None) for case in dict.fromkeys(args.case or [*PROMPTS, *CREATOR])]
    for case, variant in tasks:
        print(f"Running {case} {variant or ''}".rstrip(), flush=True)
        result = run_case(case, args, cli, caps, out, discovery_error, variant)
        print(f"{result['status']} {result['evidence']}", flush=True)
        report["results"].append(result)
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Evidence: {out}")
    statuses = {row["status"] for row in report["results"]}
    return 1 if "FAIL" in statuses else 2 if "BLOCKED" in statuses else 0


if __name__ == "__main__":
    sys.exit(main())
