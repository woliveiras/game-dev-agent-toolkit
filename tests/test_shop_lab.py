import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from native_eval import require_sandbox
from shop_lab import FAULTS, fixture, observe


class ShopControls(unittest.TestCase):
    def test_correct_purchase_and_mutations(self):
        try:
            require_sandbox("codex")
        except RuntimeError as err:
            self.skipTest(str(err))
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            fixture(game)
            good = observe(game,game)
            self.assertTrue(all(good.values()),(good,(game/"shop.log").read_text()[:520]))
            for name in FAULTS:
                with self.subTest(fault=name):
                    fixture(game,[name])
                    checks = observe(game,game)
                    self.assertTrue(checks["native"])
                    self.assertFalse(all(checks.values()))
