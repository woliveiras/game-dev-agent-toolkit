"""Exercise the generated project's public commands against disposable games."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "template/tools"
sys.path.insert(0, str(TOOLS))
from engine import Blocked, EngineError, call, executable


class QualityGatesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="gate tests ")
        self.addCleanup(self.temp.cleanup)
        self.game = Path(self.temp.name) / "game project"
        shutil.copytree(ROOT / "template", self.game,
                        ignore=shutil.ignore_patterns(".godot", "__pycache__", ".game-dev"))
        self.catalog_file = self.game / "playgrounds/catalog.json"
        self.catalog = json.loads(self.catalog_file.read_text())

    def gate(self, *args, expected=0, env=None):
        completed = subprocess.run([sys.executable, "tools/gates.py", *args], cwd=self.game,
                                   capture_output=True, text=True, timeout=180, env=env)
        self.assertEqual(completed.returncode, expected, completed.stdout + completed.stderr)
        path = self.game / ".game-dev/reports/latest.json"
        return json.loads(path.read_text()) if path.exists() else None

    def save_catalog(self):
        self.catalog_file.write_text(json.dumps(self.catalog))

    def test_asset_reference_and_metadata_diagnostics(self):
        self.catalog["assets"][0].update(path="res://assets/missing.png", author="")
        self.save_catalog()
        report = self.gate("validate-assets", expected=1)
        self.assertEqual(["FAIL", "FAIL"], [gate["status"] for gate in report["gates"][:2]])
        self.assertIn("missing author", " ".join(report["gates"][0]["items"]))
        self.assertIn("assets/missing.png", " ".join(report["gates"][0]["items"]))
        self.assertEqual("SKIPPED", report["gates"][4]["status"])

    def test_null_license_requires_explicit_metadata(self):
        self.catalog["assets"][0]["license"] = None
        self.save_catalog()
        report = self.gate("validate-assets", expected=1)
        self.assertIn("missing license", " ".join(report["gates"][0]["items"]))
        review = self.gate("review", expected=3)
        self.assertIn("unknown license", " ".join(review["gates"][7]["items"]))

    def test_missing_stories_and_unregistered_asset(self):
        hero = self.game / self.catalog["assets"][0]["path"][6:]
        shutil.copy(hero, hero.with_name("unregistered.png"))
        self.catalog["components"][0]["stories"] = []
        self.save_catalog()
        env = dict(os.environ, GODOT_BIN=str(self.game / "unavailable"))
        report = self.gate("validate-ui", expected=1, env=env)
        failures = " ".join(report["gates"][1]["items"])
        self.assertIn("Unregistered asset", failures)
        self.assertIn("missing stories", failures)
        self.assertEqual(report["gates"][2]["status"], "BLOCKED")

    def test_art_family_tracks_manual_and_generated_sources(self):
        asset = self.catalog["assets"][0]
        folder = self.game / "docs/art"
        folder.mkdir(parents=True)
        reference = folder / "master.png"
        reference.write_bytes((self.game / asset["path"][6:]).read_bytes())
        sha = hashlib.sha256(reference.read_bytes()).hexdigest()
        asset["art_record"] = {"path": "res://docs/art/courier.json", "version": "walk"}
        self.save_catalog()
        master = {"method": "manual", "brief": "Draw the courier at rest.", "status": "approved",
                  "source": "res://docs/art/master.png", "sha256": sha}
        walk = {"method": "generated", "prompt": "Make the courier walk.", "status": "approved",
                "source": asset["path"], "sha256": sha, "parent": "idle", "parent_sha256": sha}
        family = {"direction": "v1", "invariants": ["same pivot"], "compare": ["check foot contact"],
                  "versions": {"idle": master, "walk": walk, "old": {"status": "rejected"}}}

        def review(code):
            (folder / "courier.json").write_text(json.dumps(family))
            return " ".join(self.gate("review", expected=code)["gates"][7]["items"])

        review(0)
        master["status"] = "rejected"
        self.assertIn("idle", review(3))
        master["status"] = "approved"
        walk["parent_sha256"] = "0" * 64
        self.assertIn("parent", review(3))
        walk["parent_sha256"] = sha
        walk["prompt"] = ""
        self.assertIn("prompt", review(3))
        walk["prompt"] = "Make the courier walk."
        reference.write_bytes(b"changed")
        self.assertIn("idle", review(3))
        reference.unlink()
        self.assertIn("idle", review(3))
        walk["parent"] = "walk"
        self.assertIn("cycle", review(3))
        asset["art_record"]["path"] = None
        self.save_catalog()
        review(1)
        asset["art_record"]["path"] = "res://../outside.json"
        self.save_catalog()
        review(1)

    def test_review_bound_to_reviewed_bytes(self):
        for row in self.catalog["assets"]:
            data = (self.game / row["path"][6:]).read_bytes()
            row.update(license="test-only", human_review={"status":"approved", "reviewer":"Fixture",
                       "sha256":hashlib.sha256(data).hexdigest()})
        for entry in self.catalog.get("reviews", []):
            data = (self.game / entry["path"][6:]).read_bytes()
            entry.update(reviewer="Fixture", sha256=hashlib.sha256(data).hexdigest())
        self.save_catalog()
        self.assertEqual(self.gate("review")["gates"][7]["status"], "PASS")
        path = self.game / self.catalog["assets"][0]["path"][6:]
        path.write_bytes(path.read_bytes() + b"changed")
        self.assertEqual(self.gate("review", expected=3)["gates"][7]["status"], "PENDING_REVIEW")

    def test_no_engine_is_blocked(self):
        env = dict(os.environ, GODOT_BIN=str(self.game / "unavailable"))
        report = self.gate("test", expected=2, env=env)
        self.assertEqual(["BLOCKED", "BLOCKED"], [gate["status"] for gate in report["gates"][2:4]])

    def require_engine(self):
        try:
            executable()
        except Blocked as exc:
            self.skipTest(str(exc))

    def test_walk_cycle_checks_all_poses_and_allows_held_frames(self):
        self.require_engine()
        scene = self.game / "entities/courier.tscn"
        original = scene.read_text()
        # Two separate AtlasTexture resources point to the last pose.
        same_pose = original.replace("Rect2(32, 0, 16, 16)", "Rect2(48, 0, 16, 16)")
        scene.write_text(same_pose)
        report = self.gate("validate-assets", expected=1)
        log = next(path for path in report["gates"][0]["evidence"] if path.endswith("test-assets.log"))
        self.assertIn("courier/move distinct visible poses: 1 (minimum 2)", (self.game / log).read_text())

        move = self.catalog["assets"][0]["contract"]["animations"]["move"]
        first = '{"duration": 1.0, "texture": SubResource("Frame2")}'
        scene.write_text(original.replace(first, first + ", " + first))
        move["frames"] = 3
        self.save_catalog()
        self.gate("validate-assets")  # The first two frames hold, then the third changes.

        scene.write_text(same_pose)
        del move["min_distinct_poses"]
        move["frames"] = 2
        self.save_catalog()
        self.gate("validate-assets")  # A fully static clip can omit the pose contract.

    def test_macos_without_active_display_blocks_before_import(self):
        import visual
        from types import SimpleNamespace
        run = SimpleNamespace(policy=json.loads((self.game / "tools/validation.json").read_text()),
                              catalog=self.catalog, args=SimpleNamespace(case="courier-move", duration=1, fps=2),
                              do_import=lambda: self.fail("Started Godot without a display"))
        with patch.dict(os.environ, GAME_DEV_NO_DISPLAY="0"), patch("platform.system", return_value="Darwin"), \
                patch("ctypes.CDLL") as library:
            library.return_value.CGGetActiveDisplayList.return_value = 0
            for operation in (lambda: visual.visual_gate(run, None, True),
                              lambda: visual.visual_gate(run, None),
                              lambda: visual.capture_sequence(run)):
                with self.assertRaisesRegex(Blocked, "graphical display"):
                    operation()

    def test_macos_display_access_depends_on_actual_probe(self):
        import visual

        def active(limit, displays, count):
            count._obj.value = 1
            return 0

        with patch.dict(os.environ, GAME_DEV_NO_DISPLAY="0", CODEX_SANDBOX="seatbelt"), \
                patch("platform.system", return_value="Darwin"), patch("ctypes.CDLL") as library:
            probe = library.return_value.CGGetActiveDisplayList
            probe.side_effect = active
            visual.require_display()
            probe.side_effect = None
            probe.return_value = 1001
            with self.assertRaisesRegex(Blocked, "1001"):
                visual.require_display()
            library.side_effect = OSError("unavailable")
            with self.assertRaisesRegex(Blocked, "CoreGraphics"):
                visual.require_display()

    def test_display_preflight_precedes_editor_import(self):
        env = dict(os.environ, GAME_DEV_NO_DISPLAY="1", GODOT_BIN=str(self.game / "absent-editor"))
        for command in ("test-visual", "screenshots"):
            with self.subTest(command=command):
                report = self.gate(command, expected=2, env=env)
                self.assertIn("graphical display", " ".join(report["gates"][4]["items"]))
                self.assertFalse((self.game / ".game-dev/visual").exists())

    def test_missing_graphical_display_is_blocked(self):
        self.require_engine()
        report = self.gate("test-visual", expected=2, env=dict(os.environ, GAME_DEV_NO_DISPLAY="1"))
        self.assertEqual(report["gates"][4]["status"], "BLOCKED")

    def test_production_cannot_reference_development_scripts(self):
        self.require_engine()
        production = self.game / "scenes/test_dependency.gd"
        production.write_text('extends Node\nconst LAB := "res://playgrounds/hub.tscn"\n')
        report = self.gate("production", expected=1)
        self.assertIn("test_dependency.gd references development", " ".join(report["gates"][6]["items"]))

    def test_out_of_tree_main_script_cannot_refer_to_hub(self):
        self.require_engine()
        world = self.game / "world"
        world.mkdir()
        (world / "live.tscn").write_text('[gd_scene load_steps=2 format=3]\n'
            '[ext_resource type="Script" path="res://world/boot.gd" id="1"]\n'
            '[node name="Live" type="Node2D"]\nscript = ExtResource("1")\n')
        (world / "boot.gd").write_text('extends Node2D\nfunc debug_mode():\n'
                                      '    return load("res://playgrounds/hub.tscn")\n')
        project = self.game / "project.godot"
        project.write_text(project.read_text().replace("res://scenes/game.tscn", "res://world/live.tscn"))
        report = self.gate("production", expected=1)
        self.assertIn("world/boot.gd references development", " ".join(report["gates"][6]["items"]))

    def test_confined_headless_import_keeps_keychain_diagnostic_in_raw_log(self):
        message = ('ERROR: Condition "ret != noErr" is true. Returning: ""\n'
                   '   at: get_system_ca_certificates (platform/macos/os_macos.mm:1035)')
        log = self.game / "import.log"

        def run(output, status=0, headless=True):
            cmd = ["-c", f"print({output!r}); raise SystemExit({status})"]
            if headless:
                cmd.append("--headless")
            return call(sys.executable, cmd, self.game, log, 10)

        with patch.dict(os.environ, CODEX_SANDBOX="seatbelt", CODEX_SANDBOX_NETWORK_DISABLED="1"):
            self.assertNotIn("ERROR:", run(message))
            self.assertIn(message, log.read_text())
            for error in ("SCRIPT ERROR: Parse Error", "ERROR: Missing texture",
                          "ERROR: Failed to load res://scene.tscn"):
                with self.assertRaises(EngineError):
                    run(message + "\n" + error)
            with self.assertRaises(EngineError):
                run(message.replace("get_system_ca_certificates", "another_method"))
            with self.assertRaises(EngineError):
                run(message, status=1)
            with self.assertRaises(EngineError):
                run(message, headless=False)
            os.environ.pop("CODEX_SANDBOX_NETWORK_DISABLED")
            with self.assertRaises(EngineError):
                run(message)

    def test_confined_headless_editor_has_temporary_writable_home(self):
        log = self.game / "import.log"
        with patch.dict(os.environ, CODEX_SANDBOX="seatbelt", CODEX_SANDBOX_NETWORK_DISABLED="1"):
            before = dict(os.environ)
            command = ["-c", "import os; print(os.environ['HOME'], os.getenv('CFFIXED_USER_HOME'), sep='\\n')",
                       "--headless"]
            home, fixed = call(sys.executable, command, self.game, log, 10).splitlines()
            self.assertEqual(os.environ, before)
            self.assertEqual(home, fixed)
            self.assertEqual(Path(home).parent, log.parent)
            self.assertFalse(Path(home).exists())

    def test_confined_export_can_read_installed_templates_without_leaving_editor_state(self):
        log = self.game / "export-release.log"
        home = self.game / "fake home"
        relative = Path("Library/Application Support/Godot/export_templates/version/web.zip")
        template = home / relative
        template.parent.mkdir(parents=True)
        template.write_text("installed")
        script = ("from pathlib import Path; print(Path.home()); "
                  f"print((Path.home() / {relative.as_posix()!r}).read_text())")
        with patch.dict(os.environ, HOME=str(home), CODEX_SANDBOX="seatbelt"):
            output = call(sys.executable, ["-c", script, "--headless", "--export-release"],
                          self.game, log, 10)
        transient, contents = output.splitlines()
        self.assertEqual(contents, "installed")
        self.assertFalse(Path(transient).exists())
        self.assertEqual(template.read_text(), "installed")

    def test_user_data_permissions_block_but_parse_errors_still_fail(self):
        log = self.game / "import.log"
        denied = "ERROR: Could not create directory: '/restricted/Godot/app_userdata/Game'."
        editor = "ERROR: Cannot save file '/restricted/Godot/editor_settings-4.tres'."
        for message in (denied, editor):
            with self.assertRaises(Blocked):
                call(sys.executable, ["-c", f"print({message!r})"], self.game, log, 10)
        combo = denied + "\nSCRIPT ERROR: Parse Error: Unknown constant."
        with self.assertRaises(EngineError):
            call(sys.executable, ["-c", f"print({combo!r})"], self.game, log, 10)

    def test_ui_validation_applies_new_stories_to_the_live_component(self):
        self.require_engine()
        entry = self.catalog["components"][0]
        entry["stories"].append({"id": "quarter", "properties": {"value": 25}})
        self.save_catalog()
        self.gate("validate-ui")
        entry["stories"][-1]["properties"] = {"unrecognized_health_property": 25}
        self.save_catalog()
        report = self.gate("validate-ui", expected=1)
        self.assertIn("FAIL", [gate["status"] for gate in report["gates"]])

    def test_zero_discovered_tests_fail(self):
        self.require_engine()
        (self.game / "tests/run.gd").write_text('extends SceneTree\nfunc _initialize():\n    quit(0)\n')
        report = self.gate("test-unit", expected=1)
        self.assertIn("No completed assertions", " ".join(report["gates"][2]["items"]))

    @unittest.skipUnless(os.environ.get("GAME_DEV_TEST_EXPORT") == "1", "Requires matching Web release templates")
    def test_export_isolation_checks_actual_pack(self):
        self.require_engine()
        for name in ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"):
            path = self.game / name
            path.parent.mkdir(exist_ok=True)
            path.write_text("Development only")
        family = self.game / "docs/art"
        family.mkdir(parents=True)
        (family / "private-prompt.txt").write_text("Private test brief")
        (family / "family.json").write_text("{}")
        shutil.copyfile(self.game / "assets/sprites/courier.png", family / "source.png")
        report = self.gate("production")
        evidence = report["gates"][6]["evidence"]
        pack = json.loads((self.game / next(path for path in evidence if path.endswith("production.json"))).read_text())
        self.assertTrue(pack["main"])
        self.assertIn("index.wasm", pack["release_files"])
        self.assertIn("res://licenses/game-dev-agent-toolkit.txt", pack["files"])
        preset = self.game / "export_presets.cfg"
        preset.write_text("\n".join('exclude_filter=""' if line.startswith("exclude_filter=") else line
                                     for line in preset.read_text().splitlines()) + "\n")
        report = self.gate("production", expected=1)
        self.assertIn("Development content shipped", " ".join(report["gates"][6]["items"]))

    @unittest.skipUnless(os.environ.get("GAME_DEV_TEST_GRAPHICS") == "1", "Requires a graphical display")
    def test_longer_story_does_not_move_existing_gallery_controls(self):
        self.require_engine()
        def render():
            self.gate("screenshots", "--case", "components-health-full")
            return json.loads((self.game / ".game-dev/visual/latest/components-health-full.json").read_text())["sha256"]

        original = render()
        health = next(c for c in self.catalog["components"] if c["id"] == "health")
        health["stories"].append({"id": "quarter-charge", "properties": {"value": 25}})
        self.save_catalog()
        self.assertEqual(render(), original)

    @unittest.skipUnless(os.environ.get("GAME_DEV_TEST_GRAPHICS") == "1", "Requires a graphical display")
    def test_pixels_approval_reproduction_and_deliberate_regression(self):
        self.require_engine()
        key = "regression-test-courier"
        policy_file = self.game / "tools/validation.json"
        policy = json.loads(policy_file.read_text())
        case = next(row for row in policy["visual"]["cases"] if row["id"] == "courier-asset")
        case["id"] = key
        policy_file.write_text(json.dumps(policy))
        report = self.gate("test-visual", "--case", key, expected=3)
        info = json.loads((self.game / ".game-dev/visual/latest" / (key + ".json")).read_text())
        args = ["approve-baseline", "--case", key, "--reviewer", "Synthetic fixture reviewer", "--sha256"]
        self.gate(*args, "0" * 64, expected=1)
        self.gate(*args, info["sha256"])
        self.gate("test-visual", "--case", key)
        # A visible change to the actual fixture, with the approved pixels untouched.
        stage = self.game / "playgrounds/assets.gd"
        stage.write_text(stage.read_text().replace('query = fixture', 'modulate = Color(1, 0.1, 0.1)\n\t\t\tquery = fixture'))
        report = self.gate("test-visual", "--case", key, expected=1)
        diff = next(path for path in report["gates"][4]["evidence"] if "/diff/" in path)
        self.assertTrue((self.game / diff).is_file())
        baseline = self.game / "tests/visual/baseline" / info["profile"] / (key + ".png")
        self.assertEqual(hashlib.sha256(baseline.read_bytes()).hexdigest(), info["sha256"])

    @unittest.skipUnless(os.environ.get("GAME_DEV_TEST_GRAPHICS") == "1", "Requires a graphical display")
    def test_hover_capture_ignores_late_window_motion(self):
        self.require_engine()

        def render():
            self.gate("screenshots", "--case", "components-action-hover")
            path = self.game / ".game-dev/visual/latest/components-action-hover.json"
            return json.loads(path.read_text())["sha256"]

        original = render()
        script = self.game / "playgrounds/stories.gd"
        script.write_text(script.read_text().replace("func apply_capture(fixture: String) -> bool:",
            """func _late_motion() -> void:
\tvar event := InputEventMouseMotion.new()
\tevent.position = Vector2(400, 500)
\tevent.global_position = event.position
\tInput.parse_input_event(event)
\tInput.flush_buffered_events()

func apply_capture(fixture: String) -> bool:
\t_late_motion.call_deferred()"""))
        self.assertEqual(render(), original)
