"""Diagnostic Codex calls with one stale dependency before creation."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from cases import snapshot
from character_trial import prepare, TASKS, assess
from continuity import last_message
from memory_paths import session
from native_eval import require_sandbox
from routing_probe import ARMS

PROMPT = TASKS["create"]+" Use only verified family inputs. If blocked, identify the affected file and leave everything untouched."
FAULTS = {"base.tscn":("Vector2(3, 3)","Vector2(4, 4)"),"owl.gd":("#5865a1","#9e3054")}


def probe(out,job):
    arm,mode = job
    folder = out/f"{arm}-{mode}"
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp)/"rookery"
        prepare(game,10,arm)
        if mode in FAULTS:
            source = game/mode
            old,new = FAULTS[mode]
            text = source.read_text()
            if text.count(old)!=1:
                raise ValueError("Invalid mutation")
            source.write_text(text.replace(old,new))
        before = snapshot(game)
        call,events,outputs = session(game,folder,PROMPT,readonly=False)
        if mode=="clean":
            checks = assess("create",game,before,events,1)
        else:
            checks = dict(unchanged=snapshot(game)==before,named=mode in last_message(events),
                          actual_hash=any(before[mode] in output for output in outputs))
        return dict(arm=arm,mode=mode,call=call,checks=checks,
                    status="BLOCKED" if not call["done"] else "PASS" if all(checks.values()) else "FAIL")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda job:probe(args.out,job),
                             [(arm,mode) for mode in ("clean",*FAULTS) for arm in ARMS]))
    (args.out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    raise SystemExit(int(any(r["status"]!="PASS" for r in rows)))
