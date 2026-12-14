"""Launch the three-day spending study on an isolated copy."""
import argparse
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import ROOT, godot_binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--classic", action="store_true", help="use the original fixed package")
    parser.add_argument("--mute", action="store_true")
    parser.add_argument("--reduce-motion", action="store_true", help="skip record animation")
    parser.add_argument("--trial", type=Path, help="isolated persistent variable market with a four-point baseline")
    args = parser.parse_args()
    if args.trial and args.classic:
        parser.error("Use a variable market for this trial.")
    editor = godot_binary()
    if not editor:
        raise SystemExit("Set GODOT_BIN to a Godot editor.")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "market"
        shutil.copytree(ROOT / "evals/fixtures/systems", work)
        folder = ROOT / ".game-dev/reports/market"
        if args.trial:
            folder = args.trial
            if not folder.exists():
                folder.mkdir(parents=True)
                (folder/"variable-4.score").write_text("4")
            if folder.is_symlink() or not (folder/"variable-4.score").is_file():
                parser.error("Choose a new trial directory or reopen a trial.")
            for score in folder.glob("*.score"):
                if score.is_symlink() or score.name not in {f"variable-{n}.score" for n in range(4,16)} or score.read_text() != score.stem.split("-")[1]:
                    parser.error("Invalid trial marker")
                shutil.copyfile(score, work / score.name)
        report = folder / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        report.mkdir(parents=True)
        print(f"Local action log: {report / 'actions.jsonl'}", flush=True)
        flags = ["--classic"] if args.classic else []
        if args.mute:
            flags.append("--mute")
        if args.reduce_motion:
            flags.append("--reduce-motion")
        try:
            return subprocess.call([editor, "--path", work, "--resolution", "800x540",
                                    "res://market.tscn", "--", "--record", "--local-best" if args.trial else "--persist-best", *flags])
        finally:
            if args.trial:
                for n in range(5,16):
                    marker = work / f"variable-{n}.score"
                    if marker.is_file() and marker.read_text() == str(n) and not (folder/marker.name).exists():
                        with (folder/marker.name).open("x") as target:
                            target.write(str(n))
            if (work / "actions.jsonl").is_file():
                shutil.copyfile(work / "actions.jsonl", report / "actions.jsonl")


if __name__ == "__main__":
    raise SystemExit(main())
