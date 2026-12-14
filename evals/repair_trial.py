"""Reproduce the 0.8.0 study defect, patch and restore on disposable profiles."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import ROOT, godot_binary

BASE = "521fd27"
FIXTURE = Path("evals/fixtures/systems")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def snapshot(root):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in root.glob("slot.*")}


def step(root, *args):
    p = subprocess.run([godot_binary(), "--headless", "--path", root, "-s", "study.gd", "--", *map(str,args)],
                       text=True,capture_output=True,timeout=15,check=True)
    require("ERROR" not in p.stderr, p.stderr)
    return json.loads(p.stdout.splitlines()[-1])


def exercise():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        old = base/"old"
        old.mkdir()
        for name in (ROOT/FIXTURE).iterdir():
            if name.suffix in (".gd",".godot"):
                (old/name.name).write_bytes(subprocess.check_output(
                    ["git","show",f"{BASE}:{FIXTURE/name.name}"],cwd=ROOT))
        patch = base/"patch"
        shutil.copytree(ROOT/FIXTURE,patch)
        original = dict(version=1,coins=7,victories=3)
        (old/"slot.0").write_text(json.dumps(original))
        (old/"slot.2147483646").write_text("{")
        backup = base/"backup"
        shutil.copytree(old,backup)
        hashes = snapshot(backup)
        for name in hashes:
            shutil.copyfile(backup/name, patch/name)
        require(step(old,"claim",0).get("coins")==10, "Old claim did not report success")
        failure = step(old,"load")
        require(failure.get("error")=="invalid generation",f"Unexpected old failure {failure}")
        require(step(patch,"claim",0).get("error")=="exhausted", "Patch accepted unreadable generation")
        require(snapshot(patch)==hashes and step(patch,"load")["coins"]==7, "Patch altered damaged profile")
        # Use a separate healthy copy for the ordinary upgrade.
        healthy = base/"healthy"
        shutil.copytree(ROOT/FIXTURE,healthy)
        shutil.copyfile(backup/"slot.0",healthy/"slot.0")
        require(step(healthy,"publish",0)["version"]==2,"Migration failed")
        require(step(healthy,"claim",1,"after").get("error")=="after","Fault missing")
        for _ in range(2):
            loaded = step(healthy,"load")
            require((loaded["coins"],loaded["victories"],loaded["claimed"])==(10,3,True),"Wrong state")
        require(step(healthy,"claim",2)==loaded,"Reward duplicated")
        restore = base/"restore"
        shutil.copytree(backup,restore)
        require(snapshot(restore)==hashes==snapshot(backup),"Backup mismatch")
        restored = step(restore,"load")
        require(restored["coins"]==7 and restored["victories"]==3,"Restore failed")
        return {"source":BASE,"failure":failure,"backup":hashes,"restored":restored,"upgraded":loaded}


if __name__ == "__main__":
    print(json.dumps(exercise(),indent=2))
