import json
import os
from pathlib import Path
import subprocess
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

    def cli(self, *args, code=0):
        result = subprocess.run([ROOT/"bin/setup-game", *args, "--path", self.game],
                                capture_output=True, env=self.env, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def install(self):
        manifest = self.game/".game-dev/manifest.json"
        before = manifest.read_bytes()
        self.cli("agents", "add", "codex", code=1)
        self.assertEqual(before, manifest.read_bytes())

    def test_profile_add_and_integrity(self):
        self.assertFalse(self.entry.exists())
        self.assertIn("game-dev/SKILL.md", self.cli("agents", "add", "codex", "--dry-run"))
        self.assertFalse(self.entry.exists())
        self.cli("agents", "add", "codex")
        self.assertEqual(self.entry.read_bytes(), (ADAPTER/"game-dev/SKILL.md").read_bytes())
        self.cli("agents", "doctor")
        self.entry.write_text("custom")
        self.cli("update")
        self.assertEqual(self.entry.read_text(), "custom")
        self.assertIn("game-dev/SKILL.md", self.cli("agents", "doctor", code=1))

    def test_old_profile_gets_managed_shortcut(self):
        manifest = self.game/".game-dev/manifest.json"
        state = json.loads(manifest.read_text())
        state["agents"] = ["codex"]
        manifest.write_text(json.dumps(state))
        self.cli("agents", "doctor", code=1)
        self.cli("update", "--dry-run")
        self.assertFalse(self.entry.exists())
        self.cli("update")
        self.assertIn(".agents/skills/game-dev/SKILL.md", json.loads(manifest.read_text())["files"])
        self.cli("agents", "doctor")
        self.entry.unlink()
        self.cli("agents", "doctor", code=1)

    def test_matching_standalone_copy_joins_profile_without_rewriting(self):
        self.entry.parent.mkdir()
        self.entry.write_bytes((ADAPTER/"game-dev/SKILL.md").read_bytes())
        inode = self.entry.stat().st_ino
        self.cli("agents", "add", "codex")
        self.assertEqual(inode, self.entry.stat().st_ino)
        self.cli("agents", "doctor")
        alias = self.home/"personal/skills/game-dev"
        alias.mkdir(parents=True)
        self.assertIn("already exists", self.cli("agents", "doctor", code=1))

    def test_existing_shortcut_blocks_whole_operation(self):
        self.entry.parent.mkdir()
        self.entry.write_text("custom")
        self.cli("agents", "add", "codex", "claude", code=1)
        self.assertFalse((self.game/"CLAUDE.md").exists())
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

    def test_prototype_available_after_profile_add(self):
        self.cli("agents", "add", "codex")
        self.assertIn("$game-dev prototype", self.cli("agents", "doctor"))
        (self.skills/"game-planner/SKILL.md").unlink()
        self.cli("agents", "doctor", code=1)

    def test_prototype_dependencies_checked_before_writes(self):
        for name in ("SKILL.md", "references/slice.md"):
            path = self.skills/"game-planner"/name
            original = path.read_bytes()
            path.unlink()
            self.install()
            self.assertFalse(self.entry.exists())
            path.write_bytes(original)

    def test_playtest_requires_local_interview_guide(self):
        guide = self.skills/"game-planner/references/playtest.md"
        data = guide.read_bytes()
        guide.unlink()
        self.install()
        self.assertFalse(self.entry.exists())
        guide.write_bytes(data)
        self.cli("agents", "add", "codex")
        self.assertIn("$game-dev playtest", self.cli("agents", "doctor"))
        guide.write_text("   ")
        self.assertIn("playtest.md", self.cli("agents", "doctor", code=1))

    def test_handoff_requires_record_guide(self):
        guide = self.skills/"game-docs/references/record.md"
        data = guide.read_bytes()
        guide.unlink()
        self.install()
        self.assertFalse(self.entry.exists())
        guide.write_bytes(data)
        self.cli("agents", "add", "codex")
        self.assertIn("$game-dev handoff", self.cli("agents", "doctor"))
        guide.write_text("   ")
        self.assertIn("record.md", self.cli("agents", "doctor", code=1))

    def test_redirected_skills(self):
        other = self.home/"elsewhere"
        self.skills.rename(other)
        self.skills.symlink_to(other, target_is_directory=True)
        self.install()
        self.assertFalse(self.entry.exists())
