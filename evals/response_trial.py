"""Measure the same motion trace in a disposable demo scene and its Gameplay Gym."""
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, godot_binary
from native_eval import install_demo


def accept(profile, fps, row):
    smooth = profile == "smooth"
    return (row["first"] == row["cue"] == 0 and row["full"] == (3 if smooth else 0)
            and abs(row["coast"] - (2.4 if smooth else 0)) <= 0.01
            and row["camera"] == (2 if smooth else 0)
            and row["reversed"] == (27 if smooth else 24)
            and 0 <= row["rendered"] < 60 // fps)


def run(game, *args):
    binary = godot_binary()
    if not binary:
        raise RuntimeError("Set GODOT_BIN to a Godot editor")
    process = subprocess.run([binary, "--path", game, "--log-file", game.parent / "trial.log", *args], capture_output=True, text=True, timeout=45)
    if process.returncode or "ERROR:" in process.stderr:
        raise RuntimeError(process.stderr + process.stdout)
    return process.stdout


def measure():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "survey"
        install_demo(game)
        run(game, "--headless", "--import")
        cases = [(scene, profile, fps, False) for scene in ("game", "lab")
                 for profile in ("snap", "smooth") for fps in (30, 60)]
        for scene, profile, fps, delayed in cases + [("game", "snap", 60, True)]:
            marker = ["delay"] if delayed else []
            out = run(game, "--fixed-fps", str(fps), "--script", ROOT / "evals/probe_response.gd",
                      "--", scene, profile, *marker)
            rows = [json.loads(line[9:]) for line in out.splitlines() if line.startswith("RESPONSE ")]
            if len(rows) != 1:
                raise RuntimeError("Missing or repeated response trace")
            row = rows[0]
            if accept(profile, fps, row) == delayed or (delayed and row["first"] != 3):
                raise RuntimeError(f"Unexpected motion in {scene} {profile} {fps}: {row}")
            results.append(dict(scene=scene, profile=profile, fps=fps, delayed=delayed, **row))
    return results


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
