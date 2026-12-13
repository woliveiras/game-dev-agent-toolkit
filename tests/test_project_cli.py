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

    def test_help_and_doctor_leave_a_bounded_edit_untouched(self):
        self.command("setup-game", "init", "--path", self.game)
        editor = self.work / "version-only"
        editor.write_text("#!/bin/sh\necho 4.7.test\n")
        editor.chmod(0o755)
        self.env["GODOT_BIN"] = str(editor)
        self.env.pop("PYTHONDONTWRITEBYTECODE", None)

        def snapshot():
            return {p.relative_to(self.game): p.read_bytes() for p in self.game.rglob("*") if p.is_file()}

        before = snapshot()
        for flag in ("--help", "doctor"):
            with self.subTest(flag=flag):
                response = self.command(self.game / "game-dev", flag)
                if flag == "doctor":
                    self.assertIn("4.7.test", response)
                after = snapshot()
                self.assertEqual(set(after) - set(before), set())
                self.assertEqual(after, before)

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
        guide = "game-video-reference/references/video.md"
        self.assertEqual((self.work / "skills" / guide).read_bytes(),
                         (self.game / ".agents/skills" / guide).read_bytes())
        self.assertTrue((self.game / "docs/development/validation.md").is_file())
        self.assertEqual((self.game / "licenses/game-dev-agent-toolkit.txt").read_bytes(),
                         (ROOT / "LICENSE").read_bytes())
        self.assertFalse((self.game / "LICENSE").exists())

    def test_demo_requires_opt_in_and_upgrades_preserve_the_installed_profile(self):
        self.command("setup-game", "init", "--demo", "--dry-run", "--path", self.game)
        self.assertFalse(self.game.exists())
        self.command("setup-game", "init", "--demo", "--path", self.game)
        self.assertTrue((self.game / "entities/courier.tscn").is_file())
        self.assertIn("res://scenes/game.tscn", (self.game / "project.godot").read_text())
        manifest = self.game / ".game-dev/manifest.json"
        state = json.loads(manifest.read_text())
        self.assertTrue(state.pop("demo"))
        manifest.write_text(json.dumps(state))  # Earlier releases always included the example.
        self.command("setup-game", "update", cwd=self.game)
        self.assertTrue(json.loads(manifest.read_text())["demo"])
        self.assertTrue((self.game / "assets/audio/chime.wav").is_file())
        self.assertIn("Already up to date", self.command("setup-game", "init", cwd=self.game))

    def test_empty_game_skips_absent_content_and_detects_first_unregistered_files(self):
        self.command("setup-game", "init", "--path", self.game)
        catalog_path = self.game / "playgrounds/catalog.json"
        catalog = json.loads(catalog_path.read_text())
        self.assertEqual(len(catalog["labs"]), 7)
        self.assertEqual(catalog["assets"], [])
        self.assertEqual(catalog["components"], [])
        self.assertEqual(catalog["reviews"], [])
        self.assertFalse((self.game / "entities/courier.tscn").exists())
        self.assertFalse((self.game / "scenes/game.tscn").exists())
        self.assertFalse((self.game / "ui").exists())
        self.command("setup-game", "init", "--demo", "--path", self.game, code=1)
        self.command(self.game / "game-dev", "validate-assets")
        self.command(self.game / "game-dev", "test-visual")
        report_path = self.game / ".game-dev/reports/latest.json"
        self.assertEqual(json.loads(report_path.read_text())["gates"][4]["status"], "SKIPPED")
        self.command(self.game / "game-dev", "test-visual", "--case", "absent", code=1)
        self.command(self.game / "game-dev", "review")
        self.assertEqual(json.loads(report_path.read_text())["gates"][7]["status"], "SKIPPED")
        assets = self.game / "assets"
        assets.mkdir()
        (assets / "first.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"/>')
        components = self.game / "ui/components"
        components.mkdir(parents=True)
        (components / "meter.tscn").write_text('[gd_scene format=3]\n[node name="Meter" type="ProgressBar"]\n')
        output = self.command(self.game / "game-dev", "validate-assets", code=1)
        self.assertIn("Unregistered asset: res://assets/first.svg", output)
        self.assertIn("Component without stories: res://ui/components/meter.tscn", output)

    def test_first_component_scenario_and_project_tests_run_in_the_starter(self):
        self.command("setup-game", "init", "--path", self.game)
        doctor = subprocess.run(["setup-game", "doctor"], cwd=self.game, env=self.env,
                                capture_output=True, timeout=30)
        if doctor.returncode == 2:
            self.skipTest("Godot editor unavailable for registered fixtures")
        components = self.game / "ui/components"
        components.mkdir(parents=True)
        (components / "meter.tscn").write_text('[gd_scene format=3]\n[node name="Meter" type="ProgressBar"]\n')
        catalog_path = self.game / "playgrounds/catalog.json"
        catalog = json.loads(catalog_path.read_text())
        entry = {"id": "meter", "name": "Meter", "category": "Status",
                 "scene": "res://ui/components/meter.tscn", "stories": []}
        catalog["components"].append(entry)
        catalog_path.write_text(json.dumps(catalog))
        self.assertIn("missing stories", self.command(self.game / "game-dev", "validate-assets", code=1))
        entry["stories"].append({"id": "half", "properties": {"value": 50}})
        gym = next(lab for lab in catalog["labs"] if lab["id"] == "gameplay")
        gym["scenarios"] = [{"id": "initial-room", "scene": "res://scenes/main.tscn"}]
        catalog_path.write_text(json.dumps(catalog))
        suite = self.game / "tests/integration.gd"
        suite.write_text('extends RefCounted\nfunc run(tree, assertion):\n'
                         '    var main = load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()\n'
                         '    tree.root.add_child(main)\n'
                         '    assertion.call(main.is_node_ready(), "Main scene starts")\n    main.free()\n')
        self.command(self.game / "game-dev", "test")
        report_path = self.game / ".game-dev/reports/latest.json"
        self.assertEqual([g["status"] for g in json.loads(report_path.read_text())["gates"][2:4]],
                         ["PASS", "PASS"])
        self.command(self.game / "game-dev", "health")
        suite.write_text("extends RefCounted\nfunc run(_tree, _assertion):\n    pass\n")
        self.command(self.game / "game-dev", "test-integration", code=1)

    def test_existing_game_plays_its_original_scene_and_runs_the_isolated_suite(self):
        self.game.mkdir()
        original = 'config_version=5\n[application]\nconfig/name="Existing"\nrun/main_scene="res://world.tscn"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
        (self.game / "project.godot").write_text(original)
        (self.game / "world.tscn").write_text('[gd_scene format=3]\n[node name="World" type="Node2D"]\n')
        (self.game / "AGENTS.md").write_text("Custom project instructions.\n")
        (self.game / "LICENSE").write_text("Existing game license")
        self.command("setup-game", "init", "--existing", cwd=self.game)
        self.assertEqual((self.game / "LICENSE").read_text(), "Existing game license")
        self.assertEqual((self.game / "licenses/game-dev-agent-toolkit.txt").read_bytes(),
                         (ROOT / "LICENSE").read_bytes())
        self.assertEqual((self.game / "project.godot").read_text(), original)
        self.assertTrue((self.game / "AGENTS.md").read_text().startswith("Custom project instructions.\n"))
        # The gate itself classifies absent editors. Only skip the behavioral portion
        # on machines that have no working editor.
        doctor = subprocess.run(["setup-game", "doctor"], cwd=self.game, env=self.env,
                                capture_output=True, text=True, timeout=30)
        if doctor.returncode == 2:
            self.skipTest("Godot editor unavailable for brownfield integration")
        self.assertEqual(doctor.returncode, 0)
        self.assertFalse((self.game / "playgrounds/demo").exists())
        self.assertFalse((self.game / "scenes/main.tscn").exists())
        self.command(self.game / "game-dev", "test")
        report = json.loads((self.game / ".game-dev/reports/latest.json").read_text())
        self.assertEqual([g["status"] for g in report["gates"] if g["id"] in (3, 4)], ["SKIPPED", "SKIPPED"])
        self.command(self.game / "game-dev", "health")
        self.assertIn("Already up to date", self.command("setup-game", "update", "--dry-run", cwd=self.game))


if __name__ == "__main__":
    unittest.main()
