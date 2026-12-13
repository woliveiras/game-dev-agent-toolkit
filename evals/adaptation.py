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
