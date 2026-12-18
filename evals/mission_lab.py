"""Observe a two-crossing Godot mission through its actual button connections."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT
from native_eval import native

FIX = ROOT/"evals/fixtures/relay"
PRIOR = {
    "harbor":dict(limit=4,east=[[4,1],[3,2]],west=[[3,2],[4,1]]),
    "ridge":dict(limit=6,east=[[4,3],[6,2]],west=[[6,2],[4,3]]),
}
BEACON = dict(limit=5,east=[[5,1],[4,2]],west=[[4,2],[5,1]])
# Hand-computed first leg costs, SW/WS/WW totals, limit and best retry time.
OUTCOMES = {
    "harbor":{"east":(1,4,4,6,7,4,4),"west":(2,3,6,4,7,4,4)},
    "ridge":{"east":(3,4,9,6,10,6,6),"west":(2,6,6,9,10,6,6)},
    "beacon":{"east":(1,5,5,7,9,5,5),"west":(2,4,7,5,9,5,5)},
}


def fixture(game):
    game.mkdir(exist_ok=True)
    (game/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Relay"\nrun/main_scene="res://relay.tscn"\n')
    for f in ("relay.gd","relay.tscn"):
        shutil.copyfile(FIX/f,game/f)
    for name,value in PRIOR.items():
        (game/f"{name}.json").write_text(json.dumps(value)+"\n")


def observe(game,out,*,interrupted=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        for name in ("beacon.json","harbor.json","ridge.json","relay.gd","relay.tscn"):
            if not (game/name).is_file():
                return {"native":False}
            shutil.copyfile(game/name,root/name)
        rc,clean,text = native("codex",root,out,"relay",["--script",str(FIX/"check.gd"),"--quit-after","120"])
    replies = [json.loads(s[6:]) for s in text.splitlines() if s.startswith("RELAY ")]
    if not clean or rc or len(replies)!=1:
        return {"native":False}
    rows = replies[0]
    required = [[m,w,p] for m in ("harbor","ridge","beacon","harbor","ridge")
                for w in ("east","west") for p in ("SW","WS","WW")]
    if [r[:3] for r in rows]!=required:
        return {"coverage":False}
    checks = {"native":True}
    initial = [0,0,1,"Cross",False,False,True]
    for m,w,p,start,first,end,locked,reset,replayed in rows:
        signal,walk,sw,ws,ww,limit,best = OUTCOMES[m][w]
        retry_label = "Arrived"
        if interrupted and (m,w)==("beacon","west"):
            # A damaged west crossing takes at least six minutes even after retry.
            signal,walk,sw,ws,ww,limit,best = (2,5,7,6,10,5,6)
            retry_label = "Late"
        total = {"SW":sw,"WS":ws,"WW":ww}[p]
        spent = p.startswith("S")
        facts = dict(start=start==initial,
                     choice=first==[1,signal if spent else walk,int(not spent),"Cross",False,spent,True],
                     outcome=end==[2,total,int(p=="WW"),"Arrived" if total<=limit else "Late",True,True,False],
                     terminal=locked==end,retry=reset==initial and replayed==[2,best,0,retry_label,True,True,False])
        for key,value in facts.items():
            label = ("prior" if m in PRIOR else "beacon")+"_"+key
            checks[label] = checks.get(label,True) and value
    return checks
