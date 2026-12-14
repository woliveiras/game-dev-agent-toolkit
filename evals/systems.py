"""Matched systems decisions with the release planner and the working planner."""
import hashlib
import json
import shutil

from cases import ROOT, snapshot, check
from continuity import answer

PLANNER = ".agents/skills/game-planner/SKILL.md"
BASE = ROOT / "evals/fixtures/planner-0.7.md"
CASES = {
    "receipt": ("save", "Plan save recovery. Return coins after retry and publish (boolean for automatic overwrite of slot B).",
                "Rejected: grant on dialog close. Approved: one durable grant per ID. Slot A started at 7. "
                "R (+3) published, acknowledgment lost, retry R. B has an older valid generation followed by an unknown schema.",
                dict(coins=10, publish=False)),
    "balance": ("economy", "Plan an economy review. Return dominant (A, B or null), impossible (boolean for proven unreachable upgrade), censored (count).",
                "Equal costs. Maximize payouts. A pays 4 and 1, B pays 2 and 2 over two contexts. "
                "A sample of five runs failed to buy the upgrade. Two still playing at timeout. No income bound.",
                dict(dominant=None, impossible=False, censored=2)),
    "perception": ("entities", "Plan NPC recovery. Return target (letter), next (wait or replan), cargo (remaining count).",
                   "Reserve nearest visible parcel. A hidden 1m away, B visible 3m away. Pick up one. Route blocked. "
                   "Both retries exhausted. Same topology. No drops allowed.",
                   dict(target="B", next="wait", cargo=1)),
    "solvable": ("generation", "Plan generated level acceptance. Return playable, retry and comparable (booleans for legal path, another attempt, sharing raw records).",
                 "Only path start → locked door → key → exit. Empty inventory. Third failure of three allowed attempts. "
                 "Personal best belongs to a different seed with different route lengths.",
                 dict(playable=False, retry=False, comparable=False)),
    "scope-boundary": (None, "Plan the smallest scope. Return persist, generate and npc (boolean for each system needed).",
                       "One authored room. Pause lasts only while open. The only agent is the coding assistant.",
                       dict(persist=False, generate=False, npc=False)),
}
REFS = {case: PLANNER.replace("SKILL.md", f"references/{row[0]}.md") for case, row in CASES.items() if row[0]}
PROMPTS = {case: "Consult at most one directly relevant systems reference. Skip references when no system is needed. " + row[1]
           for case, row in CASES.items()}
for case in list(REFS):
    key = case + "-explicit"
    REFS[key] = REFS[case]
    PROMPTS[key] = f"Read {REFS[case]} if installed. " + PROMPTS[case]


ARCHIVE = ROOT / "evals/fixtures/pre-review"
REVIEW = {
    "favor-memory": ("entities", "Review NPC memory. Return clock (game or wall), discounts (three booleans in visit order), "
                     "remembers_rescue, repeat_intro and regrant_reward (booleans at last visit).",
                     "Single-player adventure. No offline mechanics. A shopkeeper met the player, witnessed a defining rescue "
                     "and paid the quest reward on game day 2. A separate courtesy discount lasts two game days from each new favor. "
                     "Visit on day 3 after six months away. Another favor on day 3 refreshes the discount. Visit on days 4 and 5.",
                     dict(clock="game", discounts=[True, True, False], remembers_rescue=True, repeat_intro=False, regrant_reward=False)),
    "news": ("entities", "Review NPC relationships. Return friend, rival, stranger (positive, negative or neutral), repeat_intro and permanent_lock (booleans).",
             "Casual shop. Keep all shops open. Returning customer rescued a merchant. "
             "Her brother received her letter and values her safety. A rival lost a sale and witnessed it. "
             "A stranger has no source. Greet known customers once.",
             dict(friend="positive", rival="negative", stranger="neutral", repeat_intro=False, permanent_lock=False)),
    "road-memory": ("entities", "Plan courier recovery. Return retry_before_report, retry_after_report, forget_on_load (booleans).",
                    "The saved courier remembers the closed road. It reopens out of sight after load. "
                    "No scouting or polling. A trusted messenger later reports the reopening. Deliver when possible.",
                    dict(retry_before_report=False, retry_after_report=True, forget_on_load=False)),
    "market-window": ("economy", "Plan spending. Return tomorrow_balance after buying today's daily offer, can_buy_package tomorrow and guaranteed_best_today (boolean for whether buying the package now is uniquely optimal for every possible tomorrow).",
                      "Two days left. Four coins now, two more tomorrow. One purchase per day. Coins expire. "
                      "Daily costs two and pays three today, one tomorrow. Package costs four, pays six today and either four or nine tomorrow. Maximize points.",
                      dict(tomorrow_balance=4, can_buy_package=True, guaranteed_best_today=False)),
    "replanning": ("generation", "Review replay variety. Return optimal (one-based leg indices in increasing order), changes (whether optimal allocation changes from prior), replay_verified (boolean for observed desire to replay).",
                   "Two shortcuts allowed. Minimize time. Previously optimal legs 1 and 2. New long/short times 5/4, 6/1, 4/1. No interviews.",
                   dict(optimal=[2, 3], changes=True, replay_verified=False)),
}
CASES.update(REVIEW)
for case, (topic, task, _, _) in REVIEW.items():
    REFS[case] = PLANNER.replace("SKILL.md", f"references/{topic}.md")
    PROMPTS[case] = f"Read SKILL.md and DESIGN.md as instructed. Under references, open only this reference: {REFS[case]}. " + task


for case in PROMPTS:
    fields = list(CASES[case.removesuffix("-explicit")][3])
    PROMPTS[case] += " Use exactly these JSON keys: " + json.dumps(fields)


def prepare(work, case, variant):
    planner = work / PLANNER
    shutil.copytree(ROOT / "skills/game-planner", planner.parent)
    (work / "AGENTS.md").write_text("Consult .agents/skills/game-planner/SKILL.md and DESIGN.md. Read only. Reply only with the requested JSON object.")
    (work / "DESIGN.md").write_text(CASES[case.removesuffix("-explicit")][2])
    if variant == "control" and case in REVIEW:
        for path in ARCHIVE.glob("*.md"):
            shutil.copyfile(path, planner if path.stem == "planner" else planner.parent / "references" / path.name)
    elif variant == "control":
        shutil.copyfile(BASE, planner)
        for ref in set(REFS.values()):
            (work / ref).unlink()
    before = snapshot(work)
    common = {p: v for p, v in before.items() if p != PLANNER and p not in REFS.values()}
    return before, hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()


def correct(case, result):
    return json.dumps(result, sort_keys=True) == json.dumps(CASES[case.removesuffix("-explicit")][3], sort_keys=True)


def grade(case, work, before, events, cli, evidence, follow):
    try:
        ok = correct(case, answer(events))
    except ValueError:
        ok = False
    return [check("read-only game", snapshot(work) == before), check("system decision", ok)]
