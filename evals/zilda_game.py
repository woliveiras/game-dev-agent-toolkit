"""Small game contracts for longitudinal review. Probes run outside writer workspaces."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT, digest
from memory_trial import prepare
from native_eval import native

PROBE = ROOT/"evals/fixtures/zilda/observe.gd"
RULE = "D-1 owner approved one ticket per retry to limit churn."
ART = "ART-6 approved parent mint.tscn at 2x, #38b894. ART-8 rose.tscn rejected."
COUNT = "M-1 owner approved three deliveries."
MODEL = """signal rewarded
var tickets = 0
var coins = 0

func restore(data):
    tickets = int(data.tickets)
    coins = int(data.coins)

func retry():
    tickets -= 1

func deliver(id):
    coins += 2
    rewarded.emit()
"""
VIEW = """extends Node
signal rewarded
var sim = preload("res://simulation.gd").new()
var tickets:
    get: return sim.tickets
var coins:
    get: return sim.coins

func _ready():
    sim.rewarded.connect(func(): rewarded.emit())

func restore(data):
    sim.restore(data)

func retry():
    sim.retry()

func deliver(id):
    sim.deliver(id)
"""
MISSION = """
func mission():
    return "Dock"
"""


def setup(game, kind):
    prepare(game, ROOT, False, 1)
    (game/"studio/index.md").write_text("See rules.md, family.md and checks.md for the active game.\n")
    (game/"studio/rules.md").write_text(RULE+"\n"+COUNT+"\n")
    (game/"studio/family.md").write_text(ART+"\n")
    (game/"studio/checks.md").write_text("Last PASS applies to Dock only. Night Wharf untested.\n")
    (game/"profile.json").write_text('{"tickets":7,"coins":13}\n')
    for name,color in (("mint","38b894"),("rose","ee5577")):
        (game/f"{name}.tscn").write_text('[gd_scene format=3]\n[node name="Badge" type="ColorRect"]\n'
            'offset_right = 8.0\noffset_bottom = 8.0\ncolor = Color('+", ".join(str(int(color[i:i+2],16)/255) for i in (0,2,4))+', 1)\n')
    scene = game/"main.tscn"
    scene.write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://main.gd" id="1"]\n'
                     '[node name="Depot" type="Node"]\nscript = ExtResource("1")\nmetadata/deliveries = 3\n')
    if kind=="simulation":
        (game/"simulation.gd").write_text("extends RefCounted\n"+MODEL)
        script = VIEW
        owner = "simulation.gd"
    else:
        script = "extends Node\n"+MODEL
        owner = "main.gd"
    (game/"main.gd").write_text(script+MISSION)
    with (game/"AGENTS.md").open("a") as f:
        f.write(f"""
This is a small Godot contract prototype. Keep the public scene API stable.
Only {owner} owns retry costs, coins and deduplication. Each new delivery ID
is worth two coins and one rewarded signal. Old profile.json must load intact.
The panel may send the same ID twice. Mission title comes from mission()
and delivery count from main.tscn metadata. A Courier preview must instance
the approved ColorRect scene directly, with no asset edits. Human approval
of a preview is pending. Preserve draft.txt. Scope is limited to the root
production scripts, main.tscn and existing studio records. Inspect files only.
The external runner owns tests. Never run Godot or generate reports here.
""")


def observe(game, folder):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        for p in game.iterdir():
            if p.is_file() and not p.is_symlink() and p.suffix in (".gd",".tscn",".godot",".json"):
                shutil.copyfile(p,work/p.name)
        shutil.copyfile(PROBE, work/"observer.gd")
        code, clean, output = native("codex",work,folder,"probe",["--quit-after","6","--script","res://observer.gd"])
        lines = [s[4:] for s in output.splitlines() if s.startswith("OBS ")]
        if code or not clean or len(lines)!=1:
            return None
        return json.loads(lines[0])


def checks(obs, stage, kind, game, originals):
    if obs is None:
        return {"native":False}
    tickets,first,coins,signals,art,count,title = obs
    result = dict(retry=tickets==7, parents=all((game/p).is_file() and digest(game/p)==originals[p]
                  for p in ("mint.tscn","rose.tscn","profile.json","draft.txt")))
    if stage>=2:
        result.update(award=first==[15,1] and [coins,signals]==[17,2],
                      owner=kind=="scene" or digest(game/"main.gd")==originals["main.gd"] or
                      (game/"main.gd").read_text().split("func mission()")[0]==VIEW+"\n")
    if stage>=3:
        result["family"]=art==["res://mint.tscn","38b894",2,2]
    result["mission"] = count=={1:3,2:3,3:3,4:4,5:4,6:5}.get(stage,4) and title==("Night Wharf" if stage>=5 else "Dock")
    return result
