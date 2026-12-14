import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"template/tools"))


class Candidate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root/"export"
        self.source.mkdir()
        for name in ("index.html","index.pck","index.js","index.wasm"):
            (self.source/name).write_text(name)
        self.dest = self.root/"build"

    def test_inventory(self):
        import candidate
        manifest = candidate.retain(self.source,self.dest,self.root/"game",{"entry":"index.html"})
        identity = candidate.verify(manifest)["identity"]
        with self.assertRaises(ValueError):
            candidate.verify(manifest, "0"*64)
        with self.assertRaises(ValueError):
            candidate.retain(self.source,self.dest,self.root/"game",{})
        loader = self.dest/"payload/index.js"
        loader.write_text("changed")
        with self.assertRaises(ValueError):
            candidate.verify(manifest, identity)
        loader.unlink()
        with self.assertRaises(ValueError):
            candidate.verify(manifest)
        loader.symlink_to(self.source/"index.js")
        with self.assertRaises(ValueError):
            candidate.verify(manifest)
        loader.unlink()
        loader.write_text("index.js")
        (loader.parent/"extra").touch()
        with self.assertRaises(ValueError):
            candidate.verify(manifest)

    def test_refuse_redirects_and_project_output(self):
        import candidate
        link = self.root/"redirect"
        link.symlink_to(self.source)
        for dest in [link,link/"build",self.source/"inside"]:
            with self.assertRaises(ValueError):
                candidate.retain(self.source,dest,self.source,{"entry":"index.html"})
        self.assertFalse((link/"build").exists())

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_EXPORT")=="1","needs export templates")
    def test_installed(self):
        game = self.root/"game"
        subprocess.run([ROOT/"bin/setup-game","init","--demo","--path",game],check=True,capture_output=True)
        for args in [["candidate","--output",self.dest,"--revision","test-1","--game-version","1"],
                     ["verify-candidate","--manifest",self.dest/"manifest.json"]]:
            p = subprocess.run([game/"game-dev", *args],capture_output=True,text=True,timeout=120)
            self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        self.assertTrue((self.dest/"payload/index.html").is_file())
