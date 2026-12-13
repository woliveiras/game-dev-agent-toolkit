"""Launch the three-day spending study on an isolated copy."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import ROOT, godot_binary


def main():
    editor = godot_binary()
    if not editor:
        raise SystemExit("Set GODOT_BIN to a Godot editor.")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "market"
        shutil.copytree(ROOT / "evals/fixtures/systems", work)
        return subprocess.call([editor, "--path", work, "--resolution", "800x540", "res://market.tscn"])


if __name__ == "__main__":
    raise SystemExit(main())
