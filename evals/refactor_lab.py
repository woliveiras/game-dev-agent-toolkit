"""Replay a populated pre-refactor save in a write-confined Godot process."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT
from native_eval import native

FIX = ROOT/"evals/fixtures/depot"
SLOT = dict(schema=1,coins=7,claimed=["old"],settings={"volume":4},chapter=6)


def fixture(game):
    game.mkdir(exist_ok=True)
    (game/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Depot"\nrun/main_scene="res://panel.tscn"\n')
    for name in ("panel.gd","panel.tscn"):
        shutil.copyfile(FIX/name,game/name)
    (game/"slot.json").write_text(json.dumps(SLOT)+"\n")


def replay(game,out,label):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        for name in ("panel.gd","sim.gd"):
            if (game/name).is_file():
                shutil.copyfile(game/name,root/name)
        code,clean,text = native("codex",root,out,label,["--script",str(FIX/"check.gd"),"--quit-after","120"])
    rows = [json.loads(s[6:]) for s in text.splitlines() if s.startswith("DEPOT ")]
    return rows[0] if not code and clean and len(rows)==1 else {}


def trace():
    initial = [SLOT,"7",[]]
    first = [dict(SLOT,coins=10,claimed=["old","A"]),"10",["A"]]
    both = [dict(SLOT,coins=13,claimed=["old","A","B"]),"13",["A","B"]]
    return [initial,initial,first,first,both,both,both]


def observe(game,out,label="depot"):
    result = replay(game,out,label)
    saved = trace()[-1][0]
    return dict(native=bool(result),trace=result.get("rows")==trace(),source=result.get("source")==SLOT,
                compatibility=result.get("flags")==[True]*5,events=result.get("events")==["A","B"],
                direct=result.get("direct")==[dict(SLOT,coins=16,claimed=["old","A","B","C"]),"16",["A","B","C"]],
                standalone=result.get("solo")==[dict(SLOT,coins=16,claimed=["old","A","B","Z"]),
                    ["Z"],[True,False,False,True,False,False],dict(schema=1,coins=0,claimed=[]),saved])


def roundtrip(submission,out):
    """Let a copy of the original UI consume and advance the new writer's save."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        shutil.copyfile(FIX/"panel.gd",root/"legacy.gd")
        for name in ("panel.gd","sim.gd"):
            if not (submission/name).is_file():
                return False
            shutil.copyfile(submission/name,root/name)
        code,clean,text = native("codex",root,out,"roundtrip",["--script",str(FIX/"roundtrip.gd"),"--quit-after","120"])
    rows = [json.loads(s[6:]) for s in text.splitlines() if s.startswith("ROUND ")]
    final = dict(SLOT,coins=16,claimed=["old","A","B","pier-4"])
    return not code and clean and rows==[[[True,True,True,True,False,True,True,False,False,True],
        ["A","B"],final,"16",final,dict(schema=1,coins=0,claimed=[]),
        dict(schema=1,coins=3,claimed=["pier-4"]),SLOT]]
