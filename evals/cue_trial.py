"""Verify approved parents and an observable silent alternative in the demo."""
from pathlib import Path
import tempfile
import json

from cases import ROOT, digest
from native_eval import install_demo
from response_trial import run


def parents(game):
    catalog = json.loads((game / "playgrounds/catalog.json").read_text())
    family = {}
    for asset in catalog["assets"]:
        name = asset["id"]
        if name not in ("courier", "beacon", "chime"):
            continue
        approval = asset["human_review"]
        if (approval["status"] != "approved" or not approval["reviewer"].strip()
                or digest(game / asset["path"].removeprefix("res://")) != approval["sha256"]):
            raise ValueError(f"Unverified parent: {name}")
        family[name] = approval["sha256"]
    if len(family) != 3:
        raise ValueError("Incomplete survey family")
    return family


def measure():
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "survey"
        install_demo(game)
        results = {"parents": parents(game)}
        run(game, "--headless", "--import")
        for mode in ("keyboard", "touch", "removed"):
            if mode == "removed":
                hud = game / "ui/screens/hud.gd"
                hud.write_text(hud.read_text().replace("$Message.text = message", "$Message.hide()"))
            out = run(game, "--script", ROOT / "evals/probe_cue.gd", "--", mode)
            rows = [json.loads(line[4:]) for line in out.splitlines() if line.startswith("CUE ")]
            expected = dict(identity=True, move=True, idle=True, once=True, scheduled=True,
                            muted=True, equivalent=mode != "removed")
            if rows != [expected]:
                raise RuntimeError(f"Unexpected {mode} observation: {rows}")
            results[mode] = rows[0]
        return results


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
