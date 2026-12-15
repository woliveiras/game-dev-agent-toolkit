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

    def test_nested_skill_list_preserves_directory(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            events = repo / "events.jsonl"
            for prefix, content, found in (("game/", "full", True), ("other/", "full", False),
                                           ("game/", "partial", False)):
                events.write_text(json.dumps({"type":"item.completed", "item":{
                    "type":"command_execution", "aggregated_output":content,
                    "command":"cat "+prefix+".agents/skills/{game-docs,game-planner}/SKILL.md"}}))
                self.assertEqual(bool(trial.run.observed_document(
                    events, "game/"+trial.SKILL, "full", repo)[1]), found)

    def test_archived_turn_uses_archived_source(self):
        import lifecycle
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            lifecycle.prepare(work)
            expected = (work / trial.SKILL).read_text().strip()
            self.assertEqual(trial.run.creator_source("lifecycle", "start", "game-docs"), expected)
            self.assertEqual(trial.run.creator_source("lifecycle", "return", "game-docs"),
                             (trial.ROOT / "skills/game-docs/SKILL.md").read_text().strip())

    def test_literal_change_of_directory(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            events = repo / "events.jsonl"
            for cmd, expected in (
                ("cd game; cat .agents/skills/{game-docs,game-planner}/SKILL.md", True),
                ("cd game/.agents/skills && cat game-docs/SKILL.md game-planner/SKILL.md", True),
                ("cd other && cat .agents/skills/game-docs/SKILL.md", False),
                ("cd $GAME && cat .agents/skills/game-docs/SKILL.md", False),
                ("cd game; cat ../.agents/skills/game-docs/SKILL.md", False),
            ):
                events.write_text(json.dumps({"type":"item.completed", "item":{
                    "type":"command_execution", "aggregated_output":"full",
                    "command":"/bin/zsh -lc '"+cmd+"'"}}))
                self.assertEqual(bool(trial.run.observed_document(
                    events, "game/"+trial.SKILL, "full", repo)[1]), expected)

    def test_matched_index_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            game = trial.prepare(repo, trial.ROOT, True, 100, indexed=False)
            initial = trial.snapshot(repo)
            archive = (repo / "studio/history.md").read_text()
            self.assertEqual(archive.count("Archive note"), 100)
            self.assertEqual((repo / "studio/index.md").read_text(), archive)
            self.assertEqual(game, repo / "game")
            trial.write_index(repo / "studio", True)
            after = trial.snapshot(repo)
            self.assertEqual({key for key in initial if initial[key] != after[key]}, {"studio/index.md"})
            self.assertEqual(initial.keys(), after.keys())
            self.assertNotIn("Archive note", (repo / "studio/index.md").read_text())
