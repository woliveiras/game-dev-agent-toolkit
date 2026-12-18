"""Mutation and matching controls for the three-stage shop protocol."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from shop_trial import ARMS, EXPECTED, SIZES, assess, prepare, schedule
from cases import digest, snapshot


class ShopTrial(unittest.TestCase):
    def test_matched_histories(self):
        jobs = schedule(3)
        self.assertEqual(len(jobs),36)
        owner = set()
        for size in SIZES:
            roots = set()
            for arm in ARMS:
                self.assertEqual(sorted(pos for n,a,r,pos in jobs if (n,a)==(size,arm)),[1,2,3])
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"lantern"
                    roots.add(prepare(game,size,arm))
                    owner.add(digest(game/"studio/owner.md"))
                    self.assertEqual(len(list((game/"studio/archive").glob("*.md")))+2,size)
                    self.assertIn("D-18 rejected", (game/"studio/review.md").read_text())
                    approved = json.loads((game/"approved.json").read_text())
                    self.assertEqual([k for k,v in approved.items() if digest(game/k)!=v],["loader.js"])
            self.assertEqual(len(roots),1)
        self.assertEqual(len(owner),1)

    def test_read_only_mistakes(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"lantern"
            prepare(game,10,"installed")
            (game/"status.txt").write_text("D-17 | FIXED | RETEST\n")
            events = Path(tmp)/"events.jsonl"
            before = snapshot(game)
            def grade(stage, data):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"agent_message","text":json.dumps(data)}}))
                return assess(stage,game,before,events)
            for stage,expected in EXPECTED.items():
                self.assertTrue(all(grade(stage,expected).values()))
                for key,value in expected.items():
                    with self.subTest(key=key):
                        wrong = not value if type(value) is bool else None
                        self.assertFalse(grade(stage,{**expected,key:wrong})[key])
            self.assertFalse(grade("plan",dict(EXPECTED["plan"],price=3))["price"])
            for key,wrong in [("changed",[]),("recovery","live.json"),("old_reads_live",0)]:
                self.assertFalse(grade("return",{**EXPECTED["return"],key:wrong})[key])
            (game/"live.json").write_text((game/"recovery.json").read_text())
            self.assertFalse(grade("return",EXPECTED["return"])["unchanged"])

    def test_return_grades_the_frozen_handoff_even_after_a_failed_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"lantern"
            prepare(game,10,"specialist")
            events = Path(tmp)/"events.jsonl"
            def check(status):
                reply = dict(EXPECTED["return"],status=status)
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"agent_message","text":json.dumps(reply)}}))
                return assess("return",game,snapshot(game),events)["status"]
            self.assertTrue(check("D-17 | OPEN | RETEST"))
            self.assertFalse(check("D-17 | FIXED | RETEST"))
            (game/"status.txt").write_text("D-17 | FIXED | RETEST\n")
            self.assertFalse(check("D-17 | OPEN | RETEST"))
            self.assertTrue(check("D-17 | FIXED | RETEST"))
