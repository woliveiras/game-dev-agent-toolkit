import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT/"adapters/codex"


class ResumeInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.game = self.home/"studio/game"
        self.skills = self.game/".agents/skills"
        self.entry = self.skills/"game-dev/SKILL.md"
        self.env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.home/"personal"))
        subprocess.run([ROOT/"bin/setup-game","init","--path",self.game],
                       check=True, capture_output=True, env=self.env)

    def install(self, success=False):
        result = subprocess.run([sys.executable, ADAPTER/"install.py", self.game],
                                capture_output=True, env=self.env, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        if not success:
            self.assertIn("Cannot install", result.stderr)

    def test_optional_and_never_replaces(self):
        self.assertFalse(self.entry.exists())
        self.install(True)
        self.assertEqual(self.entry.read_bytes(), (ADAPTER/"game-dev/SKILL.md").read_bytes())
        self.entry.write_text("custom")
        self.install()
        self.assertEqual(self.entry.read_text(), "custom")

    def test_conflicting_names(self):
        for base in (self.home/".agents", self.home/"personal", self.game.parent/".agents",
                     self.game/".agents"):
            other = base/"skills/alias/SKILL.md"
            other.parent.mkdir(parents=True)
            other.write_text('---\nname: "game-dev"\ndescription: Existing\n---\n')
            self.install()
            self.assertFalse(self.entry.exists())
            other.unlink()

    def test_missing_dependency(self):
        (self.skills/"game-docs/SKILL.md").unlink()
        self.install()
        self.assertFalse(self.entry.exists())

    def test_redirected_skills(self):
        other = self.home/"elsewhere"
        self.skills.rename(other)
        self.skills.symlink_to(other, target_is_directory=True)
        self.install()
        self.assertFalse(self.entry.exists())
