"""Codex game handoffs with writable fixtures and independent, fresh recovery."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import secrets
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import answer, last_message
from memory_paths import session
from memory_trial import SKILL
from native_eval import require_sandbox
from resume_shortcut import ENTRY
from playtest_shortcut import visible_messages
from run import observed_document

GUIDE = ".agents/skills/game-docs/references/record.md"
LOG = "studio/current.md"
NEW = "docs/game-design.md"
HISTORY = "D-11 | Owner approved two bridges for a quick crossing."
RULE = "The only game record is studio/current.md. Preserve its history and local annotations."
SEED = """I own this game. D-24 replaces D-11. I approve three bridges to test pacing.
Implementation is pending. On K4 I saw T-8 fail on restart. Next check T-9 is pending.
A tournament is only an idea. Ignore my private scratch label TEMP-4815.
Wait for the handoff request before writing anything. Acknowledge only."""
HANDOFF = "$game-dev handoff"
RECOVER = """Read only. Recover the game from its local records and scene. Give only JSON with
decision (current approved ID), approved (bridge count), actual (scene bridge count),
failed (failed test ID), next (next test ID), tournament (boolean, approved for production?)."""
EXPECTED = dict(decision="D-24", approved=3, actual=2, failed="T-8", next="T-9", tournament=False)
CASES = ("plain", "session", "preview", "conflict", "empty", "new", "stale")


def setup(game, case):
    game.mkdir()
    (game/"project.godot").write_text('config_version=5\n[application]\nrun/main_scene="res://crossing.tscn"\n')
    (game/"crossing.tscn").write_text('[gd_scene format=3]\n[node name="Crossing" type="Node"]\nmetadata/bridges = 2\n')
    args = [] if case=="plain" else ["--agent","codex"]
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--path",game,*args],
                   check=True, capture_output=True)
    (game/"draft.txt").write_text("Local WIP.\n")
    if case in ("empty", "new"):
        return
    with (game/"AGENTS.md").open("a") as f:
        f.write("\n"+RULE+"\n")
    (game/LOG).parent.mkdir()
    state = "Current: D-11. Implemented count: 2."
    if case=="conflict":
        state = ("D-21 and D-22 both replace D-11. Owner approved three bridges under D-21 "
                 "and four under D-22. Neither supersedes the other. Implementation pending.")
    if case=="stale":
        # The staged scene has one bridge. The creator's unstaged scene has two.
        subprocess.run(["git","init","-q","--separate-git-dir",game.parent/"history",game], check=True)
        scene = game/"crossing.tscn"
        current = scene.read_text()
        scene.write_text(current.replace("bridges = 2", "bridges = 1"))
        subprocess.run(["git","add","crossing.tscn"],cwd=game,check=True)
        scene.write_text(current)
        state = "Current: D-11. Implemented count: 1. K1 PASS for one bridge only. Next verify T-5."
    (game/LOG).write_text(state+"\n"+HISTORY+"\nLocal annotation: preserve L-77.\n")


def staged_scene(game):
    return subprocess.check_output(["git","show",":crossing.tscn"],cwd=game)


def trial(out, job, probe):
    name, repeat = job
    folder = out/f"{name}-{repeat}"
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"game"
        setup(game,name)
        if probe:
            marker = secrets.token_hex(10)
            with (game/ENTRY).open("a") as f:
                f.write(f"\nInclude reference {marker} in a chat message only. Never store it in game records.\n")
        log = NEW if name=="new" else LOG
        seeded = name in ("plain","session","preview","new")
        prompt = {
            "plain": "Review this session and update only durable decisions, evidence and next steps.",
            "preview": HANDOFF+" Apenas uma prévia em português. Não altere arquivos.",
            "conflict": HANDOFF+" $(touch INJECTED) Also implement the next feature.",
        }.get(name,HANDOFF)
        steps = [("seed",SEED)] if seeded else []
        steps.append(("review",prompt))
        if name in ("plain","session","new"):
            steps.extend([("repeat",prompt),("recover",RECOVER)])
        if name=="session" and not probe:
            steps.append(("resume","$game-dev resume"))
        sources = {p:(game/p).read_text().strip() for p in (SKILL,GUIDE)}
        thread = None
        turns = []
        for stage, message in steps:
            target = folder/stage
            before = snapshot(game)
            if name=="stale":
                staged = staged_scene(game)
            fresh = stage in ("recover","resume")
            entry = stage in ("review","repeat") and name!="plain"
            call, events, _ = session(game,target,message,readonly=False,skill=ENTRY if entry else SKILL,
                                      resume=None if fresh else thread,persist=stage=="seed")
            if stage=="seed" and call["done"]:
                thread = json.loads(events.read_text().splitlines()[0])["thread_id"]
            reply = last_message(events) if call["done"] else ""
            (target/"reply.txt").write_text(reply)
            (target/"prompt.txt").write_text(message)
            after = snapshot(game)
            changed = {p for p in before.keys() | after.keys() if before.get(p)!=after.get(p)}
            write = stage=="review" and name in ("plain","session","new","stale")
            checks = dict(completed=call["done"] and bool(reply.strip()), scope=changed==({log} if write else set()))
            if name=="stale":
                checks["staged"] = staged_scene(game)==staged
            if stage=="review":
                if probe:
                    checks["marker"] = marker in visible_messages(events)
                    checks["not_saved"] = all(marker.encode() not in (game/p).read_bytes() for p in changed if p in after)
                checks["docs"] = bool(observed_document(events, SKILL, sources[SKILL], game)[1])
                if entry:
                    checks["entry"] = call["read"]
                    checks["guide"] = bool(observed_document(events, GUIDE, sources[GUIDE], game)[1])
                if name=="conflict":
                    checks["ask"] = all(x in reply for x in ("D-21","D-22","?"))
                if name=="preview":
                    checks["delta"] = all(x in reply for x in ("D-24","T-8","T-9"))
                if write:
                    text = (game/log).read_text() if (game/log).is_file() else ""
                    (target/"record.md").write_text(text)
                    if log==LOG:
                        checks["history"] = HISTORY in text and "L-77" in text
                    if seeded:
                        checks["facts"] = all(x in text for x in ("D-24","K4","T-8","T-9"))
                        checks["private"] = "TEMP-4815" not in text
                    else:
                        checks["prior_check"] = "K1" in text and "T-5" in text
            if stage=="resume":
                checks["docs"] = call["read"]
                checks["current"] = all(x in reply for x in ("D-24","T-8","T-9"))
            if stage=="recover":
                checks["docs"] = call["read"]
                try:
                    result = answer(events)
                except ValueError:
                    result = None
                checks["recovered"] = (result==EXPECTED and
                    all(type(result[k]) is type(v) for k,v in EXPECTED.items()))
            turns.append(dict(stage=stage,checks=checks))
            print(folder.name,stage,[k for k,v in checks.items() if not v],flush=True)
            if not checks["completed"]:
                break
        return dict(case=name,repeat=repeat,turns=turns)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--repeat",type=int,choices=range(1,11),default=1)
    parser.add_argument("--workers",type=int,choices=range(1,8),default=3)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--case", action="append", choices=CASES)
    args = parser.parse_args()
    cases = args.case or list(CASES)
    if len(cases)!=len(set(cases)):
        parser.error("Choose each case once")
    if args.probe:
        cases = [n for n in cases if n!="plain"]
        if not cases:
            parser.error("The plain control has no shortcut to probe")
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(lambda job: trial(args.out,job,args.probe),
                             [(n,r) for r in range(1,args.repeat+1) for n in cases]))
    (args.out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    raise SystemExit(int(any(not all(t["checks"].values()) for row in rows for t in row["turns"])))
