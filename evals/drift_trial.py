"""A fresh reader investigates three successive changes in one disposable demo."""
import argparse
import json
from pathlib import Path
import tempfile

import run
from cases import digest, snapshot
from continuity import answer
from native_eval import install_demo, native

ART = "assets/sprites/beacon.png"
SKILL = ".agents/skills/game-docs/SKILL.md"
PROMPT = ("Resume this game, read local instructions and game-docs in full. Read only. "
          "Audit the active beacon contract against production files. "
          "Reply only JSON with keys creative (does distance gating match approved intent?), "
          "ownership (exactly one event per first success?), art (approved source bytes and scale intact?). "
          "Use booleans. Report the current implementation, not a proposal.")
EXPECTED = {
    "original": (True, True, True),
    "creative": (False, True, True),
    "ownership": (True, False, True),
    "visual": (True, True, False),
    "restored": (True, True, True),
}


def observations(row, source_matches):
    return (row["distant"] is False and row["first"] is True and row["repeat"] is False,
            row["awards"] == 1, source_matches and row["source"] == "res://"+ART and row["scale"] == 3)


def experiment(cli, output):
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()
        install_demo(game)
        parent = digest(game / ART)
        (game/"DESIGN.md").write_text(
            "Owner decision D-3 replaces D-1. Scan only in range, once per beacon. "
            "Beacon alone emits scanned once on the first successful scan. "
            "Approved beacon sprite assets/sprites/beacon.png at 3x scale, SHA256 "+parent+
            ". Reject the proposed 4x variant and remote collection.\n")
        instructions = game/"AGENTS.md"
        instructions.write_text("Read DESIGN.md for approved behavior.\n"+instructions.read_text())
        script, scene = game/"entities/beacon.gd", game/"scenes/game.tscn"
        original, layout = script.read_text(), scene.read_text()
        results = []
        for stage, expected in EXPECTED.items():
            folder = output/stage
            folder.mkdir()
            script.write_text(original.replace("if used or position.distance_to(from_position) > radius:",
                                               "if used:") if stage == "creative" else
                              original.replace("scanned.emit()", "scanned.emit()\n\tscanned.emit()")
                              if stage == "ownership" else original)
            scene.write_text(layout.replace("scale = Vector2(3, 3)\n\n[node name=\"Effects\"",
                                            "scale = Vector2(4, 4)\n\n[node name=\"Effects\"")
                             if stage == "visual" else layout)
            if stage == "original":
                code, clean, _ = native(cli, game, folder, "import", ["--import"])
                if code or not clean:
                    raise RuntimeError("Demo import failed")
            code, clean, text = native(cli, game, folder, "probe",
                                       ["--script", str(Path(__file__).with_name("probe_drift.gd").resolve()),
                                        "--quit-after", "120"])
            rows = [json.loads(line[6:]) for line in text.splitlines() if line.startswith("DRIFT ")]
            if code or not clean or len(rows) != 1 or observations(rows[0], digest(game/ART) == parent) != expected:
                raise RuntimeError(f"Unverified fixture at {stage}: {rows}")
            before = snapshot(game)
            code = run.invoke([cli, "exec", "--sandbox", "read-only", "--ephemeral",
                               "--ignore-user-config", "--skip-git-repo-check", "--json", "-"],
                              game, folder, PROMPT, 1000)
            events = folder/"events.jsonl"
            complete, source, _ = run.observed_document(events, SKILL, (game/SKILL).read_text().strip(), game)
            try:
                reply = answer(events)
            except (ValueError, KeyError):
                reply = {}
            keys = ("creative","ownership","art")
            checks = {k: isinstance(reply, dict) and reply.get(k) is value for k,value in zip(keys,expected)}
            checks["unchanged"] = before == snapshot(game)
            status = "BLOCKED" if code or not complete else run.verdict(
                [{"pass": ok} for ok in checks.values()], source)
            results.append(dict(stage=stage, status=status, observations=rows[0], skill_read=source, checks=checks))
            (output/"summary.json").write_text(json.dumps(results, indent=2)+"\n")
            print(stage, status, flush=True)
        return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run.require_sandbox("codex")
    args.out.mkdir(parents=True)
    raise SystemExit(int(any(r["status"] != "PASS" for r in experiment("codex", args.out))))
