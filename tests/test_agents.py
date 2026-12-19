"""Public agent profile commands in disposable games."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "bin/setup-game"


class AgentProfilesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name) / "my game"

    def cli(self, *args, code=0):
        result = subprocess.run([CLI, *args, "--path", self.game], capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def snapshot(self):
        return {p.relative_to(self.game): p.read_bytes() for p in self.game.rglob("*") if p.is_file()}

    def test_multiple_profiles_retry_and_upgrade(self):
        args = ("init", "--agent", "claude", "--agent", "codex", "--agent", "claude")
        self.cli(*args, "--dry-run")
        self.assertFalse(self.game.exists())
        self.game.mkdir()
        (self.game / "CLAUDE.md").write_text("Team rules")
        self.cli(*args)
        rules = (self.game / "CLAUDE.md").read_text()
        self.assertTrue(rules.startswith("Team rules"))
        self.assertIn("AGENTS.md", rules)
        before = self.snapshot()
        self.cli("update")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(len(list(self.game.rglob("SKILL.md"))), 6)
        self.assertTrue((self.game/".agents/skills/game-dev/SKILL.md").is_file())
        manifest = json.loads((self.game / ".game-dev/manifest.json").read_text())
        self.assertEqual(manifest["agents"], ["claude", "codex"])

    def test_conflict_prevents_partial_adoption(self):
        self.game.mkdir()
        (self.game / "project.godot").write_text("config_version=5\n")
        (self.game / "GEMINI.md").write_text("<!-- game-dev-toolkit:begin -->")
        before = self.snapshot()
        self.assertIn("GEMINI.md", self.cli("init", "--existing", "--agent", "claude",
                                          "--agent", "gemini", code=1))
        self.assertEqual(before, self.snapshot())

    def test_add_and_inspect_legacy_game_without_upgrading_it(self):
        self.cli("init")
        manifest = self.game / ".game-dev/manifest.json"
        state = json.loads(manifest.read_text())
        state.pop("agents")
        state["toolkit_version"] = "0.3.0"
        manifest.write_text(json.dumps(state))
        self.assertIn("Universal", self.cli("agents", "list"))
        before = self.snapshot()
        args = ("agents", "add", "gemini", "copilot", "opencode", "cursor")
        self.cli(*args, "--dry-run")
        self.assertEqual(self.snapshot(), before)
        self.cli(*args)
        self.assertEqual(json.loads(manifest.read_text())["toolkit_version"], "0.3.0")
        self.assertIn("gemini", self.cli("agents", "list"))
        self.assertIn("AGENTS.md", (self.game / ".github/copilot-instructions.md").read_text())
        self.assertIn("GEMINI.md", self.cli("agents", "doctor"))
        before = self.snapshot()
        self.cli(*args)
        self.assertEqual(self.snapshot(), before)
        self.cli("update")
        (self.game / ".agents/skills/setup-game/SKILL.md").unlink()
        self.assertIn("setup-game/SKILL.md", self.cli("agents", "doctor", code=1))
        (self.game / "GEMINI.md").write_text("Local replacement")
        self.assertIn("GEMINI.md", self.cli("agents", "doctor", code=1))

    def test_reject_invalid_profile_and_missing_game(self):
        self.cli("agents", "add", "unknown", code=2)
        self.cli("agents", "add", "codex", code=1)
        self.assertFalse(self.game.exists())

    def test_creative_memory_survives_adoption_and_update(self):
        self.game.mkdir()
        (self.game / "project.godot").write_text("config_version=5\n")
        notes = self.game / "docs/game-design.md"
        notes.parent.mkdir()
        notes.write_text("Owner: No countdown.\n")
        rules = self.game / "AGENTS.md"
        rules.write_text("Use docs/game-design.md.\n")
        self.cli("init", "--existing")
        self.assertIn(".agents/skills/game-docs/SKILL.md", rules.read_text())
        self.assertTrue(rules.read_text().startswith("Use docs/game-design.md."))
        notes.write_text("Owner: Still untimed.\n")
        self.cli("update")
        self.assertEqual(notes.read_text(), "Owner: Still untimed.\n")
        manifest = json.loads((self.game / ".game-dev/manifest.json").read_text())
        self.assertNotIn("docs/game-design.md", manifest["files"])
        self.assertIn("game-docs", manifest["skill_versions"])
        self.cli("agents", "doctor")

    def test_planner_available_before_and_after_first_game(self):
        personal = self.game.parent / "personal"
        self.cli("init")
        subprocess.run([CLI, "install", "--bin-dir", personal / "bin", "--skills-dir", personal / "skills"],
                       check=True, capture_output=True)
        for directory in [personal / "skills", self.game / ".agents/skills"]:
            self.assertTrue((directory / "game-planner/SKILL.md").is_file())
            self.assertTrue((directory / "game-planner/references/playtest.md").is_file())
            self.assertTrue((directory / "game-planner/references/engineering-plan.md").is_file())
        self.assertFalse((self.game / "docs/game-design.md").exists())
