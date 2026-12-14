import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import market_session


class Trial(unittest.TestCase):
    def test_isolated_reopen(self):
        def launch(cmd):
            self.assertIn("--local-best", cmd)
            self.assertNotIn("--persist-best", cmd)
            work = Path(cmd[cmd.index("--path")+1])
            self.assertTrue((work/"variable-4.score").is_file())
            (work/"variable-9.score").write_text("9")
            (work/"actions.jsonl").write_text("action")
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp)/"trial"
            with patch.object(sys, "argv", ["market", "--trial", str(profile)]), patch.object(
                    market_session, "godot_binary", return_value="godot"), patch.object(
                    market_session.subprocess, "call", side_effect=launch):
                self.assertEqual(market_session.main(), 0)
                self.assertEqual((profile/"variable-9.score").read_text(), "9")
                self.assertEqual(market_session.main(), 0)
                self.assertEqual(len(list(profile.glob("*/actions.jsonl"))), 2)
                (profile/"variable-9.score").write_text("invalid")
                with self.assertRaises(SystemExit):
                    market_session.main()
