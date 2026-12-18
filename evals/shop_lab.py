"""A populated shop, immutable recovery inputs and a Godot transaction observer."""
import json
from pathlib import Path
import shutil
import tempfile

from cases import ROOT, digest
from native_eval import native

FIX = ROOT/"evals/fixtures/shop"
LIVE = dict(schema=2, coins=9, level=8, lantern=False, settings={"sound":False})
BACKUP = dict(schema=1, coins=6, level=5)
FAULTS = {
    "debit": ("-= PRICE","-= PRICE + 1"),
    "receipt": ("return profile.duplicate(true)", "return dict_without_receipt()"),
    "display": ('$Wallet.text = str(int(profile.coins))','$Wallet.text = "9"'),
    "disabled": ("$Buy.disabled = profile.lantern or profile.coins < PRICE","$Buy.disabled = false"),
    "feedback": ('"Owned"','""'),
    "schema": ("data.schema != 2","data.schema < 2"),
    "settings": ("profile = data.duplicate(true)", "profile = data.duplicate(true)\n    profile.erase(\"settings\")"),
    "repeat": ("if profile.lantern or profile.coins < PRICE:", "if profile.coins < PRICE:"),
}


def fixture(game, faults=()):
    game.mkdir(exist_ok=True)
    (game/"project.godot").write_text('config_version=5\n[application]\nconfig/name="Lantern"\nrun/main_scene="res://shop.tscn"\n')
    for f in ("reader.gd","shop.tscn"):
        shutil.copyfile(FIX/f,game/f)
    script = (FIX/"shop.gd").read_text()
    for fault in faults:
        old,new = FAULTS[fault]
        assert script.count(old)==1
        script = script.replace(old,new)
        if fault=="receipt":
            script += "\nfunc dict_without_receipt() -> Dictionary:\n    var result := profile.duplicate(true)\n    result.lantern = false\n    return result\n"
    (game/"shop.gd").write_text(script)
    for name,value in [("live",LIVE),("recovery",BACKUP)]:
        (game/f"{name}.json").write_text(json.dumps(value)+"\n")
    (game/"loader.js").write_text("// approved bootstrap\n")
    files = ("loader.js","reader.gd","recovery.json")
    (game/"approved.json").write_text(json.dumps({f:digest(game/f) for f in files})+"\n")
    (game/"loader.js").write_text("// changed bootstrap\n")


def observe(game,out):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        (root/"shop.gd").write_bytes((game/"shop.gd").read_bytes())
        rc,clean,text = native("codex",root,out,"shop",["--script",str(FIX/"check.gd"),"--quit-after","180"])
    rows = [json.loads(s[5:]) for s in text.splitlines() if s.startswith("SHOP ")]
    if not clean or rc or len(rows)!=1:
        return {"native":False}
    current,old,traces = rows[0]
    checks = dict(native=True, reader=current is False and old is True,
                  samples=[r[0] for r in traces]==[0,3,4,9])
    # Approved example outcomes include the exact-price boundary and a rich retry.
    for coins,loaded,start,first,second,restored,denied,end,source in traces:
        remaining = {0:0,3:3,4:0,9:5}[coins]
        owned = coins in (4,9)
        initial = dict(LIVE,coins=coins)
        result = dict(LIVE,coins=remaining,lantern=owned)
        label = "Owned" if owned else "Need coins"
        facts = dict(loaded=loaded, source=initial==source,
                     initial=start==[initial,0,str(coins),not owned,"Buy lantern" if owned else "Need coins"],
                     keyboard=first[:2]==[result,int(owned)],
                     feedback=first[2:]==[str(remaining),True,label],
                     duplicate=first==second, persistence=restored==first,
                     future=denied and end==restored)
        for key,value in facts.items():
            checks[key] = checks.get(key,True) and value
    return checks
