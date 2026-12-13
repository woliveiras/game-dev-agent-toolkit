"""Measure changes in uniformly sampled frames without a model or engine."""
import json

from visual import digest

WIDTH, HEIGHT = 160, 90


def read_frames(folder, media):
    manifest = folder / "sequence.json"
    if not manifest.exists():
        manifest = folder / "source.json"
    data = json.loads(manifest.read_text())
    hashes = data.get("frame_hashes", data.get("sha256"))
    fps = data["fps"]
    if not isinstance(hashes, list) or not 2 <= len(hashes) <= 720 or not 1 <= fps <= 120:
        raise ValueError("Need a completed analysis or sequence with at least two frames.")
    for i, expected in enumerate(hashes, 1):
        if digest(folder / f"frame-{i:04d}.png") != expected:
            raise ValueError(f"Frame {i} changed since capture. Generate fresh evidence.")
    raw = media("ffmpeg", "-nostdin", "-f", "image2", "-start_number", "1",
                "-i", folder / "frame-%04d.png", "-vf", f"scale={WIDTH}:{HEIGHT}:flags=neighbor",
                "-frames:v", str(len(hashes)), "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
    size = WIDTH * HEIGHT * 3
    if len(raw) != size * len(hashes):
        raise ValueError("Incomplete frame sequence.")
    return fps, [raw[i:i+size] for i in range(0, len(raw), size)], digest(manifest)


def measure(folder, media):
    fps, frames, sha = read_frames(folder, media)
    activity = []
    for previous, current in zip(frames, frames[1:]):
        changed = sum(any(abs(current[i+j] - previous[i+j]) >= 24 for j in range(3))
                      for i in range(0, len(current), 3))
        activity.append(changed / (WIDTH * HEIGHT))
    onset = next((i for i, ratio in enumerate(activity, 1) if ratio >= .001), None)
    return dict(manifest_sha256=sha, fps=fps, activity=activity, onset_frame_index=onset)


def compare(args, media):
    reference, candidate = [measure(path, media) for path in (args.reference, args.candidate)]
    a, b = reference["activity"], candidate["activity"]
    if reference["fps"] != candidate["fps"] or len(a) != len(b):
        raise ValueError("Align both windows with equal sample rates and frame counts.")
    error = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
    start, stop = reference["onset_frame_index"], candidate["onset_frame_index"]
    delta = None if None in (start, stop) else (stop - start) * 1000 / reference["fps"]
    checks = {}
    if args.max_onset_ms is not None:
        checks["onset"] = delta is not None and abs(delta) <= args.max_onset_ms
    if args.max_activity_mae is not None:
        checks["activity"] = error <= args.max_activity_mae
    return dict(reference=reference, candidate=candidate, activity_mae=error, onset_delta_ms=delta,
                max_onset_ms=args.max_onset_ms, max_activity_mae=args.max_activity_mae, checks=checks)
