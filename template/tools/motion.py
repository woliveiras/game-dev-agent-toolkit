"""Measure changes in uniformly sampled frames without a model or engine."""
import json
import math

from visual import digest

WIDTH, HEIGHT = 160, 90


def read_frames(folder, media, region):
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
    crop = ""
    if region:
        x, y, w, h = region
        if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < h <= 1
                and x + w <= 1 and y + h <= 1):
            raise ValueError("Region must fit inside the unit frame.")
        crop = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    raw = media("ffmpeg", "-nostdin", "-f", "image2", "-start_number", "1",
                "-i", folder / "frame-%04d.png", "-vf", f"{crop}scale={WIDTH}:{HEIGHT}:flags=neighbor",
                "-frames:v", str(len(hashes)), "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
    size = WIDTH * HEIGHT * 3
    if len(raw) != size * len(hashes):
        raise ValueError("Incomplete frame sequence.")
    return fps, [raw[i:i+size] for i in range(0, len(raw), size)], digest(manifest)


def measure(folder, media, colors, anchor, region=None):
    fps, frames, sha = read_frames(folder, media, region)
    activity = []
    for previous, current in zip(frames, frames[1:]):
        changed = sum(any(abs(current[i+j] - previous[i+j]) >= 24 for j in range(3))
                      for i in range(0, len(current), 3))
        activity.append(changed / (WIDTH * HEIGHT))
    onset = next((i for i, ratio in enumerate(activity, 1) if ratio >= .001), None)
    origins = [centroid(frame, anchor) for frame in frames] if anchor else [(0, 0)] * len(frames)
    tracks = {name: track(frames, rgb, origins, fps) for name, rgb in colors.items()}
    return dict(tracks=tracks, anchor_points=origins if anchor else None, manifest_sha256=sha, fps=fps, activity=activity, onset_frame_index=onset)


def compare(args, media):
    colors = {}
    for spec in args.track:
        name, _, value = spec.partition("=")
        if not name or name in colors:
            raise ValueError("Use unique --track NAME=RRGGBB labels.")
        colors[name] = color(value)
    anchor = color(args.anchor) if args.anchor else None
    reference, candidate = [measure(path, media, colors, anchor, args.region)
                            for path in (args.reference, args.candidate)]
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
    rmse = {name: trajectory_error(reference["tracks"][name], candidate["tracks"][name])
            for name in colors}
    return dict(region=args.region, trajectory_rmse=rmse, markers=args.track, anchor=args.anchor,
                reference=reference, candidate=candidate, activity_mae=error, onset_delta_ms=delta,
                max_onset_ms=args.max_onset_ms, max_activity_mae=args.max_activity_mae, checks=checks)


def color(value):
    rgb = bytes.fromhex(value)
    if len(rgb) != 3:
        raise ValueError("Choose a six-digit RGB color.")
    return rgb


def centroid(frame, rgb):
    x = y = count = 0
    for i in range(0, len(frame), 3):
        if (abs(frame[i] - rgb[0]) <= 20 and abs(frame[i+1] - rgb[1]) <= 20
                and abs(frame[i+2] - rgb[2]) <= 20):
            x += i // 3 % WIDTH
            y += i // 3 // WIDTH
            count += 1
    if not count:
        return None
    return [(x / count + .5) / WIDTH, (y / count + .5) / HEIGHT]


def track(frames, rgb, origins, fps):
    points = []
    for frame, origin in zip(frames, origins):
        point = centroid(frame, rgb)
        points.append([point[0] - origin[0], point[1] - origin[1]] if point and origin else None)
    speeds = [math.dist(a, b) * fps if a and b else None for a, b in zip(points, points[1:])]
    valid = [s for s in speeds if s is not None]
    return dict(points=points, speeds=speeds, mean_speed=sum(valid) / len(valid) if valid else None)


def trajectory_error(a, b):
    errors = [math.dist(x, y)**2 for x, y in zip(a["points"], b["points"]) if x and y]
    return math.sqrt(sum(errors) / len(errors)) if errors else None
