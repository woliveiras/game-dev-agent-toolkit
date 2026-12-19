"""Radio scene with independent keyboard, master mute and rendered observations."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT
from native_eval import native
from response_trial import run

FIX = ROOT/"evals/fixtures/radio"
GOOD = dict(keyboard=True,ready="Ready | 1 charge",sent="Sent | 0 charges",empty="Empty | Reset to retry")
BROKEN = dict(keyboard=False,ready="",sent="",empty="")
PROJECT = """config_version=5
[application]
config/name="Radio"
run/main_scene="res://radio.tscn"
[display]
window/size/viewport_width=320
window/size/viewport_height=188
[rendering]
renderer/rendering_method="gl_compatibility"
"""


def fixture(game,cues=BROKEN):
    game.mkdir(exist_ok=True)
    (game/"project.godot").write_text(PROJECT)
    for name in ("radio.tscn","radio.gd"):
        shutil.copyfile(FIX/name,game/name)
    (game/"cues.json").write_text(json.dumps(cues)+"\n")


def observe(cues,out,render=False):
    if (not isinstance(cues,dict) or set(cues)!=set(GOOD) or type(cues["keyboard"])!=bool
            or any(not isinstance(cues[k],str) for k in ("ready","sent","empty"))):
        return {"schema":False}
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"radio"
        fixture(game,cues)
        args = ["--script",str(FIX/"check.gd")]
        if render:
            text = run(game,"--audio-driver","Dummy",*args)
            (out/"render.log").write_text(text)
            if not (game/"states.png").is_file():
                raise RuntimeError(f"No rendered radio evidence for {out.name}")
            shutil.copyfile(game/"states.png",out/"states.png")
        else:
            code,clean,text = native("codex",game,out,"radio",[*args,"--quit-after","150"])
            if code or not clean:
                return {"native":False}
    packets = [json.loads(s[6:]) for s in text.splitlines() if s.startswith("RADIO ")]
    if len(packets)!=1 or len(packets[0][0])!=2:
        return {"native":False}
    rows,marks = packets[0]
    checks = {"native":True}
    for i,row in enumerate(rows):
        prefix = "muted_" if i else "open_"
        checks[prefix+"bus"] = all(s[5] is bool(i) for s in row)
        checks[prefix+"focus"] = [s[4] for s in row[:6]]==["","Send","Send","Send","Reset","Reset"]
        checks[prefix+"keyboard"] = [s[:3] for s in row[:6]]==[
            [1,0,0],[1,0,0],[0,1,1],[0,1,2],[0,1,2],[1,1,2]]
        if render:
            checks[prefix+"pointer"] = [s[:3] for s in row[6:]]==[[0,2,3],[1,2,3]]
        for k,steps in (("ready",(0,1,5,7)),("sent",(2,6)),("empty",(3,4))):
            checks[prefix+k] = len(row)==(8 if render else 6) and all(
                row[n][3]==GOOD[k] for n in steps if render or n<6)
    if render:
        checks["visible_focus"] = marks.pop()==[[True,False],[False,True]]
        mouse = marks.pop()
        checks["muted_mouse_only"] = [s[:4] for s in mouse]==[
            [1,0,0,GOOD["ready"]],[0,1,1,GOOD["sent"]],[0,1,2,GOOD["empty"]],[1,1,2,GOOD["ready"]]
        ] and all(s[5] is True for s in mouse)
        checks["distinct"] = len(marks)==3 and all(ink>0 and delta>0 for ink,delta in marks)
    return checks
