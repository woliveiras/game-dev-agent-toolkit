from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from memory_paths import fixture, CASES
from cases import snapshot
from writing_trial import scoped


class Pairs(unittest.TestCase):
    def test_only_pointer_varies(self):
        for case in CASES:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                paths = []
                for arm in (False,True):
                    repo = Path(tmp)/str(arm)
                    repo.mkdir()
                    game = fixture(repo,10,case,arm)
                    self.assertTrue((game/".agents/skills/game-docs/SKILL.md").is_file())
                    paths.append(snapshot(repo/"studio"))
                self.assertEqual(len(paths[0]),10)
                self.assertTrue(scoped(*paths,{"index.md"}))
                self.assertEqual("index.md" in paths[1],case!="missing")
                self.assertEqual("campaign/new.md" in paths[1],case=="moved")
