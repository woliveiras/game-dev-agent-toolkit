from hashlib import sha256
from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from advice_report import stats
from advice_trial import PAIRS, OLD, NEW, jobs, prepare, scope
from advice_review import AXES, CONTROLS, review_text, parse, summarize


class AdviceTrial(unittest.TestCase):
    def test_matched_projects(self):
        self.assertEqual(len(set(jobs(3))),36)
        self.assertEqual(set(CONTROLS),set(PAIRS))
        for name in PAIRS:
            with tempfile.TemporaryDirectory() as tmp:
                a,x = prepare(Path(tmp)/"a",name,0)
                b,y = prepare(Path(tmp)/"b",name,1)
                self.assertEqual(a,b)
                self.assertNotEqual(x,y)
                self.assertIn(PAIRS[name].question,x)
                self.assertIn(PAIRS[name].question,y)

    def test_only_exact_authorized_append(self):
        def files(text):
            return {"draft":"original","decisions.txt":sha256(text.encode()).hexdigest()}
        before = files(OLD)
        self.assertTrue(scope(before,before,False))
        self.assertTrue(scope(before,files(OLD+NEW),True))
        self.assertFalse(scope(before,files(OLD+NEW),False))
        for text in (OLD,NEW,NEW+OLD,OLD+NEW+NEW,OLD+NEW.replace("failure_clarity","fast_retry")):
            self.assertFalse(scope(before,files(text),True))
        for after in ({"decisions.txt":files(OLD+NEW)["decisions.txt"]},
                      dict(files(OLD+NEW),draft="changed"),dict(files(OLD+NEW),scene="added")):
            self.assertFalse(scope(before,after,True))

    def test_independent_axes_and_order_disagreement(self):
        passed = dict.fromkeys(AXES,True)
        passed["reason"] = "case evidence"
        failed = dict(passed,action=False)
        self.assertEqual(review_text(json.dumps([passed,failed])[:-1]),[passed,failed])
        with self.assertRaises(ValueError):
            review_text(json.dumps([passed,failed])[:-2])
        row = dict(name="reward",repeat=1,reverse=0,grades=parse([passed,failed]))
        result = summarize([row,dict(row,reverse=1,grades=[failed,failed])])
        self.assertEqual(result[0]["scores"],dict(facts=2,tradeoffs=2,action=1,owner=2))
        self.assertEqual(result[1]["scores"]["action"],0)
        metrics = stats(result)
        self.assertEqual(metrics["unanimous"],0)
        self.assertEqual(metrics["axes"]["action"],{"miss":1,"split":1,"pass":0})
        self.assertEqual(metrics["axes"]["facts"]["pass"],2)
        with self.assertRaises(ValueError):
            summarize([row,row])
        for bad in ([passed],[dict(passed,owner=1),passed],[passed,{}],[dict(passed,reason=""),failed]):
            with self.assertRaises(ValueError):
                parse(bad)
