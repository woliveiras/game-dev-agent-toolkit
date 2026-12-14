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
    args = parser.parse_args()
    editor = godot_binary()
    if not editor:
        raise SystemExit("Set GODOT_BIN to a Godot editor.")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "market"
        shutil.copytree(ROOT / "evals/fixtures/systems", work)
        report = ROOT / ".game-dev/reports/market" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        report.mkdir(parents=True)
        print(f"Local action log: {report / 'actions.jsonl'}", flush=True)
        flags = ["--classic"] if args.classic else []
        if args.mute:
            flags.append("--mute")
        if args.reduce_motion:
            flags.append("--reduce-motion")
        try:
            return subprocess.call([editor, "--path", work, "--resolution", "800x540",
                                    "res://market.tscn", "--", "--record", "--persist-best", *flags])
        finally:
            if (work / "actions.jsonl").is_file():
                shutil.copyfile(work / "actions.jsonl", report / "actions.jsonl")


if __name__ == "__main__":
    raise SystemExit(main())
