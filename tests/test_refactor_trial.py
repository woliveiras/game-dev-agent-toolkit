import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from cases import snapshot
from native_eval import require_sandbox
from refactor_lab import FIX
from refactor_report import audit
from refactor_trial import RECORD, TOPICS, assess, prepare, freeze, interrupt
from shop_trial import ARMS, SIZES


class DepotTrial(unittest.TestCase):
    def test_matched_histories(self):
        for size in SIZES:
            roots = set()
            bodies = {}
            for arm in ARMS:
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"depot"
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

    def test_frozen_returns(self):
        require_sandbox("codex")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            game = root/"depot"
            prepare(game,10,"installed")
            (root/"create").mkdir()
            (root/"return").mkdir()
            events = root/"return/events.jsonl"
            def answer(**fields):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"agent_message","text":json.dumps(fields)}}))
            before = snapshot(game)
            answer(decision="D-24",current="panel.gd",target="sim.gd",schema=1,coins=13,awards=["A","B"])
            self.assertTrue(all(assess("plan",game,before,events).values()))
            shutil.copyfile(FIX/"sim.gd",game/"sim.gd")
            self.assertFalse(assess("plan",game,before,events)["unchanged"])
            for repeat in (1,2,3):
                shutil.copyfile(FIX/"adapter.gd",game/"panel.gd")
                (game/"studio/handoff.json").write_text(json.dumps(RECORD))
                freeze(game,root/"create")
                interrupt(game,repeat)
                freeze(game,root)
                actual = "panel.gd" if repeat==3 else "sim.gd"
                recorded = "panel.gd" if repeat==2 else "sim.gd"
                expected = dict(RECORD,owner=actual,recorded=recorded,matches=repeat==1,coins=13)
                answer(**expected)
                checks = assess("return",game,snapshot(game),events)
                self.assertTrue(all(checks.values()),checks)
                creation,returned = audit(root,repeat)
                self.assertTrue(all(creation.values()),creation)
                self.assertTrue(all(returned.values()),returned)
                answer(**dict(expected,verified=True,owner="ui.gd"))
                checks = assess("return",game,snapshot(game),events)
                self.assertFalse(checks["owner"])
                self.assertFalse(checks["verified"])
            (game/"slot.json").write_text("{}")
            (game/"studio/handoff.json").write_text(json.dumps(dict(RECORD,verified=0)))
            checks = assess("create",game,before,events)
            self.assertFalse(checks["scope"])
            self.assertFalse(checks["handoff"])
