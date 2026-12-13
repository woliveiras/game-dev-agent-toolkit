"""Build the deadline slice on top of the original Parcel Room without changing the research task."""
import json
from pathlib import Path
import shutil

from cases import ROOT
from native_eval import native
import routes

BASE = ROOT / "evals/fixtures/dispatch"
PROBE = ROOT / "evals/probe_dispatch.gd"


def install(game):
    routes.install(game, "scene")
    for path in BASE.glob("*.gd"):
        shutil.copyfile(path, game / path.name)
    scene = game / "main.tscn"
    scene.write_text(scene.read_text().replace("res://room.gd", "res://dispatch.gd"))


def probe(cli, game, evidence, label, pack=None):
    args = ["--main-pack", str(pack)] if pack else []
    code, clean, out = native(cli, game, evidence, label, args + ["--script", str(PROBE)])
    return code == 0 and clean and out.splitlines().count("DISPATCH pass") == 1


def export(cli, game, evidence):
    path = game / ".eval-state/dispatch.pck"
    path.unlink(missing_ok=True)
    code, clean, _ = native(cli, game, evidence, "export", ["--export-pack", "Toolkit Production", str(path)])
    if code or not clean or not path.is_file():
        return False
    code, clean, out = native(cli, game, evidence, "inspect", [
        "--main-pack", str(path), "--script", str(ROOT / "template/tools/inspect_pack.gd"),
        "--", "res://dispatch.gd", "res://deadline.gd"])
    packs = [json.loads(line[5:]) for line in out.splitlines() if line.startswith("PACK ")]
    return (not code and clean and len(packs) == 1 and not packs[0]["missing"]
            and packs[0]["main"] == "res://main.tscn"
            and not any(p.startswith(("res://playgrounds/", "res://tests/")) for p in packs[0]["files"])
            and probe(cli, game, evidence, "packed", path))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    install(parser.parse_args().destination)
