"""Install the optional project shortcut once, outside the managed toolkit profile."""
import argparse
import os
from pathlib import Path
import re
import sys


def check_directory(directory):
    target = directory/"game-dev"
    if target.exists() or target.is_symlink():
        raise ValueError(f"{target} already exists")
    if not directory.is_dir():
        return
    for root, dirs, files in os.walk(directory, onerror=raise_error):
        if "SKILL.md" in files:
            path = Path(root)/"SKILL.md"
            header = path.read_text(encoding="utf-8").split("\n---", 1)[0]
            if re.search(r"""(?m)^name:\s*['"]?game-dev['"]?\s*(?:#.*)?$""", header):
                raise ValueError(f"{path} already declares game-dev")
            dirs.clear()


def raise_error(error):
    raise error


def install(game):
    game = game.resolve(strict=True)
    skills = game/".agents/skills"
    docs = skills/"game-docs/SKILL.md"
    if not (game/"project.godot").is_file() or not docs.is_file():
        raise ValueError("select the Godot directory with the local game-docs skill")
    if docs.resolve() != docs:
        raise ValueError("the project skill path contains a symbolic link")
    for parent in (game, *game.parents):
        check_directory(parent/".agents/skills")
        if (parent/".git").exists():
            break
    home = Path.home()
    check_directory(home/".agents/skills")
    check_directory(Path(os.environ.get("CODEX_HOME") or home/".codex")/"skills")
    source = (Path(__file__).parent/"game-dev/SKILL.md").read_bytes()
    target = skills/"game-dev"
    target.mkdir()
    with (target/"SKILL.md").open("xb") as file:
        file.write(source)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    try:
        install(parser.parse_args().game)
    except (OSError, ValueError) as error:
        sys.exit(f"Cannot install game-dev. {error}. Use a plain-language request instead.")
    print("Open Codex in the game and select $game-dev, then type resume.")
