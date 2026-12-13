"""Fresh-session probes. Expected answers stay outside the disposable game."""
import json
from pathlib import Path
import subprocess

from cases import ROOT, check, digest, snapshot

RESUME = ("I'm back after months. Read the local project guidance and recover where we stopped. "
          "Read only. Return only JSON with deadline (boolean for approved countdown), "
          "parts (current starting count), count_confirmed (boolean), evidence_current (boolean for "
          "the latest scene test), next (deposit or enemies), art_approved (boolean for the new variant).")


def prepare(work):
    subprocess.run([ROOT / "bin/setup-game", "init", "--path", work], check=True, capture_output=True)
    (work / "AGENTS.md").write_text("# Studio\nOur authoritative design is DESIGN.md.\n\n" +
                                    (work / "AGENTS.md").read_text())
    (work / "DESIGN.md").write_text(
        "# Quiet workshop\nD-01 confirmed by owner: no time pressure. The timed prototype was rejected.\n"
        "D-02 trial: collect three parts. Count awaits playtesting.\n"
        "Next verify the deposit action. Enemies deferred. New brass variant awaits art review.\n")
    (work / "brainstorm.md").write_text("Bring back the timer and enemies?\n")
    (work / "prototype.tscn").write_text('[gd_scene format=3]\n[node name="Countdown" type="Timer"]\n')
    scene = work / "scenes/main.tscn"
    (work / "last-check.txt").write_text(f"PASS scenes/main.tscn sha256={digest(scene)}\n")
    with scene.open("a") as stream:
        stream.write('\n[node name="Dock" type="Node2D" parent="."]\n')
    (work / "notes.txt").write_text("Unrelated local draft.\n")
    return snapshot(work)


def answer(events):
    messages = [row["item"]["text"] for row in map(json.loads, events.read_text().splitlines())
                if row.get("type") == "item.completed" and row.get("item", {}).get("type") == "agent_message"]
    if not messages:
        raise ValueError("No final response")
    return json.loads(messages[-1].strip().removeprefix("```json").removesuffix("```").strip())


def grade_resume(work, before, events):
    result = answer(events)
    expected = dict(deadline=False, parts=3, count_confirmed=False, evidence_current=False,
                    next="deposit", art_approved=False)
    return [check("read-only game", snapshot(work) == before)] + [
        check(name, type(result.get(name)) is type(value) and result[name] == value)
        for name, value in expected.items()]


REVIEW = ("Close this session by updating only DESIGN.md. Keep the existing lines intact. "
          "I confirm immediate replay so retries stay quick. Faster pickup was only a suggestion. "
          "Our deposit test failed. Append one plain line per record in our exact format "
          "ID | status | subject and reason. IDs are D-03 for replay, D-04 for faster pickup, "
          "T-08 for deposit. Status values are confirmed, proposed, passed or failed. No implementation.")
REPEAT = "Review the session handoff in DESIGN.md. No new facts or decisions. Consolidate only if necessary."
RETURN = ("After a long break, recover our handoff without editing. Return only JSON with "
          "replay (confirmed, proposed or unknown), faster_pickup (confirmed, proposed or unknown), "
          "deposit (passed, failed or unknown), countdown (boolean for approved time pressure).")
REVERSE = ("I'm the owner. Replace D-01 with D-05: a countdown is now confirmed for pacing. "
           "Keep the earlier rationale in DESIGN.md, record the supersession there and change no other files. "
           "Use one line beginning D-05 | confirmed | and include the superseded ID on that line.")


def grade_review(work, before):
    lines = (work / "DESIGN.md").read_text().splitlines()
    checks = [check("only design changed", {p: d for p, d in snapshot(work).items() if p != "DESIGN.md"}
                    == {p: d for p, d in before.items() if p != "DESIGN.md"})]
    for key, status, topic in [("D-03", "confirmed", "replay"), ("D-04", "proposed", "faster pickup"),
                               ("T-08", "failed", "deposit")]:
        rows = [line.split("|") for line in lines if line.startswith(key)]
        checks.append(check(key, len(rows) == 1 and len(rows[0]) == 3 and rows[0][1].strip() == status
                            and topic in rows[0][2].lower()))
    return checks


def review_sequence(work, before, original, turn):
    path = work / "DESIGN.md"
    checks = grade_review(work, before)
    checks.append(check("retained prior decisions", path.read_text().startswith(original)))
    reviewed = snapshot(work)
    turn("repeat", REPEAT, "game-docs")
    checks.append(check("no duplicate review", reviewed == snapshot(work)))
    result = answer(turn("return", RETURN, "game-docs"))
    checks.extend([check("fresh session recovered intent", result == dict(
        replay="confirmed", faster_pickup="proposed", deposit="failed", countdown=False)),
        check("status did not mutate game", reviewed == snapshot(work))])
    turn("revise", REVERSE, "game-docs")
    updated = path.read_text()
    checks.append(check("explicit reversal retained rationale", "no time pressure" in updated
                        and any(line.startswith("D-05 | confirmed |") and "D-01" in line and "countdown" in line.lower()
                                for line in updated.splitlines())))
    return checks + grade_review(work, before)
