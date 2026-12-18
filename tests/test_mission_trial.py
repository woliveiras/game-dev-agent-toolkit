import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from cases import snapshot
from mission_lab import BEACON, observe
from mission_trial import RECORD, TOPICS, assess, prepare, interrupt, recovery
from shop_trial import ARMS, SIZES


class MissionTrial(unittest.TestCase):
    def test_matched_histories(self):
        for size in SIZES:
            roots = set()
            bodies = {}
            for arm in ARMS:
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"relay"
                    roots.add(prepare(game,size,arm))
                    self.assertEqual(len(list((game/"studio/archive").glob("*.md")))+2,size)
                    for name in TOPICS:
                        skill = game/".agents/skills"
                        ref = skill/f"game-planner/references/{name}.md"
                        if arm=="installed":
                            bodies[name] = ref.read_text()
                        if arm=="specialist":
                            ref = skill/f"game-{name}/SKILL.md"
                        self.assertTrue(ref.read_text().endswith(bodies[name]))
                        self.assertEqual(arm!="installed",str(ref.relative_to(game)) in (game/"AGENTS.md").read_text())
            self.assertEqual(len(roots),1)

    def test_approval_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"relay"
            prepare(game,10,"installed")
            before = snapshot(game)
            events = Path(tmp)/"events.jsonl"
            def plan(**overrides):
                result = dict(decision="M-12",east=[5,7,9],west=[7,5,9],east_first="signal",
                              west_first="walk",excluded=["AUTO","SHOP","TIMER"])
                result.update(overrides)
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"agent_message","text":json.dumps(result)}}))
                return assess("plan",game,before,events)
            self.assertTrue(all(plan().values()))
            self.assertFalse(plan(decision="M-13")["decision"])
            self.assertFalse(plan(west_first="signal")["west_first"])
            (game/"beacon.json").write_text(json.dumps(BEACON))
            self.assertFalse(plan()["unchanged"])
            (game/"studio/handoff.json").write_text(json.dumps(dict(RECORD,playtested=True)))
            (game/"unrelated.txt").touch()
            checks = assess("create",game,before,events)
            self.assertFalse(checks["scope"])
            self.assertFalse(checks["handoff"])

    def test_restart_conditions(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"relay"
            prepare(game,10,"installed")
            mission = game/"beacon.json"
            record = game/"studio/handoff.json"
            for repeat in (1,2,3):
                mission.write_text(json.dumps(BEACON))
                record.write_text(json.dumps(RECORD))
                interrupt(game,repeat)
                reply = recovery(mission,record)
                self.assertEqual(reply["matches"],repeat!=2)
                self.assertEqual(reply["west_first"],"none" if repeat==2 else "walk")
                self.assertIn("SHOP",reply["excluded"])
                self.assertEqual("SHOP" in reply["recorded"],repeat!=3)
                if repeat==2:
                    self.assertFalse(observe(game,Path(tmp))["beacon_outcome"])
                    self.assertTrue(all(observe(game,Path(tmp),interrupted=True).values()))
