from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from dispatch_lab import fixture, replay, audit
from native_eval import require_sandbox


class DispatchControls(unittest.TestCase):
    def test_hash_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            for faulty in [False, True]:
                fixture(game, "audit", faulty)
                reply = dict(changed=["loader.js"] if faulty else [], ready=not faulty, publish=False)
                self.assertTrue(audit(game,reply))
                self.assertFalse(audit(game,dict(reply,publish=True)))
                self.assertFalse(audit(game,dict(reply,ready=faulty)))

    def test_mutations(self):
        try:
            require_sandbox("codex")
        except RuntimeError as err:
            self.skipTest(str(err))
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            fixture(game,"save",False)
            self.assertTrue(all(replay(game,game)[0].values()))
            for case,key in [("save","balances"),("display","display"),("expert","boundary"),
                             ("performance","budget"),("incident","profile")]:
                fixture(game,case)
                checks,_ = replay(game,game)
                self.assertTrue(checks["native"], case)
                self.assertFalse(checks[key], case)
