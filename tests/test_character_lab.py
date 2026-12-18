import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from character_lab import GOOD, capture, inherited, matches


class CharacterControls(unittest.TestCase):
    def test_only_literal_inherited_owl_scenes(self):
        self.assertTrue(inherited(GOOD))
        for bad in (GOOD.replace("base.","rose."), GOOD.replace('Resource("1")','Resource("2")'),
                    GOOD+'script = ExtResource("1")', GOOD+'[node name="Extra" type="Node"]',
                    GOOD+"star = false"):
            self.assertFalse(inherited(bad))

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS")=="1","needs a display")
    def test_rendered_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.assertTrue(matches(capture(GOOD,out)))
            for scene,field in [(GOOD.replace("true","false"),"star"),
                                (GOOD.replace("0.6","0.3"),"palette"),
                                (GOOD+"scale = Vector2(4, 4)","scale"),
                                (GOOD+"position = Vector2(1, 0)","transform")]:
                with self.subTest(field=field):
                    result = capture(scene,out)
                    self.assertFalse(result[field])
                    self.assertFalse(matches(result))
                    if field!="transform":
                        self.assertGreater(result["drift"],0)
