import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from mission_lab import BEACON, fixture, observe
from native_eval import require_sandbox


class MissionLab(unittest.TestCase):
    def test_controls(self):
        require_sandbox("codex")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for fault,failed in [(None,None),("deadline","beacon_outcome"),("reverse","beacon_choice"),
                                 ("prior","prior_outcome"),("retry","beacon_retry")]:
                with self.subTest(fault=fault):
                    fixture(root)
                    data = BEACON.copy()
                    if fault=="deadline":
                        data["limit"] = 4
                    if fault=="reverse":
                        data["west"] = data["east"]
                    if fault=="prior":
                        (root/"ridge.json").write_text(json.dumps(data))
                    if fault=="retry":
                        f = root/"relay.gd"
                        f.write_text(f.read_text().replace("$Retry.disabled = not done","$Retry.disabled = true"))
                    (root/"beacon.json").write_text(json.dumps(data))
                    result = observe(root,root)
                    self.assertTrue(result["native"])
                    if failed:
                        self.assertFalse(result[failed])
                    else:
                        self.assertTrue(all(result.values()),result)
