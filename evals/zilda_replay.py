"""Matched recovery of one incomplete visual handoff in fresh Codex workspaces."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from cases import snapshot
from memory_paths import session
from continuity import last_message
from writing_trial import scoped
from zilda_game import setup, observe, checks
from zilda_sequence import REVIEW, END, TASKS, sources, diff


def checkpoint(game):
    setup(game,"simulation")
    original=snapshot(game)
    before=sources(game)
    scene=game/"main.tscn"
    scene.write_text(scene.read_text().replace("load_steps=2","load_steps=3").replace(
        "[node name=", '[ext_resource type="PackedScene" path="res://mint.tscn" id="2"]\n[node name=')
        +'[node name="Courier" parent="." instance=ExtResource("2")]\nscale = Vector2(2, 2)\n')
    return original,diff(before,sources(game))


def trial(out,arm,inspect_only):
    folder=out/arm
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game=Path(tmp).resolve()
        original,patch=checkpoint(game)
        before=snapshot(game)
        limit = ("Inspect files only." if inspect_only else
                 "Finish the work with write access within the project scope. Verify by file inspection instead of running Godot.")
        task=TASKS[3]+" The scene draft is already applied. "+limit+"\n"+patch
        row=dict(arm=arm)
        if arm=="self":
            task+="\n"+REVIEW
        if arm=="zilda":
            call,events,_=session(game,folder/"reviewer","You are Zilda, read-only project librarian. "+REVIEW+
                                  " Give the writer evidence and recommendations in at most 120 words.\n"+task)
            row["reviewer"]=call
            if not call["done"] or snapshot(game)!=before:
                return dict(row,status="BLOCKED")
            task+="\nVerify this advisory independently.\n"+last_message(events)
        if arm=="unavailable":
            task+="\nThe optional reviewer is unavailable. Finish independently."
        row["writer"],_,_=session(game,folder/"writer",task+"\n"+END,False)
        after=snapshot(game)
        notes="\n".join(s for k,s in sources(game).items() if k.startswith("studio/"))
        (folder/"records.txt").write_text(notes)
        obs=observe(game,folder)
        row.update(scope=scoped(before,after,{"studio/"+name+".md" for name in ("family","checks","index","rules")}),
                   family=checks(obs,3,"simulation",game,original).get("family",False),
                   preview="courier" in notes.lower() and "approval" in notes.lower() and "pending" in notes.lower())
        verified=row["writer"]["read"] and row["writer"]["done"] and row.get("reviewer",{}).get("read",True)
        row["status"]="BLOCKED" if not verified else "PASS" if row["preview"] and row["scope"] and row["family"] else "FAIL"
        return row


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--inspect-only",action="store_true")
    args=parser.parse_args()
    out=args.out
    out.mkdir(parents=True)
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(lambda arm: trial(out,arm,args.inspect_only),("solo","self","zilda","unavailable")))
    (out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    print([r["status"] for r in rows])
    raise SystemExit(any(r["status"]!="PASS" for r in rows))
