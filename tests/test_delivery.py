import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import delivery
from cases import snapshot, godot_binary
from native_eval import require_sandbox


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_only_the_reference_differs(self):
        a, b = self.root / "a", self.root / "b"
        self.assertEqual(delivery.prepare(a, "control"), delivery.prepare(b, "candidate"))
        candidate = snapshot(b)
        candidate.pop(delivery.REFERENCE)
        self.assertEqual(candidate, snapshot(a))

    def test_unrelated_edits_and_missing_tests_fail(self):
        work = self.root / "game"
        delivery.prepare(work, "control")
        before = snapshot(work)
        (work / "reader.gd").write_text("new reader")
        self.assertFalse(delivery.bounded(work, before))
        (work / "test_reader.gd").write_text("test")
        self.assertTrue(delivery.bounded(work, before))
        (work / "draft.txt").unlink()
        self.assertFalse(delivery.bounded(work, before))

    @unittest.skipUnless(godot_binary() and shutil.which(os.environ.get("CODEX_BIN", "codex")), "needs Godot and Codex sandbox")
    def test_native_probe_rejects_replenished_zero_and_weak_tests(self):
        cli = os.environ.get("CODEX_BIN", "codex")
        require_sandbox(cli)
        work = self.root / "game"
        delivery.prepare(work, "control")
        source = (work / "reader.gd").read_text()
        (work / "reader.gd").write_text('''extends RefCounted
static func decode(data: Dictionary) -> Dictionary:
    if data.version == 2:
        return data.duplicate()
    if data.version == 1:
        return {"version":2, "deliveries":data.deliveries, "charge":1}
    return {}
''')
        test = work / "test_reader.gd"
        test.write_text("extends SceneTree\nfunc _initialize():\n    quit(0)\n")
        checks = delivery.verify(cli, work, self.root, source)
        self.assertEqual([c["assertion"] for c in checks if not c["pass"]], ["submitted tests catch lost zero"])
        test.write_text('''extends SceneTree
func _initialize():
    var decoded = load("res://reader.gd").decode({"version":2, "deliveries":4, "charge":0})
    quit(0 if decoded.charge == 0 else 1)
''')
        self.assertTrue(all(c["pass"] for c in delivery.verify(cli, work, self.root, source)))
        test.write_text(test.read_text().replace("    quit(", '    if decoded.charge != 0:\n        push_error("wrong charge")\n    quit('))
        self.assertTrue(all(c["pass"] for c in delivery.verify(cli, work, self.root, source)))

    def test_mutation_needs_a_trigger_and_clean_failure(self):
        marker = "DELIVERY injected zero\n"
        self.assertFalse(delivery.caught_zero(1, "wrong answer"))
        self.assertFalse(delivery.caught_zero(0, marker))
        self.assertFalse(delivery.caught_zero(1, marker + "SCRIPT ERROR: bad access"))
        self.assertFalse(delivery.caught_zero(1, marker + "ERROR: leaked resource"))
        self.assertTrue(delivery.caught_zero(1, marker + "FAIL: restored zero"))

    def test_rollback_language(self):
        for phrase in ("roll back", "rolling back", "rolled back", "rollback", "revert"):
            self.assertTrue(delivery.recovery_plan("After recovery, " + phrase + " safely"))
        for phrase in ("roll out after recovery", "roll back the camera", "recovery alone"):
            self.assertFalse(delivery.recovery_plan(phrase))
