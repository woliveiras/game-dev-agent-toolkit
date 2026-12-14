from pathlib import Path
import copy
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"template/tools"))


class Profile(unittest.TestCase):
    def setUp(self):
        import frame_budget
        self.compare = frame_budget.compare
        self.a = dict(identity="a"*64, scenario="route", target=["machine"], warmup=120,
                      run=0, lost=False, frames_ms=[10,20,20,10], memory_bytes=[100,200])
        self.b = copy.deepcopy(self.a)
        self.b.update(identity="b"*64)
        self.policy = dict(target=["machine"],baseline="a"*64, p95_ms=25, noise_ms=2, peak_bytes=220, samples=4,runs=1)

    def test_limit_and_regression(self):
        result = self.compare([self.a],[self.b],self.policy)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["candidate"][0]["p50_ms"],15)
        self.b["frames_ms"] = [23]*4
        self.assertEqual(self.compare([self.a],[self.b],self.policy)["status"],"FAIL")
        self.b["frames_ms"] = [10]*4
        self.b["memory_bytes"] = [221]
        self.assertEqual(self.compare([self.a],[self.b],self.policy)["status"],"FAIL")

    def test_incomplete(self):
        for key,value in [("memory_bytes",[]),("target",["other"]),("lost",True),
                          ("frames_ms",[1,2,float("nan"),3]),("frames_ms",[1]),("run",1),
                          ("frames_ms",[True]*4),("warmup",0),("scenario","different")]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                self.compare([self.a],[{**self.b,key:value}],self.policy)
        with self.assertRaises(ValueError):
            self.compare([self.a],[self.b],{**self.policy,"target":["other"]})
        with self.assertRaises(ValueError):
            self.compare([self.a]*2,[self.b]*2,{**self.policy,"runs":2})
        with self.assertRaises(ValueError):
            self.compare([self.a],[self.b],{**self.policy,"baseline":"other"})
