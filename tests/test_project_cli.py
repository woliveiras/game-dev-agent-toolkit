"""Exercise the installed commands against generated games, outside this checkout."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProjectCommandsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="toolkit adoption ")
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.game = self.work / "field survey"
        self.env = dict(os.environ, PATH=str(self.work / "bin") + os.pathsep + os.environ["PATH"])
        self.command(str(ROOT / "bin/setup-game"), "install", "--bin-dir", self.work / "bin",
                     "--skills-dir", self.work / "skills")

    def command(self, *args, cwd=None, code=0):
        result = subprocess.run([str(x) for x in args], cwd=cwd or self.work, env=self.env,
                                text=True, capture_output=True, timeout=180)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_from_empty_directory_to_installed_game(self):
        self.command("setup-game", "init", "--dry-run", "--path", self.game)
        self.assertFalse(self.game.exists())
        self.game.mkdir()
        self.command("setup-game", "init", cwd=self.game)
        self.assertIn("Already up to date", self.command("setup-game", "init", cwd=self.game))
        self.assertIn("Already up to date", self.command("setup-game", "update", cwd=self.game))
        self.assertIn("config/name=\"field survey\"", (self.game / "project.godot").read_text())
        self.command(self.game / "game-dev", "--help")
        self.assertTrue((self.game / ".agents/skills/setup-game/SKILL.md").is_file())
        self.assertTrue((self.game / "docs/development/validation.md").is_file())

    def test_existing_game_plays_its_original_scene_and_runs_the_isolated_suite(self):
        self.game.mkdir()
        original = 'config_version=5\n[application]\nconfig/name="Existing"\nrun/main_scene="res://world.tscn"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
        (self.game / "project.godot").write_text(original)
        (self.game / "world.tscn").write_text('[gd_scene format=3]\n[node name="World" type="Node2D"]\n')
        (self.game / "AGENTS.md").write_text("Custom project instructions.\n")
        self.command("setup-game", "init", "--existing", cwd=self.game)
        self.assertEqual((self.game / "project.godot").read_text(), original)
        self.assertTrue((self.game / "AGENTS.md").read_text().startswith("Custom project instructions.\n"))
        # The gate itself classifies absent editors. Only skip the behavioral portion
        # on machines that have no working editor.
        doctor = subprocess.run(["setup-game", "doctor"], cwd=self.game, env=self.env,
                                capture_output=True, text=True, timeout=30)
        if doctor.returncode == 2:
            self.skipTest("Godot editor unavailable for brownfield integration")
        self.assertEqual(doctor.returncode, 0)
        self.command(self.game / "game-dev", "test")
        report = json.loads((self.game / ".game-dev/reports/latest.json").read_text())
        self.assertEqual([g["status"] for g in report["gates"] if g["id"] in (3, 4)], ["PASS", "PASS"])
        self.command(self.game / "game-dev", "health")
        self.assertIn("Already up to date", self.command("setup-game", "update", "--dry-run", cwd=self.game))


if __name__ == "__main__":
    unittest.main()
