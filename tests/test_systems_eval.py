import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import systems


class SystemsPilot(unittest.TestCase):
    def test_controls(self):
        for case in systems.PROMPTS:
            expected = systems.CASES[case.removesuffix("-explicit")][3]
            self.assertTrue(systems.correct(case, expected))
            for key, value in expected.items():
                self.assertFalse(systems.correct(case, {**expected, key: not value}))
            with tempfile.TemporaryDirectory() as tmp:
                a, common = systems.prepare(Path(tmp)/"a", case, "control")
                b, other = systems.prepare(Path(tmp)/"b", case, "candidate")
                self.assertEqual(common, other)
                if case in systems.REVIEW:
                    self.assertEqual(set(a), set(b))
                    self.assertNotEqual(a[systems.REFS[case]], b[systems.REFS[case]])
                    self.assertNotEqual(a[systems.PLANNER], b[systems.PLANNER])
                else:
                    self.assertEqual(set(b) - set(a), set(systems.REFS.values()))

    def test_comparison_rejects_mismatched_tasks(self):
        import compare
        baseline = {"results": [{"case": "other", "assertions": [], "status": "BLOCKED"}]}
        for case in systems.PROMPTS:
            for variant in ["control", "candidate"]:
                batch = {"fixture_sha256": {}, "results": [
                    {"case": case, "variant": variant, "status": "BLOCKED", "common_sha256": "a"}]}
                merged = compare.combine([baseline, batch])
                self.assertIn(case, compare.compare(baseline, merged)["coverage_issues"])

    def test_explicit_comparisons_specify_reference_boundary(self):
        for case in systems.REVIEW:
            self.assertIn("only this reference", systems.PROMPTS[case])
            self.assertIn(systems.REFS[case], systems.PROMPTS[case])
        for case in ("balance", "perception", "receipt", "solvable"):
            self.assertNotIn(".md", systems.PROMPTS[case])

    def test_matched_output_and_read_budget(self):
        for case in systems.PROMPTS:
            for field in systems.CASES[case.removesuffix("-explicit")][3]:
                self.assertIn('"' + field + '"', systems.PROMPTS[case])
            if case not in systems.REVIEW:
                self.assertIn("at most one", systems.PROMPTS[case])
