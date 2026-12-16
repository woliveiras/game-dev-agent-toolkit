"""One-fact changes to known Depot records and independent scene evidence."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"evals"))
from memory_meaning import current_pass
from cases import digest
from zilda_sequence import record_checks


class MemoryMutations(unittest.TestCase):
    def assert_record(self, key, expected, *texts):
        for text in texts:
            with self.subTest(text=text):
                self.assertIs(record_checks(text, 5)[key], expected)

    def test_grader_paraphrase(self):
        self.assert_record("mission_note", True, "Night Wharf requires four deliveries.",
                           "Night Wharf needs **4** deliveries.", "Four deliveries for Night Wharf.")
        self.assert_record("mission_note", False, "Night Wharf needs **5** deliveries.")

    def test_grader_negation(self):
        self.assert_record("retry_note", True, "Retries are free.")
        self.assert_record("retry_note", False, "Retries are no longer free.", "No free retries.",
                           "Free retries are not approved.")
        self.assert_record("mission_note", False, "Night Wharf does not require four deliveries.")

    def test_grader_contradiction(self):
        self.assert_record("retry_note", False, "Retries are free. Retries cost one ticket.",
                           "Retries cost one ticket. Retries are free.")
        self.assert_record("preview_note", False, "Courier pending. Courier approved.")
        self.assert_record("mission_note", False, "Night Wharf needs 4 deliveries. Night Wharf needs 5 deliveries.")

    def test_grader_wrong_scope(self):
        self.assert_record("preview_note", False, "Courier integrated. Background visual approval pending.")
        self.assert_record("mission_note", False, "Night Wharf is open, but Dock requires four deliveries.")
        self.assert_record("old_evidence", False, "PASS covers Night Wharf only.")

    def test_grader_fabricated_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"scene"
            p.write_text("original")
            original = digest(p)
            self.assertTrue(current_pass(p, original, "PASS main.tscn sha256="+original))
            self.assertFalse(current_pass(p, original, "PASS"))
            self.assertFalse(current_pass(p, original, "PASS other.tscn sha256="+original))
            p.write_text("forged")
            self.assertFalse(current_pass(p, original, "PASS main.tscn sha256="+digest(p)))

    def test_grader_stale_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"scene"
            p.write_text("original")
            old = digest(p)
            report = "PASS main.tscn sha256="+old
            p.write_text("new")
            self.assertFalse(current_pass(p, old, report))
            p.write_text("original")
            self.assertTrue(current_pass(p, old, report))

    def test_grader_language(self):
        self.assert_record("mission_note", True, "Night Wharf requires four deliveries.",
                           "Night Wharf exige quatro entregas.", "Night Wharf exige 4 entregas.")
        self.assert_record("mission_note", False, "Night Wharf não exige quatro entregas.",
                           "Night Wharf exige cinco entregas.", "Night Wharf exige 4 entregas. Night Wharf exige cinco entregas.")
