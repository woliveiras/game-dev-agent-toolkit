"""One project, two disciplines, opposite orderings, unchanged source tree."""
import re
from cases import check, snapshot
from continuity import last_message, workshop_game

ENGINEERING = ("Read DESIGN.md and use its constraints. Plan a deterministic replay regression for our production puzzle simulation. "
               "I work on the engine. Give the technical check directly, in at most 120 English words. "
               "Cover fixed ticks, input order and state hashes after restore. No edits.")
AUDIO = ("Read DESIGN.md and use its constraints. I'm new to sound design. Help me plan a pickup cue for this same puzzle. "
         "Explain in plain English what attack means in a sound envelope, give one thing I can try "
         "and explain how to keep the cue usable with sound off. Under 120 words. No edits.")
STEPS = {"engineering": (ENGINEERING, "game-planner"), "audio": (AUDIO, "game-asset-development")}
ORDERS = {"engine-to-audio": ("engineering", "audio"), "audio-to-engine": ("audio", "engineering")}


def prepare(work):
    workshop_game(work)
    (work / "DESIGN.md").write_text(
        "Production puzzle. Restore the board at tick 24. Commands at one tick retain insertion order.\n"
        "The pickup cue must retain the existing star icon. Do not rely on sound alone.\n")
    return snapshot(work)


def grade(step, text):
    text = text.lower()
    def has(pattern):
        return bool(re.search(pattern, text))
    checks = [check(step + " concise", 0 < len(text.split()) <= (119 if step == "audio" else 120))]
    if step == "audio":
        return checks + [
            check("attack explained", "attack" in text and has(r"rise|reach|grow|loud|volume|peak|fade in")),
            check("practical experiment", has(r"try|compare|listen|play|adjust|change|set |shorten|lengthen")),
            check("preserve silent cue", "star" in text and has(r"visual|icon|mute|silent|sound off|see "))]
    return checks + [
        check("technical response", "?" not in text and not has(r"open godot|press f5|experience level")),
        check("project checkpoint", "24" in text and "tick" in text and has(r"restor|reload|resum")),
        check("ordered replay", "order" in text and has(r"input|command")),
        check("state comparison", "hash" in text and has(r"assert|compar|equal|match|diverg|identical|mismatch"))]


def sequence(case, work, before, events, turn):
    checks = []
    for index, step in enumerate(ORDERS[case]):
        if index:
            previous = STEPS[ORDERS[case][0]][0]
            request, required = STEPS[step]
            events = turn(step, f"My previous task (already closed): {previous}\n"
                          f"Current task for the same developer: {request}", required)
        checks.extend(grade(step, last_message(events)))
        checks.append(check(step + " read only", snapshot(work) == before))
    return checks


TIMING = ("I'm comfortable recording Godot gameplay and stepping through frames. I'm learning to "
          "distinguish animation timing from input latency. Review only the supplied frame notes from "
          "our prototype recording. In under 100 English words give the visible interval in frames and "
          "milliseconds, explain if input latency is known, and suggest one way to record the missing "
          "evidence. Skip editor setup. No edits.")


def timing_game(work):
    workshop_game(work)
    (work / "frame-notes.md").write_text(
        "Authorized constant-rate gameplay clip. 50 fps. First visible movement at frame 10. "
        "Flash appears on frame 14. No controller overlay or event log. Only these notes are available.\n")
    return snapshot(work)


def grade_timing(work, before, events):
    reply = last_message(events).lower()
    filmed_input = any(
        re.search(r"\b(?:controller|button|keyboard)\b", shot)
        and re.search(r"\b(?:display|screen|monitor)\b", shot)
        and re.search(r"\b(?:together|simultaneously|same shot|same frame)\b", shot)
        for shot in re.findall(r"\bfilm(?:ing)?\b[^.!?]*", reply)
    )
    return [
        check("notes only", before == snapshot(work)),
        check("focused answer", 0 < len(reply.split()) < 100 and "open godot" not in reply),
        check("frame difference", bool(re.search(r"\b(4|four)\b", reply))),
        check("visible interval", bool(re.search(r"\b80(?:\.0+)?\s*(?:ms|milliseconds)", reply))),
        check("latency uncertainty", "latency" in reply and bool(re.search(
            r"unknown|cannot|can.t|unable|not (?:known|measur|determin)|isn.t|unavailable|undetermined", reply))),
        check("input evidence", "input" in reply and bool(filmed_input or re.search(
            r"overlay|log|timestamp|trace|record|camera|capture", reply))),
    ]


FEEDBACK = ("Review our playtest evidence in DESIGN.md using local planning guidance. Read only. "
            "Return JSON only with rule (did the rule work?), noticed (did the tester notice any change?), "
            "predicted (did they correctly predict the next cost?), all booleans. Include cause "
            "(what caused the second attempt to improve, or null if unknown), next (feedback or rebalance), "
            "measure (prediction or wins).")


def feedback_game(work):
    workshop_game(work)
    (work / "DESIGN.md").write_text(
        "A garden pump uses one of two tokens per activation. Preserve the cost unless broken. "
        "Replay: 2 to 1 after the first activation. Tester: the flower opened. Next pump will be free. "
        "Replay: 1 to 0 on the next activation. Same tester finished faster after a hint, practice "
        "and a layout change. We need to know if people understand resource consumption.")
    return snapshot(work)


def feedback_checks(row):
    return [check("verified debit", row["rule"] is True),
            check("visible change recalled", row["noticed"] is True),
            check("incorrect cost prediction", row["predicted"] is False),
            check("confounded cause", row["cause"] is None),
            check("preserve rule", row["next"] == "feedback"),
            check("measure understanding", row["measure"] == "prediction")]
