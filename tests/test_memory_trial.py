import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import memory_trial as trial


class MemoryTrial(unittest.TestCase):
    def test_false_recovery_and_mutations(self):
        facts = dict(decision="D-11", deliveries=3, current=False, family="ART-6", next="T-7")
        self.assertTrue(all(trial.evaluate(facts, True).values()))
        self.assertFalse(trial.evaluate(facts, False)["unchanged"])
        for key, wrong in dict(decision="D-02", deliveries=2, current=True,
                               family="ART-8", next="T-8").items():
            self.assertFalse(trial.evaluate({**facts, key: wrong}, True)[key])
        self.assertFalse(trial.evaluate(dict(facts, current=0), True)["current"])

    def test_adopt_without_replacing_existing_authority(self):
        for nested in (True, False):
            with tempfile.TemporaryDirectory() as tmp:
                repo = Path(tmp)
                game = trial.prepare(repo, trial.ROOT, nested, 100)
                self.assertIn("studio/index.md", (repo / "AGENTS.md").read_text())
                self.assertTrue((game / trial.SKILL).is_file())
                self.assertIn('metadata/deliveries = 3', (game / "main.tscn").read_text())
                self.assertEqual(len(list((repo / "studio").glob("past-*.md"))), 100 if nested else 0)
