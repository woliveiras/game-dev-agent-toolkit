import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VideoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name) / "video game"
        subprocess.run([ROOT / "bin/setup-game", "init", "--demo", "--path", self.game],
                       check=True, stdout=subprocess.PIPE)

    def cli(self, *args, code=0, **env):
        result = subprocess.run(["./game-dev", *args], cwd=self.game, text=True,
                                capture_output=True, env={**os.environ, **env})
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def clip(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Requires FFmpeg and FFprobe")
        path = self.game.parent / "sample clip.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc=size=160x90:rate=10:duration=2", "-c:v", "ffv1", path], check=True)
        return path

    def test_analysis(self):
        clip = self.clip()
        info = json.loads(self.cli("video", "inspect", clip))
        self.assertEqual(info["width"], 160)
        self.assertFalse(info["audio"])
        folder = self.game / self.cli("video", "analyze", clip, "--start", ".5", "--end", "1.5",
                                      "--fps", "10").strip()
        self.assertEqual(len(list(folder.glob("frame-*.png"))), 10)
        self.assertTrue((folder / "contact-sheet.png").stat().st_size)
        self.assertEqual(json.loads((folder / "source.json").read_text())["start"], .5)
        self.cli("video", "analyze", clip, "--end", "3", code=1)
        self.cli("video", "analyze", clip, "--start", "nan", code=1)
        self.cli("video", "inspect", clip, FFPROBE_BIN="missing-probe", code=2)
