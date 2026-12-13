from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from compare import compare


def record(*rows):
    return {"results": list(rows)}


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(case="a", status="PASS", assertions=[{"assertion": "x", "pass": True}])
        self.base = record(self.row)

    def test_loss_and_repeat_names(self):
        old = record(dict(self.row, assertions=self.row["assertions"] * 2))
        self.assertEqual(compare(old, self.base)["coverage_issues"], {"a": ["x"]})
        self.assertEqual(compare(record(dict(self.row, routing_status="PASS")), self.base)["status"], "FAIL")
        self.assertEqual(compare(self.base, record(dict(self.row, case="b")))["removed"], ["a"])

    def test_new_failure_blocked_and_invalid_records(self):
        for status in ("FAIL", "BLOCKED", "PASS"):
            result = compare(self.base, record(self.row, dict(self.row, case="b", status=status)))
            self.assertEqual(result["status"], status)
            self.assertEqual(result["added"], ["b"])
        for bad in [record(), record(self.row, self.row), record(dict(self.row, assertions=[]))]:
            with self.assertRaises(ValueError):
                compare(self.base, bad)

    def test_pair_requires_identical_packet(self):
        row = dict(self.row, case="guidance-resume", variant="control", common_sha256="one")
        for fingerprint, status in [("two", "FAIL"), ("one", "PASS")]:
            other = dict(row, variant="candidate", common_sha256=fingerprint)
            self.assertEqual(compare(self.base, record(self.row, row, other))["status"], status)

    def test_delivery_needs_matched_plans_and_fresh_projects(self):
        from compare import combine
        a = dict(self.row, case="delivery-plan", variant="control", common_sha256="one", implementation_sha256="one")
        b = dict(a, variant="candidate")
        self.assertEqual(compare(self.base, record(self.row, a))["status"], "FAIL")
        for field in ("implementation_sha256", "common_sha256"):
            self.assertEqual(compare(self.base, record(self.row, a, dict(b, **{field: "two"})))["status"], "FAIL")
        batch = dict(record(b, a), fixture_sha256={"probe": "hash"})
        combined = combine([self.base, batch])
        self.assertEqual(combined["pilot_fixture_sha256"]["delivery"], batch["fixture_sha256"])
        self.assertEqual(compare(self.base, combined)["status"], "PASS")

    def test_batch_mismatch_and_duplicate_retries_are_rejected(self):
        from compare import combine
        a = dict(self.base, model="one")
        b = dict(record(dict(self.row, case="b")), model="one")
        self.assertEqual(len(combine([a, b])["results"]), 2)
        for other in (a, dict(b, model="two")):
            with self.assertRaises(ValueError):
                combine([a, other])
