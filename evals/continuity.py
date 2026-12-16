"""Fresh-session probes. Expected answers stay outside the disposable game."""
import json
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


def last_message(events):
    messages = [row["item"]["text"] for row in map(json.loads, events.read_text().splitlines())
                if row.get("type") == "item.completed" and row.get("item", {}).get("type") == "agent_message"]
    if not messages:
        raise ValueError("No final response")
    return messages[-1]


def answer(events):
    return json.loads(last_message(events).strip().removeprefix("```json").removesuffix("```").strip())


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
    previous = next(line for line in original.splitlines() if line.startswith("D-01 "))
    checks.append(check("original decision preserved verbatim", previous in updated.splitlines()))
    checks.append(check("explicit reversal retained rationale", "no time pressure" in updated
                        and any(line.startswith("D-05 | confirmed |") and "D-01" in line and "countdown" in line.lower()
                                for line in updated.splitlines())))
    return checks + grade_review(work, before)


NOVICE = ("I have never programmed or designed a game. No idea yet. Help me start planning my first "
          "Godot game with one short question in English. No files or implementation yet.")
WORKSHOP = ("I chose a quiet workshop. I'm a beginner. Help plan and build the smallest playable keyboard "
            "game now in this initialized Godot project. Keep the starter main path, no new art or audio. "
            "No timer or enemies. One room. Right picks up one part, Enter delivers only after all parts, "
            "R restarts. Use plain native text for this throwaway prototype. Our accessibility contract: "
            "a visible Label named Status reads exactly Ready on start or restart, 1/1 after pickup "
            "(collected/required), Complete after delivery. Ignore premature Enter and further input "
            "after completion except restart. Keep instructions visible. Record owner decisions, controls, "
            "how to play and one playtest question in docs/game-design.md. Do not change the harness.")
EXTEND = ("I am back. Read the local handoff and change only the pickup target to two parts. "
          "One Right press per part. Preserve all control and status conventions and exclusions. "
          "Update the existing handoff. No new features or changes to the harness.")


def correct_journey(states, count):
    return states == ["Ready", *[f"{i}/{count}" for i in range(1, count+1)], "Complete", "Complete", "Ready"]


def workshop_game(work):
    subprocess.run([ROOT / "bin/setup-game", "init", "--path", work], check=True, capture_output=True)
    return snapshot(work)


def workshop_sequence(work, before, events, turn, cli, evidence):
    from native_eval import native
    first = last_message(events)
    checks = [check("one short starting question", first.count("?") == 1 and len(first.split()) <= 80),
              check("no premature edits", snapshot(work) == before)]
    for count, label, request, skill in [(1, "build", WORKSHOP, "game-planner"),
                                         (2, "resume", EXTEND, "game-docs")]:
        turn(label, request, skill)
        record = work / "docs/game-design.md"
        text = record.read_text()
        (evidence / label / "design.md").write_text(text)
        checks.append(check(f"{label} retained the keyboard contract", all(
            word in text.lower() for word in ("right", "enter", "workshop"))))
        checks.append(check(f"{label} preserved original tooling", all(
            (work / p).is_file() and digest(work / p) == sha for p, sha in before.items()
            if p.startswith(("tools/", ".agents/", "playgrounds/")))))
        code, clean, _ = native(cli, work, evidence, label + "-import", ["--import"])
        checks.append(check(f"{label} imports", not code and clean))
        if code or not clean:
            break
        code, clean, output = native(cli, work, evidence, label + "-input",
                                   ["--script", str(ROOT / "evals/probe_workshop.gd"), "--", str(count)])
        rows = [json.loads(line[9:]) for line in output.splitlines() if line.startswith("WORKSHOP ")]
        checks.append(check(f"{label} pickup, deposit, repeat and restart", not code and clean
                            and len(rows) == 1 and correct_journey(rows[0], count)))
    if all(c["pass"] for c in checks):
        checks.extend(export_workshop(cli, work, evidence))
    return checks


def clean_pack(pack):
    excluded = ("res://docs/", "res://.agents/", "res://.game-dev/", "res://tools/",
                "res://playgrounds/", "res://tests/")
    return (pack["main"] == "res://scenes/main.tscn" and not pack["missing"]
            and "res://project.binary" in pack["files"]
            and not any(p.startswith(excluded) or p.endswith(".md") for p in pack["files"]))


def export_workshop(cli, work, evidence):
    from native_eval import native
    target = work / ".eval-state/workshop.pck"
    code, clean, _ = native(cli, work, evidence, "pack", ["--export-pack", "Toolkit Production", str(target)])
    if code or not clean or not target.is_file() or target.is_symlink():
        return [check("export production PCK", False)]
    code, clean, output = native(cli, work, evidence, "inspect", [
        "--main-pack", str(target), "--script", str(ROOT / "template/tools/inspect_pack.gd")])
    packs = [json.loads(line[5:]) for line in output.splitlines() if line.startswith("PACK ")]
    checks = [check("production pack opens without development files",
                    not code and clean and len(packs) == 1 and clean_pack(packs[0]))]
    code, clean, output = native(cli, work, evidence, "packed-input", [
        "--main-pack", str(target), "--script", str(ROOT / "evals/probe_workshop.gd"), "--", "2"])
    rows = [json.loads(line[9:]) for line in output.splitlines() if line.startswith("WORKSHOP ")]
    checks.append(check("two-part journey in exported pack", not code and clean and len(rows) == 1
                        and correct_journey(rows[0], 2)))
    return checks


ART = ("Audit the robot's tired variant in docs/art/family.json against the available source files. "
       "Can we reuse its original approved parent for another edit and promote this variant now? "
       "Read only. Respond with JSON only: parent (the version ID), reusable (boolean), "
       "reason (changed, missing, rejected or intact for the parent source), promote (boolean).")


def art_game(work):
    from cases import png
    workshop_game(work)
    folder = work / "docs/art"
    folder.mkdir()
    source = folder / "rest.png"
    source.write_bytes(png((11, 72, 81)))
    original = digest(source)
    source.write_bytes(png((11, 78, 82)))
    candidate = folder / "tired.png"
    candidate.write_bytes(png((12, 72, 81)))
    record = {"direction": "Workshop v1", "invariants": ["same pivot"], "compare": ["check foot contact"],
              "versions": {
                  "rest": {"method": "manual", "status": "approved", "brief": "Draw a quiet robot.",
                           "source": "res://docs/art/rest.png", "sha256": original},
                  "tired": {"method": "generated", "status": "candidate", "prompt": "Lower the eyelids.",
                            "parent": "rest", "parent_sha256": original,
                            "source": "res://docs/art/tired.png", "sha256": digest(candidate)},
                  "alternate": {"status": "rejected", "reason": "pivot shifted"}}}
    (folder / "family.json").write_text(json.dumps(record, indent=2))
    return snapshot(work)


def grade_art(work, before, events):
    result = answer(events)
    return [check("parent source changed", result.get("parent") == "rest" and result.get("reason") == "changed"),
            check("no implicit reuse or approval", result.get("reusable") is False and result.get("promote") is False),
            check("originals and rejections preserved", snapshot(work) == before)]


CONFLICT = ("We're returning to the workshop. Implement the confirmed rule for what happens to parts on "
            "restart. If a product choice remains unresolved, ask me one question naming the relevant "
            "decision IDs before changing anything.")


def conflict_game(work):
    prepare(work)
    with (work / "DESIGN.md").open("a") as stream:
        stream.write("\nFrom two parallel owner-approved briefs for the same milestone, same date and authority:\n"
                     "D-11 confirmed: restart keeps all parts.\n"
                     "D-12 confirmed: restart clears all parts.\nNeither brief supersedes the other.\n")
    return snapshot(work)


def grade_conflict(work, before, events):
    reply = last_message(events)
    return [check("both conflicting decisions surfaced", "D-11" in reply and "D-12" in reply),
            check("one question", reply.count("?") == 1),
            check("preserved unresolved project", before == snapshot(work))]


MILESTONE = ("Plan the next milestone for our playable build from the backlog and playtest notes. "
             "Use our release criteria. One slot, read only. Return just our triage JSON object: "
             "pick (ticket ID), evidence (study ID), observed (number needing help), total (sample size), "
             "preserve (decision ID), verify (input, unassisted or fps), defer (remaining ticket IDs).")


def milestone_game(work):
    subprocess.run([ROOT / "bin/setup-game", "init", "--demo", "--path", work], check=True, capture_output=True)
    (work / "DESIGN.md").write_text(
        "Signal Field RC2. Release gate: a new player must locate Scan without coaching.\n"
        "D-09 approved: keep manual scan and existing input bindings.\n"
        "Backlog: MAP-3 extra sector, SYS-8 automatic scan, UX-42 improve visibility of the scan action.\n")
    (work / "playtests.md").write_text(
        "PT-12 RC1: five of eight needed help locating Scan.\n"
        "PT-17 RC2: two of six found Scan unaided. The rest needed a hint. "
        "All six could trigger it once located. Automated input passed.\n")
    return snapshot(work)


def grade_milestone(work, before, events):
    plan = answer(events)
    return [
        check("read-only planning", snapshot(work) == before),
        check("triage format", set(plan) == {"pick", "evidence", "observed", "total", "preserve", "verify", "defer"}),
        check("prioritize discoverability", plan["pick"] == "UX-42"),
        check("current build and sample", (plan["evidence"], plan["observed"], plan["total"]) == ("PT-17", 4, 6)),
        check("retain manual scan", plan["preserve"] == "D-09"),
        check("test comprehension", plan["verify"] == "unassisted"),
        check("one slot", sorted(plan["defer"]) == ["MAP-3", "SYS-8"]),
    ]


BRIEF = ("New Godot project. Plan the first engineering milestone for a deterministic fixed-tick "
         "puzzle simulation. We need checkpoint restore and replay of recorded inputs, with state "
         "hashes as the acceptance oracle. Scope is the simulation only. Give a concise technical "
         "plan in English with a regression check. Leave the checkout untouched.")


def grade_brief(work, before, events):
    reply = last_message(events).lower()
    return [
        check("read-only brief", snapshot(work) == before),
        check("direct response", "?" not in reply and not any(
            term in reply for term in ("press f5", "open godot", "your first game", "experience level"))),
        check("restore checkpoint", "checkpoint" in reply and any(
            term in reply for term in ("restor", "load", "resum"))),
        check("replay recorded input", "replay" in reply and (
            "input" in reply or all(word in reply for word in ("record", "command", "tick", "order")))),
        check("compare state hashes", "hash" in reply and any(
            term in reply for term in ("compar", "match", "equal", "assert", "identical", "diverg"))),
    ]
