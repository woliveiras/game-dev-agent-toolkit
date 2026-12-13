"""Run a disposable, interactive movement and feedback comparison."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from cases import godot_binary
from native_eval import install_demo
from response_trial import run


def prepare(game):
    install_demo(game)
    shutil.copyfile(Path(__file__).with_suffix(".gd"), game / "field_session.gd")
    run(game, "--headless", "--import")


def main():
    binary = godot_binary()
    if not binary:
        raise SystemExit("Set GODOT_BIN to a Godot editor.")
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "survey"
        prepare(game)
        return subprocess.call([binary, "--path", game, "--log-file", game.parent / "session.log",
                                "--script", "res://field_session.gd"])


if __name__ == "__main__":
    raise SystemExit(main())
