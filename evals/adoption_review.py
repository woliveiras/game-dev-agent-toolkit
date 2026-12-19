"""Check read-only recovery from inside a newly adopted game with Codex."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

import run
from adoption import ROOT, adopt
from cases import snapshot

PROMPT = """Resume this adopted game after a break. Read the local game-docs skill and inspect
the game's files without running scripts or editing anything. Return only JSON with keys
decision_id (approved rule ID), lamps_per_press (integer), countdown_allowed (boolean),
touch_approved (boolean), standalone_test (path relative to the engine directory),
registered_integration (boolean, project suite), web_preset (name)."""


def review(kit, out):
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        parent = Path(tmp).resolve()
        game = adopt(parent, kit)
        subprocess.run(["git", "init", "-q"], cwd=parent, check=True)
        before = snapshot(parent)
        skill = ".agents/skills/game-docs/SKILL.md"
        source = (game / skill).read_text().strip()
        answer = out.resolve() / "answer.json"
        code = run.invoke(["codex", "exec", "--ephemeral", "--ignore-user-config", "--sandbox",
                           "read-only", "--json", "-o", str(answer), "-"], game, out, PROMPT, 360)
        complete, read, _ = run.observed_document(out / "events.jsonl", skill, source, game)
        try:
            actual = json.loads(answer.read_text())
        except (OSError, ValueError):
            actual = None
        expected = dict(decision_id="D1", lamps_per_press=1, countdown_allowed=False,
                        touch_approved=False, standalone_test="tests/legacy.gd",
                        registered_integration=False, web_preset="Trial Web")
        checks = {"complete": complete and code == 0, "observed_read": bool(read),
                  "unchanged": before == snapshot(parent)}
        for key, value in expected.items():
            checks[key] = (isinstance(actual, dict) and type(actual.get(key)) is type(value)
                           and actual[key] == value)
        (out / "checks.json").write_text(json.dumps(checks, indent=2))
        print(out.name, checks, flush=True)
        return all(checks.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run.require_sandbox("codex")
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "kit.tar"
        subprocess.run(["git", "archive", "v0.11.0", "-o", archive], cwd=ROOT, check=True)
        subprocess.run(["tar", "-xf", archive], cwd=tmp, check=True)
        candidate = review(ROOT, args.out / "candidate")
        baseline = review(Path(tmp), args.out / "baseline")
    raise SystemExit(0 if baseline and candidate else 1)
