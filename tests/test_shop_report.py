import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from cases import digest
from shop_report import measure, summarize
from shop_trial import prepare


class MeasurementTests(unittest.TestCase):
    def test_complete_text_and_independent_digest_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"lantern"
            prepare(root,10,"installed")
            events = root/"events.jsonl"
            def observe(command, output):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"command_execution","aggregated_output":output,"command":command}})+"\n"+
                    json.dumps({"type":"turn.completed"}))
                files = {path:(root/path).read_text() for path in
                         ["approved.json","studio/archive/0000.md","studio/owner.md","status.txt"]}
                return measure(events,root,files,"installed","return")
            manifest = (root/"approved.json").read_text()
            self.assertFalse(observe("cat approved.json",manifest)["digest_output"])
            owner = (root/"studio/owner.md").read_text()
            archive = (root/"studio/archive/0000.md").read_text()
            hashes = "".join(f"{digest(root/k)}  {k}\n" for k in json.loads(manifest))
            result = observe("cat studio/owner.md; shasum -a 256 *.*",owner*2+archive+hashes)
            self.assertTrue(result["digest_output"])
            self.assertEqual(result["archive_files"],1)
            self.assertEqual(result["unique_bytes"],len((owner+archive).encode()))
            self.assertFalse(observe("cat approved.json",manifest+hashes.splitlines()[0])["digest_output"])

    def test_exclude_failures_from_cost(self):
        rows = []
        for success,value in [(True,5),(True,9),(False,2000)]:
            stages = {name:dict(status="PASS" if success else "FAIL",metrics={"seconds":value},
                                targets={k:True for k in keys}) for name,keys in
                      {"plan":["planner","economy"],"repair":["docs","asset-development","save"],
                       "return":["docs","save","release"]}.items()}
            rows.append(dict(stages=stages,success=success))
        summary = summarize(rows)
        self.assertEqual(summary["passed"],2)
        self.assertEqual(summary["journey"]["seconds"],[15,21,27])
