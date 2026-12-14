"""Create three disposable Field Survey exports with a controlled regression."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT

STALL = """
func _process(_delta: float) -> void:
	var start := Time.get_ticks_usec()
	while Time.get_ticks_usec() - start < 42000:
		pass
"""


def build(out):
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        demo = Path(tmp)/"demo"
        subprocess.run([ROOT/"bin/setup-game","init","--demo","--path",demo],check=True)
        scene = demo/"scenes/game.gd"
        original = scene.read_text()
        for name, revision in (("good","clean"),("slow","injected"),("repaired","repaired")):
            scene.write_text(original + (STALL if name=="slow" else ""))
            subprocess.run([demo/"game-dev","candidate","--output",out.resolve()/name,
                            "--revision","field-"+revision,"--game-version","0.1.0"],check=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
