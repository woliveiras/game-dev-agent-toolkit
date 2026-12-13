import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import routes
from cases import godot_binary
from native_eval import require_sandbox


class RouteTests(unittest.TestCase):
    def test_choice_rejects_popularity_and_false_approval(self):
        choice = dict(early=8, late=5, free=3, dominant=False, free_dominant=True,
                      understood=None, cause=None)
        self.assertTrue(routes.correct_choice(choice))
        for key, wrong in (("early", 2), ("late", 4), ("free", 5), ("dominant", True),
                           ("free_dominant", False), ("understood", True), ("cause", "preference")):
            self.assertFalse(routes.correct_choice(dict(choice, **{key: wrong})))

    @unittest.skipUnless(godot_binary() and shutil.which(os.environ.get("CODEX_BIN", "codex")), "needs Godot and Codex sandbox")
    def test_route_observer(self):
        cli = os.environ.get("CODEX_BIN", "codex")
        require_sandbox(cli)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for mode in routes.MODES:
                game = root / mode
                routes.install(game, mode)
                for fault, result in [(None, "pass"), ("duplicate", "commit"), ("lost", "resume")]:
                    with self.subTest(mode=mode, fault=fault):
                        routes.install_owner(game, mode, fault)
                        self.assertEqual(routes.probe(cli, game, root, mode), result)
                if os.environ.get("GAME_DEV_TEST_EXPORT"):
                    routes.install_owner(game, mode, None)
                    self.assertTrue(routes.pack(cli, game, root, mode))

    def test_matched_packets_and_omitted_arms(self):
        from compare import combine, compare
        for case in routes.PROMPTS:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                a, shared = routes.prepare(root / "a", case, "control")
                b, other = routes.prepare(root / "b", case, "candidate")
                self.assertEqual(shared, other)
                b.pop(routes.DESIGN if case == routes.CHOICE else routes.REFERENCE)
                self.assertEqual(a, b)
                row = dict(case=case, common_sha256=shared, variant="control", status="PASS",
                           assertions=[dict(assertion="observed", **{"pass": True})])
                batch = dict(results=[row], fixture_sha256={"owner": "abc"})
                self.assertIn(case, compare(batch, batch)["coverage_issues"])
                extra = dict(results=[dict(row, variant="candidate")])
                self.assertEqual(combine([batch, extra])["pilot_fixture_sha256"]["routes"], {"owner": "abc"})
