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


def prepare(work, layout="classic"):
    shutil.copytree(BASE, work)
    shutil.copyfile(ROOT / "evals/observe_parcel.gd", work / "observe.gd")
    shutil.copyfile(ROOT / "evals/parcel_map.gd", work / "parcel_map.gd")
    project = work / "project.godot"
    project.write_text(project.read_text().replace("[display]\n", "[display]\nwindow/stretch/mode=\"canvas_items\"\n")
                       .replace("viewport_width=760", "viewport_width=900")
                       .replace("viewport_height=420", "viewport_height=640"))
    scene = work / "main.tscn"
    script = "observe.gd"
    if layout != "classic":
        script = "compact_parcel.gd"
        shutil.copyfile(ROOT / "evals" / script, work / script)
    if layout in ("refined", "challenge", "district"):
        shutil.copyfile(ROOT / "evals/fixtures/systems/celebration.gd", work / "celebration.gd")
        script = "refined_parcel.gd"
        shutil.copyfile(ROOT / "evals" / script, work / script)
    if layout in ("challenge", "district"):
        script = "challenge_parcel.gd"
        shutil.copyfile(ROOT / "evals" / script, work / script)
    scene.write_text(scene.read_text().replace("res://room.gd", "res://" + script))


def options(order, layout="classic", seed=0):
    if layout in ("challenge", "district"):
        return options(order, "refined") + [f"--seed={seed}"] + (["--district"] if layout == "district" else [])
    return (["--swap"] if order == "B" else []) + (["--" + layout] if layout in ("planning", "direct", "refined") else [])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", choices=["A", "B"])
    parser.add_argument("--layout", choices=["classic", "compact", "planning", "direct", "refined", "challenge", "district"], default="refined")
    parser.add_argument("--seed", type=int, help="challenge starting seed (0 to 2147483647)")
    parser.add_argument("--mute", action="store_true")
    parser.add_argument("--reduce-motion", action="store_true", help="skip record animation")
    args = parser.parse_args()
    if args.seed is not None and (args.layout not in ("challenge", "district") or not 0 <= args.seed <= 2147483647):
        parser.error("--seed requires challenge or district layout and a nonnegative 31-bit integer")
    godot = godot_binary()
    if not godot:
        parser.error("Set GODOT_BIN to a Godot editor.")
    out = ROOT / ".game-dev/reports/parcel" / (datetime.now().strftime("%Y%m%d-%H%M%S-%f-") + args.order)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "room"
        prepare(work, args.layout)
        build = hashlib.sha256()
        for path in sorted(work.iterdir()):
            if path.suffix in {".godot", ".tscn", ".gd"}:
                build.update(path.read_bytes())
        notes = out / "notes.md"
        result_question = ("Meaning of current and best times, record prediction and replay discovery"
                           if args.layout in ("refined", "challenge", "district") else "Which completed attempt was faster and by how much (or tied)")
        notes.write_text(f"# Parcel Room · {args.layout} · order {args.order}\n\nBuild SHA256 `{build.hexdigest()}`\n\n"
            "Prior exposure and device category (no identifiers)\n\n"
            "First attempt, assistance and interruptions\n\n"
            "What changed after the first delivery (spontaneous, then prompted)\n\n"
            "Predicted next options and cost, with reasoning before the second choice\n\n"
            f"{result_question}\n\n"
            "Reason for the first choice and proposed change on retry\n\n"
            "Observer interpretation and uncertainty\n")
        if args.layout in ("challenge", "district"):
            with notes.open("a") as stream:
                stream.write(f"\nStarting seed {args.seed or 0}. What influenced the first route? "
                             "What changed your next choice? Did you want another challenge?\n")
        print(f"Session notes: {notes}", flush=True)
        result = subprocess.run([godot, "--path", work, "--", *options(args.order, args.layout, args.seed or 0),
                                 *(["--mute"] if args.mute else []), *(["--reduce-motion"] if args.reduce_motion else [])])
        actions = work / "actions.jsonl"
        if actions.is_file():
            shutil.copyfile(actions, out / actions.name)
        if result.returncode or not actions.is_file() or len(actions.read_text().splitlines()) < 2:
            parser.error("Incomplete session. Check any partial log before repeating.")


if __name__ == "__main__":
    main()
