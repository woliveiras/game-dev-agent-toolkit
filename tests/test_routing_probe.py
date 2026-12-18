"""The routing study varies discovery while keeping the decision and guidance fixed."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"evals"))
import routing_probe as probe


class RoutingProbe(unittest.TestCase):
    def test_selected_reference_has_one_owner_and_a_live_link(self):
        for arm in probe.ARMS:
            with self.subTest(arm=arm), tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp)
                probe.shipping.prepare(game, "loader-change", "candidate")
                instructions = (game/"AGENTS.md").read_text()
                before = probe.snapshot(game)
                probe.configure(game, arm)
                if arm == "installed":
                    self.assertEqual(probe.snapshot(game), before)
                self.assertTrue((game/"AGENTS.md").read_text().startswith(instructions))
                planner = game/probe.shipping.PLANNER
                for topic in ("performance", "release"):
                    relative = Path("references")/(topic+".md")
                    body = (probe.ROOT/"skills/game-planner"/relative).read_text()
                    if arm == "specialist":
                        self.assertFalse((planner.parent/relative).exists())
                        relative = Path("..")/("game-"+topic)/"SKILL.md"
                    self.assertIn(f"]({relative})", planner.read_text())
                    target = (planner.parent/relative).resolve()
                    self.assertTrue(target.read_text().endswith(body))
                    if arm != "installed":
                        self.assertIn(str(target.relative_to(game.resolve())), (game/"AGENTS.md").read_text())
