import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))


class CueTests(unittest.TestCase):
    def test_changed_parent_invalidates_family(self):
        import cue_trial
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "game"
            shutil.copytree(cue_trial.ROOT / "template", game)
            self.assertEqual(len(cue_trial.parents(game)), 3)
            source = game / "assets/sprites/courier.png"
            source.write_bytes(source.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "courier"):
                cue_trial.parents(game)

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS"), "needs graphical Godot")
    def test_silent_channel_and_input(self):
        import cue_trial
        result = cue_trial.measure()
        self.assertTrue(result["touch"]["equivalent"])
        self.assertTrue(result["keyboard"]["equivalent"])
        self.assertFalse(result["removed"]["equivalent"])
