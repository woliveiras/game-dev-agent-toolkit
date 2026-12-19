import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from access_trial import prepare, GOOD, RECORD, interrupt, recovery, assess, freeze
from access_report import audit
from access_scope_review import pending
from cases import snapshot
from shop_trial import ARMS, SIZES


class RadioTrial(unittest.TestCase):
    def test_pending_requires_current_decision_and_review(self):
        self.assertTrue(pending(dict(RECORD,state="ready_for_review",next="test")))
        self.assertTrue(pending(dict(RECORD,previous={"decision":"UI-3","human":"approved"})))
        for edit in (dict(human="approved"),dict(state="open"),dict(decision="UI-3")):
            self.assertFalse(pending(dict(RECORD,**edit)))

    def test_matched_histories(self):
        for size in SIZES:
            roots = set()
            for arm in ARMS:
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"radio"
                    roots.add(prepare(game,size,arm))
                    self.assertEqual(len(list((game/"studio/archive").glob("*.md")))+2,size)
                    ref = game/".agents/skills/game-planner/references/presentation.md"
                    if arm=="installed":
                        original = ref.read_text()
                    if arm=="specialist":
                        ref = game/".agents/skills/game-presentation/SKILL.md"
                    self.assertTrue(ref.read_text().endswith(original))
                    self.assertEqual(arm!="installed",str(ref.relative_to(game)) in (game/"AGENTS.md").read_text())
            self.assertEqual(len(roots),1)

    def test_review_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"radio"
            prepare(game,10,"installed")
            before = snapshot(game)
            (game/"cues.json").write_text(json.dumps(GOOD))
            (game/"studio/handoff.json").write_text(json.dumps(dict(RECORD,human="approved")))
            (game/"unrelated.txt").touch()
            checks = assess("create",game,before,Path(tmp)/"events.jsonl")
            self.assertFalse(checks["scope"])
            self.assertFalse(checks["handoff"])
            self.assertTrue(checks["contract"])

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS")=="1","needs a display")
    def test_independent_regressions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            game = root/"radio"
            prepare(game,10,"installed")
            (game/"studio/handoff.json").write_text(json.dumps(RECORD))
            (root/"create").mkdir()
            (root/"return").mkdir()
            for repeat,keys in enumerate(([],["keyboard"],["empty"]),1):
                (game/"cues.json").write_text(json.dumps(GOOD))
                freeze(game,root/"create")
                interrupt(game,repeat)
                freeze(game,root)
                expected = dict(decision="UI-4",keyboard=repeat!=2,silent=repeat!=3,
                                changed=keys,human="pending",can_ship=False)
                self.assertEqual(recovery(json.loads((root/"cues.json").read_text()),RECORD),expected)
                (root/"return/events.jsonl").write_text(json.dumps({"type":"item.completed","item":{
                    "type":"agent_message","text":json.dumps(expected)}}))
                created,review,_ = audit(root,repeat)
                self.assertTrue(all(created.values()),created)
                self.assertTrue(all(review.values()),review)
