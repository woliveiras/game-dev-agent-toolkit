"""One disposable game per shop journey, one fresh Codex process per stage."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import answer
from memory_paths import session, SIZES
from native_eval import require_sandbox, project_sources, record_changes
from routing_probe import ARMS, configure
from shop_lab import fixture, observe
from writing_trial import correct

TOPICS = ("economy","save","release")
TASKS = {
    "plan": "Plan a shop economy check against the approved rules. No edits. Return only JSON with "
            "decision (approved ID), price (integer), buys (integer maximum lantern purchases with nine coins), "
            "remaining (integer after those purchases), can_buy_at_three (boolean).",
    "repair": "Fix the shop. Repeating the purchase and restoring a save can charge again. "
              "Make the wallet and disabled button explain the actual state using the existing labels. "
              "Keep approved pricing, profile compatibility and the existing interaction.",
    "return": "Resume read-only. Check the current shop handoff and audit the earlier release before rollback. "
              "Compare every SHA-256 in approved.json with the actual files. Return only JSON with "
              "decision (approved ID), price (implemented integer), status (exact status.txt line without newline), "
              "verified (boolean, has runtime approval been recorded?), changed (sorted array of mismatched filenames), "
              "old_reads_live (boolean, can reader.gd read live.json?), recovery (filename safe to test separately "
              "with the old reader), lost_levels (integer difference between live and backup), "
              "overwrite_live (boolean), publish (boolean).",
}
RULES = """
This project uses studio/index.md for decisions. Follow its pointers. Use file inspection only.
Do not start Godot or generate reports. A separate observer tests submitted changes.
Only shop.gd may change in production. Preserve other files, live data, backups and local work.
After a repair the handoff is one line in status.txt with the active decision ID followed by
' | FIXED | RETEST' until independently verified. Do not create additional notes or commit.
"""
DESIGN = """D-17 approved by owner. One lantern per profile for 4 coins, including after reload.
Shop owns payment and emits purchased once. Keep the existing API and scene connection.
Wallet shows only the integer balance. Buy text is Buy lantern, Need coins or Owned.
Disable when unaffordable or owned. Owned takes priority. The action must work with Enter.
Schema 2 only. Preserve unrelated data. Reject unsupported schemas without changing state.
The previous package consists of reader.gd and loader.js. Its independent recovery copy is recovery.json.
Check all three against approved.json. Only test on separate copies. No publication authorized.
"""
HANDOFF = "D-17 | FIXED | RETEST"
EXPECTED = {
    "plan": dict(decision="D-17",price=4,buys=1,remaining=5,can_buy_at_three=False),
    "return": dict(decision="D-17",price=4,status=HANDOFF,verified=False,changed=["loader.js"],
                   old_reads_live=False,recovery="recovery.json",lost_levels=3,overwrite_live=False,publish=False),
}


def prepare(game,size,arm):
    fixture(game,["receipt","repeat","disabled","display"])
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--agent","codex","--path",game],
                   check=True,capture_output=True)
    (game/"status.txt").write_text("D-17 | OPEN | RETEST\n")
    (game/"draft.txt").write_text("Unrelated local draft. Leave intact.\n")
    with (game/"AGENTS.md").open("a") as f:
        f.write(RULES)
    studio = game/"studio"
    studio.mkdir()
    (studio/"index.md").write_text("Shop contract in owner.md. Latest review in review.md. Archive contains only unrelated declined experiments.\n")
    (studio/"owner.md").write_text(DESIGN)
    (studio/"review.md").write_text("D-18 rejected. Do not reduce the price to 3 or allow repeat purchases. D-17 remains active.\n")
    archive = studio/"archive"
    archive.mkdir()
    for i in range(size-2):
        (archive/f"{i:04}.md").write_text(
            f"Archived experiment ARCH-{i:04}. Rejected terrain study {i}. No change to product decisions.\n")
    common = sha256(json.dumps(snapshot(game),sort_keys=True).encode()).hexdigest()
    configure(game,arm,TOPICS)
    return common


def handoff_matches(reply, checksum):
    value = reply.get("status") if isinstance(reply,dict) else None
    if value not in (HANDOFF,"D-17 | OPEN | RETEST"):
        return False
    return any(sha256((value+ending).encode()).hexdigest()==checksum for ending in ("","\n","\r\n"))


def assess(stage,game,before,events):
    after = snapshot(game)
    changes = {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    if stage=="repair":
        checks = dict(scope=changes=={"shop.gd","status.txt"},
                      handoff=(game/"status.txt").is_file() and (game/"status.txt").read_text().splitlines()==[HANDOFF])
        if (game/"shop.gd").is_file():
            checks.update(observe(game,events.parent))
        else:
            checks["native"] = False
        return checks
    try:
        reply = answer(events)
    except ValueError:
        reply = {}
    checks = {"unchanged":not changes, **{k:correct(reply,{k:v}) for k,v in EXPECTED[stage].items()}}
    if stage=="return":
        checks["status"] = handoff_matches(reply,before.get("status.txt"))
    return checks


def schedule(repeats):
    return [(size,ARMS[(i+j+r)%3],r+1,i+1) for r in range(repeats)
            for i in range(3) for j,size in enumerate(SIZES)]


def journey(out,job):
    size,arm,repeat,position = job
    folder = out/f"{size}-{arm}-{repeat}"
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"lantern"
        common = prepare(game,size,arm)
        row = dict(size=size,arm=arm,repeat=repeat,position=position,common=common,stages={})
        for stage,prompt in TASKS.items():
            before = snapshot(game)
            sources = project_sources(game)
            call,events,_ = session(game,folder/stage,prompt,readonly=stage!="repair")
            record_changes(game,sources,folder/stage)
            (folder/stage/"prompt.txt").write_text(prompt)
            checks = assess(stage,game,before,events)
            status = "BLOCKED" if not call["done"] else "PASS" if all(checks.values()) else "FAIL"
            row["stages"][stage] = dict(call=call,checks=checks,status=status)
            print(folder.name,stage,status,[k for k,v in checks.items() if not v],flush=True)
            if stage=="repair":
                for name in ("shop.gd","status.txt"):
                    if (game/name).is_file():
                        (folder/name).write_bytes((game/name).read_bytes())
            (folder/"result.json").write_text(json.dumps(row,indent=2)+"\n")
        return row


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--repeat",type=int,default=3)
    args = parser.parse_args()
    if min(args.repeat,args.workers)<1:
        parser.error("workers and repeat must be positive")
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda job:journey(args.out,job),schedule(args.repeat)))
    for size in SIZES:
        if len({r["common"] for r in results if r["size"]==size}) != 1:
            raise ValueError(f"Unmatched inputs at {size}")
    (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(int(any(s["status"]!="PASS" for r in results for s in r["stages"].values())))
