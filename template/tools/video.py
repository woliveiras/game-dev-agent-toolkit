"""Inspect a local reference or sample a short interval for review."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave
import struct

from engine import Blocked
from visual import digest, write_json
from motion import compare, measure

REPORTS = Path(".game-dev/reports/video")


def media(tool, *args):
    key = tool.upper() + "_BIN"
    binary = shutil.which(os.environ.get(key, tool))
    if not binary:
        raise Blocked(f"Install {tool} or set {key}.")
    result = subprocess.run([binary, "-v", "error", *args], capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace")[:500] or f"{tool} failed")
    return result.stdout


def inspect(path):
    if not path.is_file():
        raise ValueError(f"Missing local video: {path}")
    raw = json.loads(media("ffprobe", "-protocol_whitelist", "file", "-show_streams",
                           "-show_format", "-of", "json", path.resolve()))
    stream = next((s for s in raw["streams"] if s["codec_type"] == "video"
                   and not s.get("disposition", {}).get("attached_pic")), None)
    if not stream:
        raise ValueError("No video track.")
    sha = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(chunk)
    duration = stream.get("duration", raw["format"].get("duration"))
    return dict(file=path.name, sha256=sha.hexdigest(), stream=stream["index"],
                width=stream["width"], height=stream["height"], codec=stream["codec_name"],
                average_fps=stream["avg_frame_rate"], duration=float(duration) if duration else None,
                audio=any(s["codec_type"] == "audio" for s in raw["streams"]))


def new_report(prefix):
    REPORTS.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(dir=REPORTS.resolve(), prefix=prefix)).relative_to(Path.cwd())


def analyze(args, info):
    end = args.end if args.end is not None else info["duration"]
    if end is None or not 0 <= args.start < end or (info["duration"] and end > info["duration"]):
        raise ValueError("Select 0 <= start < end within the clip. Supply --end for unknown duration.")
    count = math.ceil((end - args.start) * args.fps - 1e-8)
    if not 1 <= args.fps <= 120 or not 1 <= count <= 720:
        raise ValueError("Select 1–120 fps and 1–720 samples.")
    if args.audio and (not info["audio"] or count < 2):
        raise ValueError("Audio analysis requires an audio track and at least two video samples.")
    folder = new_report("analysis-")
    pattern = folder / "frame-%04d.png"
    media("ffmpeg", "-nostdin", "-protocol_whitelist", "file", "-ss", str(args.start),
          "-i", args.video.resolve(), "-map", f"0:{info['stream']}", "-vf",
          f"fps={args.fps}:start_time=0,scale=640:360:force_original_aspect_ratio=decrease",
          "-frames:v", str(count), pattern)
    actual = len(list(folder.glob("frame-*.png")))
    if actual != count:
        raise ValueError(f"Decoded {actual}/{count} samples. Shorten the requested interval.")
    step = math.ceil(count / 12)
    media("ffmpeg", "-nostdin", "-i", pattern, "-vf",
          f"select='not(mod(n,{step}))',scale=240:-1,tile=4x3", "-frames:v", "1",
          folder / "contact-sheet.png")
    info.update(start=args.start, end=end, fps=args.fps, samples=count,
                frame_hashes=[digest(p) for p in sorted(folder.glob("frame-*.png"))],
                sheet_seconds=[args.start + i / args.fps for i in range(0, count, step)])
    write_json(folder / "source.json", info)
    if args.audio:
        analyze_audio(args, folder, end)
    print(folder)


def analyze_audio(args, folder, end):
    audio = folder / "audio.wav"
    media("ffmpeg", "-nostdin", "-protocol_whitelist", "file", "-ss", str(args.start),
          "-i", args.video.resolve(), "-map", "0:a:0", "-t", str(end - args.start),
          "-af", "aresample=16000:async=1:first_pts=0", "-ac", "1", "-c:a", "pcm_s16le", audio)
    levels = []
    with wave.open(str(audio), "rb") as wav:
        while block := wav.readframes(160):
            samples = struct.unpack(f"<{len(block)//2}h", block)
            levels.append(math.sqrt(sum(x*x for x in samples) / len(samples)) / 32768)
    onset = next((i * 10 for i, level in enumerate(levels) if level >= .01), None)
    index = measure(folder, media, {}, None)["onset_frame_index"]
    visual = None if index is None else index * 1000 / args.fps
    write_json(folder / "audio.json", dict(rms_10ms=levels, audio_onset_ms=onset,
               visual_onset_ms=visual, audio_sha256=digest(audio),
               audio_minus_visual_ms=None if None in (onset, visual) else onset - visual))


def main(argv):
    parser = argparse.ArgumentParser(prog="./game-dev video", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("inspect", "analyze"):
        command = commands.add_parser(name)
        command.add_argument("video", type=Path)
    command.add_argument("--start", type=float, default=0, help="First second, inclusive")
    command.add_argument("--end", type=float, help="Last second, exclusive")
    command.add_argument("--fps", type=int, default=12, help="Uniform sampling rate (default 12)")
    command.add_argument("--audio", action="store_true", help="Extract mono audio and estimate onset")
    comparison = commands.add_parser("compare", help="Compare analysis or sequence directories")
    comparison.add_argument("--reference", type=Path, required=True)
    comparison.add_argument("--candidate", type=Path, required=True)
    comparison.add_argument("--max-onset-ms", type=float)
    comparison.add_argument("--max-activity-mae", type=float)
    comparison.add_argument("--track", action="append", default=[], metavar="NAME=RRGGBB")
    comparison.add_argument("--region", nargs=4, type=float, metavar=("X", "Y", "WIDTH", "HEIGHT"),
                            help="Crop both inputs using fractions of frame dimensions")
    comparison.add_argument("--anchor", metavar="RRGGBB", help="Stationary world marker")
    args = parser.parse_args(argv)
    try:
        if args.action == "compare":
            if args.max_onset_ms is not None and not 0 <= args.max_onset_ms < math.inf:
                raise ValueError("Use a finite nonnegative onset tolerance.")
            if args.max_activity_mae is not None and not 0 <= args.max_activity_mae <= 1:
                raise ValueError("Use an activity tolerance between 0 and 1.")
            report = compare(args, media)
            folder = new_report("comparison-")
            write_json(folder / "comparison.json", report)
            print(folder)
            return 0 if all(report["checks"].values()) else 1
        info = inspect(args.video)
        if args.action == "inspect":
            print(json.dumps(info, indent=2))
        else:
            analyze(args, info)
        return 0
    except Blocked as error:
        print("BLOCKED:", error, file=sys.stderr)
        return 2
    except (ValueError, KeyError, OSError, subprocess.TimeoutExpired, OverflowError) as error:
        print("FAIL:", error, file=sys.stderr)
        return 1
