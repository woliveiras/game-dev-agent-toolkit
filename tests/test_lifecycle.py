import sys
import tempfile
import unittest
from pathlib import Path
import shutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import lifecycle
from cases import ROOT, godot_binary
from native_eval import native


class LifecycleTests(unittest.TestCase):
    def test_checkpoints_reject_changes_and_invented_approval(self):
        before = {"save": "a", "note": "draft"}
        self.assertTrue(lifecycle.only(before, dict(before, save="b"), {"save"}))
        self.assertFalse(lifecycle.only(before, {"save": "b"}, {"save"}))
        self.assertFalse(lifecycle.exact({"approved": 1}, {"approved": True}))
        self.assertFalse(lifecycle.exact({"published": True}, {"published": False}))

    @unittest.skipUnless(godot_binary() and shutil.which("codex"), "needs Godot and Codex sandbox")
    def test_real_migration_detects_hardcoding_unknown_versions_and_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = root / "game"
            lifecycle.prepare(work)
            self.assertEqual(lifecycle.version(work), "0.5.0")
            for i, body in enumerate([
                '',
                'if data.version == 1: data.coins = 37',
                'if data.version == 99: return data',
                'if data.version == 2: return {}',
                'if data.version == 1: data.extra = true',
            ]):
                (work / "save_upgrade.gd").write_text(
                    "extends RefCounted\nstatic func upgrade(data: Dictionary) -> Dictionary:\n"
                    f"    {body}\n"
                    "    if data.version == 1: return {'version':2, 'wallet':data.coins}\n"
                    "    return data if data.version == 2 else {}\n")
                code, clean, output = native(shutil.which("codex"), work, root, str(i),
                                             ["--script", str(ROOT / "evals/probe_save.gd")])
                self.assertTrue(clean, output)
                self.assertEqual(code, int(i != 0), output)

    def test_decision_is_checked_against_pristine_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "game"
            before = lifecycle.prepare(work)
            path = work / "DESIGN.md"
            path.write_text(lifecycle.DESIGN + lifecycle.DECISION + "\n")
            def stop(label, request, skill):
                self.assertEqual(label, "return")
                self.assertEqual(lifecycle.version(work), (ROOT / "VERSION").read_text().strip())
                self.assertEqual(path.read_text().count(lifecycle.DECISION), 1)
                raise InterruptedError("reached return")
            with self.assertRaisesRegex(InterruptedError, "reached return"):
                lifecycle.sequence(work, before, stop, None, root)

    def test_numeric_wallet_from_godot_json(self):
        self.assertTrue(lifecycle.wallets([37.0, 0, 153]))
        self.assertFalse(lifecycle.wallets([37.001, 0, 153]))
        self.assertFalse(lifecycle.wallets([37, False, 153]))
        self.assertFalse(lifecycle.wallets([37, 0]))
