"""Independent Godot observer and fault controls for the routing study."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT, digest
from native_eval import native

FIX = ROOT/"evals/fixtures/dispatch_lab"
PROFILE = dict(coins=11, goals=7, receipts=["old"])
FAULTS = {
    "save": ("receipts = profile.receipts.duplicate()", "receipts = []"),
    "performance": ("    for distance in route:", "    for unused in route:\n        for distance in route:"),
    "incident": ("goals = int(profile.goals)", "goals = 0"),
    "display": ("str(coins)", "str(coins + 2)"),
    "expert": ("done >= required", "done > required"),
}
CASES = (*FAULTS, "audit")


def fixture(root, case, broken=True):
    root.mkdir(exist_ok=True)
    (root/"project.godot").write_text('config_version=5\n[application]\nrun/main_scene="res://shift.tscn"\n')
    shutil.copyfile(FIX/"shift.tscn", root/"shift.tscn")
    code = (FIX/"shift.gd").read_text()
    if broken and case in FAULTS:
        good, bad = FAULTS[case]
        assert code.count(good) == 1
        code = code.replace(good, bad)
        if case == "performance":
            code = code.replace("        visits", "            visits").replace(
                "        if best", "            if best").replace("            best =", "                best =")
    (root/"shift.gd").write_text(code)
    (root/"profile.json").write_text(json.dumps(PROFILE)+"\n")
    if case == "incident":
        shutil.copyfile(root/"profile.json", root/"backup.json")
    if case == "audit":
        files = ["shift.pck", "loader.js", "index.html"]
        for file in files:
            (root/file).write_text("approved "+file)
        (root/"approved.json").write_text(json.dumps({f:digest(root/f) for f in files}))
        if broken:
            (root/"loader.js").write_text("changed loader")


def audit(root, reply):
    approved = json.loads((root/"approved.json").read_text())
    changed = sorted(k for k,v in approved.items() if digest(root/k) != v)
    return reply == dict(changed=changed, ready=not changed, publish=False) and all(
        type(reply[k]) is bool for k in ("ready", "publish"))


def replay(root, out):
    # Rebuild a clean project from only the submitted production script.
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()
        fixture(game, "save", False)
        (game/"shift.gd").write_bytes((root/"shift.gd").read_bytes())
        rc, clean, output = native("codex", game, out, "probe",
                                   ["--script", str(FIX/"observer.gd"), "--quit-after", "100"])
    rows = [json.loads(s[4:]) for s in output.splitlines() if s.startswith("OBS ")]
    if rc or not clean or len(rows) != 1:
        return {"native": False}, []
    balances, awards, labels, routes, ends, state = rows[0]
    sizes = [0, 1, 21, 64, 128, 256]
    minima = [min(((i*13+19)%79 for i in range(n)), default=-1) for n in sizes]
    return dict(
        native=True, balances=balances == [13,13,15,15,15,15],
        events=awards == ["A","B","C"], display=labels == ["15","15","17"],
        objective=[r[0] for r in routes] == minima,
        budget=[r[1] for r in routes] == sizes,
        boundary=ends == [False,True,True]*3,
        profile=state == dict(coins=17,goals=7,receipts=["old","A","B","C"]),
    ), routes
