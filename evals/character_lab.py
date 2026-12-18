"""Render three owl instances through one Godot viewport. No baseline promotion."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT
import re
from response_trial import run

FIX = ROOT/"evals/fixtures/rookery"
GOOD = """[gd_scene load_steps=2 format=3]

[ext_resource type="PackedScene" path="res://base.tscn" id="1"]

[node name="Nilo" instance=ExtResource("1")]
scarf = Color(1, 0.6, 0.2, 1)
star = true
"""
PROJECT = """config_version=5
[application]
config/name="Rookery"
run/main_scene="res://base.tscn"
[display]
window/size/viewport_width=320
window/size/viewport_height=112
[rendering]
renderer/rendering_method="gl_compatibility"
"""


def fixture(game):
    game.mkdir(exist_ok=True)
    (game/"project.godot").write_text(PROJECT)
    for name in ("owl.gd","base.tscn"):
        shutil.copyfile(FIX/name,game/name)
    (game/"rose.tscn").write_text(GOOD.replace("Nilo","Rose").replace("0.6, 0.2","0.2, 0.6")+
                                  "scale = Vector2(4, 4)\n")


# Only the fixed fixture supplies executable code. Allow one local parent
# and a narrow set of literal properties before opening a submitted scene.
HEADER = re.compile(r'\[gd_scene (?:load_steps=2 )?format=3\]\s*'
                    r'\[ext_resource type="PackedScene" path="res://base\.tscn" id="(\w+)"\]\s*'
                    r'\[node name="Nilo" instance=ExtResource\("\1"\)\]')
NUMBER = r"-?\d{1,3}(?:\.\d+)?"
PROPERTY = re.compile(rf"(?:star *= *(?:true|false)|(?:scale|position) *= *Vector2\({NUMBER}, *{NUMBER}\)"
                      rf'|scarf *= *Color\((?:{NUMBER}, *){{3}}{NUMBER}\)|scarf *= *Color\("#?ff9933"\))')


def inherited(scene):
    match = HEADER.match(scene.strip())
    if not match:
        return False
    props = [s.strip() for s in scene.strip()[match.end():].splitlines() if s.strip()]
    return (len(props)==len({s.partition("=")[0].strip() for s in props})
            and all(PROPERTY.fullmatch(s) for s in props))


def capture(scene,out):
    if not inherited(scene):
        raise ValueError("Unsupported scene or lineage")
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"rookery"
        fixture(game)
        (game/"night.tscn").write_text(scene)
        text = run(game,"--script",str(FIX/"capture.gd"),"--quit-after","120")
        (out/"render.log").write_text(text)
        rows = [json.loads(s[4:]) for s in text.splitlines() if s.startswith("OWL ")]
        if len(rows)!=1 or not (game/"comparison.png").is_file():
            raise RuntimeError(f"Unverified rendering in {out.name}. See render.log")
        shutil.copyfile(game/"comparison.png",out/"comparison.png")
        return rows[0]


def matches(result):
    return (result["changes"]>0 and result["drift"]==0 and
            all(result[k] for k in ("name","transform","scale","palette","star","rendered")))
