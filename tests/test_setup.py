import json
from pathlib import Path
import tempfile
import unittest

from toolkit.setup import Conflict, configure, install_links


class ProjectSetupTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "kit"
        self.project = self.root / "a game with spaces"
        (self.source / "starter").mkdir(parents=True)
        self.write("VERSION", "1.0\n")
        self.write("template/project.godot", 'config_version=5\n[application]\nconfig/name="Toolkit Demo"\n')
        self.write("template/AGENTS.md", "Project rules.\n")
        self.write("template/.gitignore", ".godot/\n")
        self.write("template/README.md", "Game guide\n")
        self.write("template/playgrounds/hub.tscn", "sample")
        self.write("template/tools/gates.py", "print('gates')\n")
        for skill in ("setup-game", "game-asset-development", "game-video-reference", "game-docs", "game-planner"):
            self.write(f"skills/{skill}/SKILL.md", skill)
        self.write("bin/setup-game", "#!/bin/sh\n")

    def write(self, name, data):
        file = self.source / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(data)

    def setup(self, **kw):
        return configure(self.source, self.project, **kw)

    def test_preview_then_install_and_repeat(self):
        self.setup(dry_run=True)
        self.assertFalse(self.project.exists())
        self.setup(name='An "Example"')
        self.assertIn(r'An \"Example\"', (self.project / "project.godot").read_text())
        for name in ("setup-game", "game-asset-development", "game-video-reference", "game-docs", "game-planner"):
            self.assertTrue((self.project / ".agents/skills" / name / "SKILL.md").is_file())
        before = {p: p.stat().st_mtime_ns for p in self.project.rglob("*") if p.is_file()}
        self.setup()
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
        manifest = json.loads((self.project / ".game-dev/manifest.json").read_text())
        self.assertEqual(manifest["engine"], "godot")
        self.assertEqual(manifest["toolkit_version"], "1.0")
        self.assertIn("playgrounds/hub.tscn", manifest["files"])

    def test_existing_project_preserves_user_files_and_updates_rules_in_place(self):
        self.project.mkdir()
        original = b'config_version=5\n[application]\nconfig/name="My Game"\n'
        (self.project / "project.godot").write_bytes(original)
        (self.project / "README.md").write_text("Own readme")
        (self.project / "AGENTS.md").write_bytes(b"Keep custom rules.\r\n")
        self.setup(existing=True)
        instructions = self.project / "AGENTS.md"
        with instructions.open("ab") as file:
            file.write(b"Keep later rules.\n")
        self.write("template/AGENTS.md", "Updated toolkit rules.\n")
        self.setup(update=True)
        self.assertEqual((self.project / "project.godot").read_bytes(), original)
        self.assertEqual((self.project / "README.md").read_text(), "Own readme")
        self.assertIn(b"Keep custom rules.\r\n", instructions.read_bytes())
        self.assertTrue(instructions.read_text().endswith("Keep later rules.\n"))
        self.assertIn("Updated toolkit rules.", instructions.read_text())
        self.assertNotIn("Project rules.", instructions.read_text())

    def test_existing_game_keeps_examples_and_their_dependencies_inside_playgrounds(self):
        self.project.mkdir()
        (self.project / "project.godot").write_text("config_version=5")
        (self.project / "scenes").mkdir()
        (self.project / "scenes/game.tscn").write_text("Existing player scene")
        self.write("template/scenes/game.tscn", 'path="res://entities/actor.tscn"')
        self.write("template/entities/actor.tscn", "Actor")
        self.write("template/playgrounds/catalog.json", '{"scene":"res://scenes/game.tscn"}')
        self.setup(demo=True)
        self.assertEqual((self.project / "scenes/game.tscn").read_text(), "Existing player scene")
        example = self.project / "playgrounds/demo/scenes/game.tscn"
        self.assertIn("res://playgrounds/demo/entities/actor.tscn", example.read_text())
        self.assertTrue((self.project / "playgrounds/demo/entities/actor.tscn").is_file())
        self.assertIn("res://playgrounds/demo/scenes/game.tscn",
                      (self.project / "playgrounds/catalog.json").read_text())
        self.assertFalse((self.project / "entities").exists())
        self.setup(update=True)
        self.assertTrue(example.is_file())

    def test_update_preserves_edit_and_is_retryable(self):
        self.setup()
        hub = self.project / "playgrounds/hub.tscn"
        hub.write_text("custom hub")
        self.write("template/playgrounds/hub.tscn", "upstream")
        self.write("template/tools/gates.py", "new checks")
        with self.assertRaisesRegex(Conflict, "playgrounds/hub.tscn"):
            self.setup(update=True)
        self.assertEqual(hub.read_text(), "custom hub")
        self.assertNotEqual((self.project / "tools/gates.py").read_text(), "new checks")
        hub.write_text("sample")
        self.setup(update=True)
        self.assertEqual(hub.read_text(), "upstream")

    def test_explicitly_accept_a_merged_upgrade_without_losing_the_local_result(self):
        self.setup()
        hub = self.project / "playgrounds/hub.tscn"
        hub.write_text("locally merged new hub")
        self.write("template/playgrounds/hub.tscn", "new hub")
        with self.assertRaises(Conflict):
            self.setup(update=True)
        self.setup(update=True, accept_merged=["playgrounds/hub.tscn"])
        self.assertEqual(hub.read_text(), "locally merged new hub")
        self.assertIn("Keep local change playgrounds/hub.tscn", self.setup(update=True))
        with self.assertRaises(Conflict):
            self.setup(update=True, accept_merged=["absent"])

    def test_inside_managed_block_local_edits_do_not_prevent_unrelated_updates(self):
        self.setup()
        instructions = self.project / "AGENTS.md"
        instructions.write_text(instructions.read_text().replace("Project rules.", "Combined rules."))
        self.write("template/tools/gates.py", "next version")
        self.setup(update=True)
        self.assertIn("Combined rules.", instructions.read_text())
        self.write("template/AGENTS.md", "New project rules.")
        with self.assertRaisesRegex(Conflict, "AGENTS.md"):
            self.setup(update=True)
        self.setup(update=True, accept_merged=["AGENTS.md"])
        self.assertIn("Combined rules.", instructions.read_text())

    def test_existing_and_conflicting_paths(self):
        with self.assertRaises(Conflict):
            self.setup(existing=True)
        self.assertFalse(self.project.exists())
        self.project.mkdir()
        (self.project / "tools").mkdir()
        (self.project / "tools/gates.py").write_text("mine")
        with self.assertRaisesRegex(Conflict, "tools/gates.py"):
            self.setup()
        self.assertFalse((self.project / "project.godot").exists())

    def test_symlink_parent_cannot_redirect_installation(self):
        self.project.mkdir()
        outside = self.root / "outside"
        outside.mkdir()
        (self.project / ".agents").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(Conflict):
            self.setup()
        self.assertFalse(list(outside.iterdir()))

    def test_target_inside_a_distributed_skill_cannot_recursively_copy_itself(self):
        target = self.source / "skills/setup-game/generated"
        with self.assertRaises(Conflict):
            configure(self.source, target)
        self.assertFalse(target.exists())

    def test_installer_is_repeatable_and_refuses_unrelated_links(self):
        bindir, skillsdir = self.root / "bin", self.root / "user skills"
        install_links(self.source, bindir, skillsdir, dry_run=True)
        self.assertFalse(bindir.exists())
        install_links(self.source, bindir, skillsdir)
        install_links(self.source, bindir, skillsdir)
        self.assertEqual((bindir / "setup-game").resolve(), (self.source / "bin/setup-game").resolve())
        (bindir / "setup-game").unlink()
        (bindir / "setup-game").write_text("owned by user")
        with self.assertRaises(Conflict):
            install_links(self.source, bindir, skillsdir)
        self.assertEqual((bindir / "setup-game").read_text(), "owned by user")


if __name__ == "__main__":
    unittest.main()
