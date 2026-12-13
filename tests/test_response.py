import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))


class ResponseTests(unittest.TestCase):
    def test_motion_contract(self):
        import response_trial as trial
        # 96 px/s with 60 steps/s, accelerating by 24 per step.
        # Release travels (72 + 48 + 24) / 60 = 2.4 px.
        sample = dict(first=0, full=3, coast=2.4, camera=2, cue=0, reversed=27, rendered=1)
        self.assertTrue(trial.accept("smooth", 30, sample))
        for key, wrong in dict(first=1, full=4, coast=2.5, camera=4, cue=3, reversed=29, rendered=2).items():
            self.assertFalse(trial.accept("smooth", 30, dict(sample, **{key: wrong})))

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS"), "needs graphical Godot")
    def test_rendered_observer(self):
        import response_trial as trial
        self.assertEqual(len(trial.measure()), 9)

    def test_demo_keyboard_movement(self):
        import tempfile
        import response_trial as trial
        if not trial.godot_binary():
            self.skipTest("needs Godot")
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "survey"
            trial.install_demo(game)
            trial.run(game, "--headless", "--import")
            trial.run(game, "--headless", "--script", Path(__file__).with_name("probe_wasd.gd").resolve())

    def test_interactive_field_profiles(self):
        import tempfile
        import shutil
        import response_trial as trial
        import field_session
        if not trial.godot_binary():
            self.skipTest("needs Godot")
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "survey"
            field_session.prepare(game)
            shutil.copyfile(Path(__file__).with_name("probe_field.gd"), game / "probe.gd")
            flags = [] if os.getenv("GAME_DEV_TEST_GRAPHICS") else ["--headless"]
            output = trial.run(game, *flags, "--script", "res://probe.gd")
            self.assertIn("FIELD PASS", output)

    def test_idle_courier_remains_visible_before_and_after_movement(self):
        import tempfile
        import response_trial as trial
        if not trial.godot_binary():
            self.skipTest("needs Godot")
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "survey"
            trial.install_demo(game)
            trial.run(game, "--headless", "--import")
            trial.run(game, "--headless", "--script", Path(__file__).with_name("probe_courier_visibility.gd").resolve())
