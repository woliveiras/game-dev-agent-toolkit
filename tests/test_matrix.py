import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import matrix
import run


class MatrixTests(unittest.TestCase):
    def test_inventory_and_uncovered_pairs(self):
        cases = {key.split("/")[0] for key in matrix.coverage()["cases"]}
        self.assertEqual(cases, set(run.PROMPTS) | set(run.CREATOR) | set(run.beacon.PROMPTS) | set(run.guidance.PAIRS)
                         | set(run.shipping.PROMPTS) | set(run.systems.PROMPTS) | set(run.presentation.PROMPTS) | set(run.iteration.PROMPTS) | set(run.routes.PROMPTS) | {run.pause_keyboard.NAME, run.delivery.NAME})
        report = matrix.coverage({"one": "specialist prototype engineering plan"})
        pairs = report["uncovered_pairs"]["experience/stage"]
        self.assertEqual(len(pairs), 19)
        self.assertNotIn(("specialist", "prototype"), pairs)
        self.assertIn(("guided", "prototype"), pairs)
        with self.assertRaises(ValueError):
            matrix.coverage({"bad": "expert idea design explore"})
