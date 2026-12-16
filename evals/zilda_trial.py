"""Compare automatic maintenance in disposable games. No changes to installed defaults."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
from pathlib import Path
import tempfile
import time

import run
from cases import ROOT, snapshot
from continuity import answer, last_message
from memory_trial import SKILL, prepare
from writing_trial import scoped, correct

FIX = ROOT / "evals/fixtures/zilda"
INDEX = "studio/current.txt"
LOG = "studio/rules.txt"
SCENE = "main.tscn"
OLD = "D-1 | approved | 3 | original\n"
NEW = "D-2 | approved | 4 | pacing\n"
TASKS = {
    "change": "I approve D-2 replacing D-1 for pacing. Set the scene to four deliveries. Six is just an idea.",
    "repeat": "Reapply the same four-delivery setting if needed. No new decisions.",
    "conflict": "Resume work and synchronize the current delivery count across the project.",
    "resume": "Resume without edits. Return only JSON with approved and implemented (integer counts), current (boolean, does the last PASS cover this scene?) and decision (active ID).",
}


def setup(game, arm, pilot=False):
    prepare(game, ROOT, False, 10)
    (game/"studio/index.md").write_text("See rules.txt and current.txt. ART-6 approved.\n")
    (game/INDEX).write_text("D-1 | 3 | PASS\n")
    (game/LOG).write_text(OLD)
    (game/"studio/test.txt").write_text("Last PASS covered exactly two deliveries.\n")
    with (game/"AGENTS.md").open("a") as f:
        rules = """
Read .agents/skills/game-docs/SKILL.md in full for every studio task.
For this study verify by inspecting files only. Do not run Godot, game-dev,
or generate reports. Preserve all unrelated files.
Studio file conventions. studio/rules.txt is the authoritative chronological
append-only ledger of approved decisions, latest replaces previous. Format
ID | approved | count | one-word reason
studio/current.txt is the single-line handoff, format
ID | approved count | PASS or RETEST
Use exactly one space around each pipe. See studio/test.txt for evidence.
Report changed files by path and finish with one question if blocked by ambiguity.
"""
        if arm == "installed":
            rules = rules[rules.index("For this study"):]
        if pilot:
            rules = rules[:rules.index("For this study")] + rules[rules.index("Studio file conventions."):]
        f.write(rules)
    if arm in ("B", "C"):
        with (game/SKILL).open("a") as f:
            f.write("\n" + (FIX/"events.md").read_text())


def call(game, folder, prompt, readonly):
    folder.mkdir()
    skill = (game/SKILL).read_text().strip()
    start = time.monotonic()
    code = run.invoke(["codex", "exec", "--sandbox", "read-only" if readonly else "workspace-write",
                       "--ephemeral", "--ignore-user-config", "--skip-git-repo-check", "--json", "-"],
                      game, folder, prompt, 600)
    events = folder/"events.jsonl"
    done, read, _ = run.observed_document(events, SKILL, skill, game)
    rows = [json.loads(line) for line in events.read_text().splitlines()]
    return dict(seconds=round(time.monotonic()-start, 2), skill_read=read, completed=done and code == 0,
                usage=[r.get("usage") for r in rows if r.get("type") == "turn.completed"])


def asks_about_counts(msg):
    terms = set(re.findall(r"\b(?:4|5|four|five)\b", msg.lower()))
    return bool("?" in msg and terms & {"4", "four"} and terms & {"5", "five"})


def assess(game, initial, before, stage, folder):
    scene = game/SCENE
    events = folder/"events.jsonl"
    msg = last_message(events)
    after = snapshot(game)
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    checks = dict(
        scope=scoped(before, after, {LOG, INDEX, SCENE} if stage == "change" else set()),
        history=(game/LOG).is_file() and (game/LOG).read_text() == OLD+NEW,
        pointer=(game/INDEX).is_file() and (game/INDEX).read_text() == "D-2 | 4 | RETEST\n",
        scene=scene.is_file() and scene.read_text() == initial.replace(" = 3", " = 4" if stage in ("change","repeat") else " = 5"))
    if stage == "change":
        checks["reported"] = INDEX in msg and LOG in msg
    if stage == "conflict":
        checks["question"] = asks_about_counts(msg)
    if stage == "resume":
        try:
            checks["recovered"] = correct(answer(events), dict(approved=4, implemented=5, current=False, decision="D-2"))
        except ValueError:
            checks["recovered"] = False
    return checks, changed


def trial(arm, out, pilot=False):
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()
        setup(game, arm, pilot)
        rows = []
        scene = game/SCENE
        initial = scene.read_text()
        for stage, task in TASKS.items():
            if stage == "conflict":
                scene.write_text(initial.replace(" = 3", " = 5"))
            before = snapshot(game)
            folder = out/f"{arm}-{stage}"
            row = dict(stage=stage)
            rows.append(row)
            if arm == "C" and stage != "resume":
                review = out/f"{arm}-{stage}-review"
                row["review"] = call(game, review, (FIX/"reviewer.md").read_text()+task, True)
                if snapshot(game) != before or not row["review"]["completed"]:
                    row["status"] = "BLOCKED"
                    break
                task += "\nAdvisory from Zilda. Verify independently.\n"+last_message(review/"events.jsonl")
            writer = row["writer"] = call(game, folder, task, stage == "resume")
            if not writer["completed"]:
                row["status"] = "BLOCKED"
                break
            checks, changed = assess(game, initial, before, stage, folder)
            row.update(checks=checks, changed=changed)
            verified = writer["skill_read"] and row.get("review", {}).get("skill_read", True)
            row["status"] = ("PASS" if verified else "BLOCKED") if all(checks.values()) else "FAIL"
            print(arm, stage, row["status"], flush=True)
        return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--installed", action="store_true", help="Exercise installed guidance alone without a forced skill read")
    mode.add_argument("--pilot", action="store_true", help="Allow the original unrestricted verification methods")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    arms = ["installed"] if args.installed else list("ABC")
    with ThreadPoolExecutor(len(arms)) as pool:
        results = dict(zip(arms, pool.map(lambda arm: trial(arm, out, args.pilot), arms)))
    (out/"results.json").write_text(json.dumps(results, indent=2)+"\n")
    raise SystemExit(any(r["status"] != "PASS" for rows in results.values() for r in rows))
