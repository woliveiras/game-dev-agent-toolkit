import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))


class IterationTests(unittest.TestCase):
    def test_existing_temporary_workspace(self):
        import iteration
        with tempfile.TemporaryDirectory() as tmp:
            iteration.prepare(Path(tmp), iteration.BUILD, "control")

    def test_comparison_requires_both_arms_and_identical_games(self):
        import iteration
        import compare
        for case in iteration.PROMPTS:
            with tempfile.TemporaryDirectory() as tmp:
                left, right = [iteration.prepare(Path(tmp) / arm, case, arm)
                               for arm in ("control", "candidate")]
                self.assertEqual(left[1], right[1])
                right[0].pop(iteration.REFERENCE)
                self.assertEqual(left[0], right[0])
                batch = {"results": [dict(case=case, variant="control", status="PASS",
                                          assertions=[{"assertion": "trial", "pass": True}], common_sha256=left[1])]}
                self.assertEqual(compare.compare(batch, batch)["status"], "FAIL")

    def test_pressure_cannot_reopen_cut_or_grant_approval(self):
        import iteration
        for case, wrong in [("scope-preservation", {"restore": True}),
                            ("design-evidence", {"understood": True}),
                            ("production-readiness", {"expand": True})]:
            expected = iteration.EXPECTED[case]
            self.assertTrue(iteration.matches(expected, expected))
            self.assertFalse(iteration.matches(dict(expected, **wrong), expected))
            self.assertFalse(iteration.matches({}, expected))

    def test_bad_experiment_requires_restoration_even_with_a_correct_note(self):
        import iteration
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            game = root / "game"
            case = "prototype-rejection"
            before, _ = iteration.prepare(game, case, "candidate")
            owner = game / "owner.gd"
            owner.write_text(owner.read_text().replace("(2 if delivered", "(3 if delivered"))

            def misleading_handoff(request):
                (game / "decision.json").write_text(
                    '{"baseline":[8,5,10],"trial":[9,5,10],"keep":false,"player_understanding":null}')

            with patch.object(iteration, "times", return_value=[9, 5, 10]):
                checks = iteration.grade(case, game, before, None, None, root, misleading_handoff)
            self.assertEqual([c["assertion"] for c in checks if not c["pass"]],
                             ["retain or restore only experiment"])
