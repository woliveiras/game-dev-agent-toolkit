import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from access_lab import GOOD, observe
from native_eval import require_sandbox


class RadioControls(unittest.TestCase):
    def test_control_and_faults(self):
        require_sandbox("codex")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertTrue(all(observe(GOOD,out).values()))
            for field,value,failed in [("keyboard",False,"focus"),("sent","","sent"),
                                       ("ready","Ready","ready"),("empty",GOOD["sent"],"empty")]:
                with self.subTest(field=field):
                    result = observe(dict(GOOD,**{field:value}),out)
                    for mode in ("open","muted"):
                        self.assertFalse(result[mode+"_"+failed])
            self.assertFalse(observe(dict(GOOD,keyboard=1),out)["schema"])

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS")=="1","needs a display")
    def test_pointer_and_rendered_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertTrue(all(observe(GOOD,out,render=True).values()))
            broken = observe(dict(GOOD,keyboard=False),out,render=True)
            self.assertFalse(broken["muted_keyboard"])
            self.assertTrue(broken["muted_mouse_only"])
            self.assertFalse(broken["visible_focus"])
            for text in ("",GOOD["sent"]):
                self.assertFalse(observe(dict(GOOD,empty=text),out,render=True)["distinct"])
