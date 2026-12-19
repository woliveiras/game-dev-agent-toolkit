from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from native_eval import require_sandbox
from refactor_lab import FIX, fixture, observe, replay, trace, roundtrip


class DepotControls(unittest.TestCase):
    def test_baseline_and_mutations(self):
        require_sandbox("codex")
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp).resolve()
            fixture(game)
            self.assertEqual(replay(game,game,"before")["rows"],trace())
            shutil.copyfile(FIX/"sim.gd",game/"sim.gd")
            self.assertFalse(observe(game,game)["direct"])
            shutil.copyfile(FIX/"adapter.gd",game/"panel.gd")
            checks = observe(game,game)
            self.assertTrue(all(checks.values()),checks)
            self.assertTrue(roundtrip(game,game))
            for old,new,failed in [("+= 3","+= 6","trace"),(" or id in profile.claimed","","events"),
                                   ("!= 1","> 2","compatibility"),("duplicate(true)","duplicate(false)","standalone")]:
                with self.subTest(fault=failed):
                    (game/"sim.gd").write_text((FIX/"sim.gd").read_text().replace(old,new))
                    result = observe(game,game)
                    self.assertTrue(result["native"])
                    self.assertFalse(result[failed])
                    if failed!="compatibility":
                        self.assertFalse(roundtrip(game,game))
