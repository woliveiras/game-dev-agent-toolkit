from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import lamp_history as lamp
from native_eval import require_sandbox
from cases import godot_binary


class LampControls(unittest.TestCase):
    def test_decisions(self):
        target = lamp.EXPECTED
        self.assertTrue(all(lamp.grade(target, target).values()))
        for key, wrong in dict(decision="D3", timed=True, owner="_input", scene_current=True,
                               art_current=True, touch_approved=True, lamps=True).items():
            checks = lamp.grade(dict(target, **{key: wrong}), target)
            self.assertEqual([k for k in checks if not checks[k]], [key])

    @unittest.skipUnless(godot_binary() and shutil.which("codex"), "needs Godot and Codex sandbox")
    def test_real_input(self):
        require_sandbox("codex")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            game = lamp.prepare(out, lamp.ROOT)
            self.assertEqual(lamp.probe(game, out, "double"), [0, 0, 2, 3, 4, 0, 2])
            (game / lamp.SCRIPT).write_text(lamp.GOOD)
            self.assertEqual(lamp.probe(game, out, "fixed"), [0, 0, 1, 2, 2, 0, 1])

    def test_upgrade_observer_rejects_mutations(self):
        from unittest.mock import patch
        for file in ("profile.json", "project.godot", "tools/validation.json"):
            with self.subTest(file=file), tempfile.TemporaryDirectory() as tmp:
                game = lamp.prepare(Path(tmp), lamp.ROOT)

                def mutate(command, **kwargs):
                    if "--dry-run" in command:
                        (game / file).write_text("lost")

                with patch.object(lamp.subprocess, "run", side_effect=mutate):
                    checks = lamp.upgrade(game, lamp.ROOT)
                self.assertFalse(checks["preview"])
                self.assertFalse(checks["preserved"])
