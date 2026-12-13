import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import routes
from native_eval import require_sandbox
from cases import godot_binary


class SliceTests(unittest.TestCase):
    @unittest.skipUnless(godot_binary(), "needs Godot")
    def test_deadline_recovery_and_mutations(self):
        import slice_trial as trial
        cli = os.getenv("CODEX_BIN", "codex")
        require_sandbox(cli)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            game = root / "game"
            trial.install(game)
            rule = game / "deadline.gd"
            for limit, expected in [(10, False), (4, False), (5, True)]:
                rule.write_text((trial.BASE / "deadline.gd").read_text().replace(":= 5", f":= {limit}"))
                self.assertEqual(trial.probe(cli, game, root, "deadline"), expected)
            if os.getenv("GAME_DEV_TEST_EXPORT"):
                self.assertTrue(trial.export(cli, game, root))
