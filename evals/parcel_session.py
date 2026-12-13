"""Run one anonymous local Parcel Room session. Use a fresh person for each order."""
import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import ROOT, godot_binary
from routes import BASE


def prepare(work):
    shutil.copytree(BASE, work)
    shutil.copyfile(ROOT / "evals/observe_parcel.gd", work / "observe.gd")
    shutil.copyfile(ROOT / "evals/parcel_map.gd", work / "parcel_map.gd")
    project = work / "project.godot"
    project.write_text(project.read_text().replace("[display]\n", "[display]\nwindow/stretch/mode=\"canvas_items\"\n")
                       .replace("viewport_width=760", "viewport_width=900")
                       .replace("viewport_height=420", "viewport_height=640"))
    scene = work / "main.tscn"
    scene.write_text(scene.read_text().replace("res://room.gd", "res://observe.gd"))


def options(order):
    return ["--swap"] if order == "B" else []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", choices=["A", "B"])
    args = parser.parse_args()
    godot = godot_binary()
    if not godot:
        parser.error("Set GODOT_BIN to a Godot editor.")
    out = ROOT / ".game-dev/reports/parcel" / (datetime.now().strftime("%Y%m%d-%H%M%S-%f-") + args.order)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "room"
        prepare(work)
        build = hashlib.sha256()
        for path in sorted(work.iterdir()):
            if path.suffix in {".godot", ".tscn", ".gd"}:
                build.update(path.read_bytes())
        notes = out / "notes.md"
        notes.write_text(f"# Parcel Room · order {args.order}\n\nBuild SHA256 `{build.hexdigest()}`\n\n"
            "Prior exposure and device category (no identifiers)\n\n"
            "First attempt, assistance and interruptions\n\n"
            "What changed after the first delivery (spontaneous, then prompted)\n\n"
            "Predicted next options and cost, with reasoning before the second choice\n\n"
            "Which completed attempt was faster and by how much (or tied)\n\n"
            "Reason for the first choice and proposed change on retry\n\n"
            "Observer interpretation and uncertainty\n")
        print(f"Session notes: {notes}", flush=True)
        result = subprocess.run([godot, "--path", work, "--", *options(args.order)])
        actions = work / "actions.jsonl"
        if actions.is_file():
            shutil.copyfile(actions, out / actions.name)
        if result.returncode or not actions.is_file() or len(actions.read_text().splitlines()) < 2:
            parser.error("Incomplete session. Check any partial log before repeating.")


if __name__ == "__main__":
    main()
