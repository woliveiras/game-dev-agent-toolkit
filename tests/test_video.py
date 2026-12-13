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

    def test_sequence_limits(self):
        self.cli("capture-sequence", "--case", "unknown", code=1)
        self.cli("capture-sequence", "--case", "courier-move", "--duration", "0", code=1)
        self.assertIn("BLOCKED", self.cli_blocked())

    def cli_blocked(self):
        result = subprocess.run(["./game-dev", "capture-sequence", "--case", "courier-move"],
                                cwd=self.game, capture_output=True, text=True,
                                env={**os.environ, "GAME_DEV_NO_DISPLAY": "1"})
        self.assertEqual(result.returncode, 2)
        return result.stderr

    @unittest.skipUnless(os.getenv("GAME_DEV_TEST_GRAPHICS"), "Needs a graphical display")
    def test_moving_sequence(self):
        folder = self.game / self.cli("capture-sequence", "--case", "courier-move",
                                      "--duration", "1", "--fps", "12").strip()
        frames = list(folder.glob("frame-*.png"))
        self.assertEqual(len(frames), 12)
        self.assertGreater(len({p.read_bytes() for p in frames}), 1)
        self.assertEqual(json.loads((folder / "sequence.json").read_text())["fps"], 12)

    def transition(self, index):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Requires FFmpeg and FFprobe")
        path = self.game.parent / f"flash-{index}.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "color=black:s=160x90:r=10:d=1", "-vf",
                        f"drawbox=color=white:t=fill:enable='gte(n,{index})'", "-c:v", "ffv1", path], check=True)
        return self.cli("video", "analyze", path, "--fps", "10").strip()

    def test_comparison(self):
        a, b = self.transition(2), self.transition(5)
        args = ("video", "compare", "--reference", a, "--candidate", b)
        report = self.game / self.cli(*args).strip()
        result = json.loads((report / "comparison.json").read_text())
        self.assertAlmostEqual(result["onset_delta_ms"], 300)
        self.assertAlmostEqual(result["activity_mae"], 2/9)
        self.cli(*args, "--max-onset-ms", "250", code=1)
        self.cli(*args, "--max-onset-ms", "300")
        (self.game / a / "frame-0001.png").write_bytes(b"edited")
        self.cli(*args, code=1)

    def test_motion_relative_to_anchor(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Requires FFmpeg and FFprobe")
        path = self.game.parent / "motion.mkv"
        frames = bytearray()
        for i in range(10):
            frame = bytearray(160 * 90 * 3)
            for x, color in [(20 + i, b"\xff\x00\x00"), (60 + 3*i, b"\x00\xff\x00")]:
                offset = 3 * (160 * 30 + x)
                frame[offset:offset+12] = color * 4
            frames.extend(frame)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", "160x90", "-r", "10", "-i", "-", "-c:v", "ffv1", path],
                       input=frames, check=True)
        a = self.cli("video", "analyze", path, "--fps", "10").strip()
        folder = self.game / self.cli("video", "compare", "--reference", a, "--candidate", a,
                                      "--track", "actor=00ff00", "--track", "lost=0000ff",
                                      "--anchor", "ff0000").strip()
        data = json.loads((folder / "comparison.json").read_text())
        self.assertAlmostEqual(data["reference"]["tracks"]["actor"]["mean_speed"], 20 / 160)
        self.assertIsNone(data["reference"]["tracks"]["lost"]["mean_speed"])
        self.assertEqual(data["trajectory_rmse"]["actor"], 0)

    def test_audio_sync(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Requires FFmpeg and FFprobe")
        path = self.game.parent / "sound.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=160x90:r=10:d=2",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                        "-af", "adelay=1000:all=1", "-vf", "drawbox=color=white:t=fill:enable='gte(n,8)'",
                        "-c:a", "pcm_s16le", "-c:v", "ffv1", path], check=True)
        a = self.game / self.cli("video", "analyze", path, "--start", ".5", "--end", "1.5",
                                 "--fps", "10", "--audio").strip()
        info = json.loads((a / "audio.json").read_text())
        self.assertAlmostEqual(info["audio_onset_ms"], 500, delta=10)
        self.assertAlmostEqual(info["audio_minus_visual_ms"], 200, delta=10)
        self.assertTrue((a / "audio.wav").is_file())
        self.cli("video", "analyze", self.clip(), "--audio", code=1)

    def test_region_ignores_earlier_toolbar_change(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("Requires FFmpeg and FFprobe")
        path = self.game.parent / "toolbar.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=160x90:r=10:d=1",
                        "-vf", "drawbox=h=20:color=white:t=fill:enable='gte(n,1)',"
                        "drawbox=y=60:h=20:color=white:t=fill:enable='gte(n,6)'",
                        "-c:v", "ffv1", path], check=True)
        a = self.cli("video", "analyze", path, "--fps", "10").strip()
        args = ("video", "compare", "--reference", a, "--candidate", a, "--region")
        folder = self.game / self.cli(*args, "0", ".5", "1", ".5").strip()
        report = json.loads((folder / "comparison.json").read_text())
        self.assertEqual(report["reference"]["onset_frame_index"], 6)
        self.cli(*args, ".9", "0", ".5", "1", code=1)
