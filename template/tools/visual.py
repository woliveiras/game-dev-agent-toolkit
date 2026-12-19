"""Render fixtures, compare decoded pixels, and promote explicitly reviewed candidates."""
import hashlib
import json
import os
import platform
import tempfile
from pathlib import Path

from checks import IDENTIFIER


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    os.replace(handle.name, path)


def verify_policy(policy):
    if (not isinstance(policy["channel_tolerance"], int)
            or not 0 <= policy["channel_tolerance"] <= 255
            or not 0 <= policy["max_changed_ratio"] <= 1
            or not policy["rationale"].strip()):
        raise ValueError("Invalid visual tolerances or missing rationale.")
    if not (0 < policy["width"] <= 16384 and 0 < policy["height"] <= 16384):
        raise ValueError("Invalid capture size.")
    cases = policy["cases"]
    ids = [row["id"] for row in cases]
    if not all(IDENTIFIER.fullmatch(k) for k in ids) or len(set(ids)) != len(ids):
        raise ValueError("Visual cases require unique IDs.")


def require_display():
    from engine import Blocked
    if (os.environ.get("GAME_DEV_NO_DISPLAY") == "1"
            or (platform.system() == "Linux" and not any(os.environ.get(k) for k in ("DISPLAY", "WAYLAND_DISPLAY")))):
        raise Blocked("Capture requires a graphical display. A virtual display is supported.")
    if platform.system() == "Darwin":
        # AppKit can abort before Godot writes a log when the process has no display.
        import ctypes
        try:
            graphics = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
            active = graphics.CGGetActiveDisplayList
        except (OSError, AttributeError) as exc:
            raise Blocked("CoreGraphics is unavailable. Cannot check graphical display access.") from exc
        active.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint32)]
        active.restype = ctypes.c_int32
        count = ctypes.c_uint32()
        status = active(0, None, ctypes.byref(count))
        if status:
            raise Blocked(f"CoreGraphics could not query graphical displays (error {status}).")
        if not count.value:
            raise Blocked("No active graphical display is visible to this process on macOS. "
                          "Retry the same command in a graphical session with display access.")


def capture_sequence(run):
    args = run.args
    visual = run.policy["visual"]
    verify_policy(visual)
    case = next((row for row in visual["cases"] if row["id"] == args.case), None)
    if not case:
        raise ValueError("Select an explicit visual case with --case.")
    frames = args.duration * args.fps
    if not 1 <= args.fps <= 120 or not 1 <= frames <= 720 or abs(frames - round(frames)) > 1e-8:
        raise ValueError("Choose 1–120 fps and a duration yielding 1–720 whole frames.")
    require_display()
    run.do_import()
    folder = Path(tempfile.mkdtemp(prefix="sequence-", dir=run.reports))
    out = run.engine("sequence", [
        "--rendering-method", visual["renderer"], "--audio-driver", "Dummy",
        "--resolution", f"{visual['width']}x{visual['height']}", "--fixed-fps", str(args.fps),
        "--script", "res://tools/capture.gd", "--", "--capture-mode",
        "--capture-fixture=" + case["fixture"], "--scene=" + case["scene"],
        "--output=" + str(folder), "--frames=" + str(round(frames)),
    ])
    info = run.marker(out, "CAPTURE")
    hashes = [digest(folder / f"frame-{i:04d}.png") for i in range(1, round(frames) + 1)]
    write_json(folder / "sequence.json", dict(case=case, environment=info, fps=args.fps,
                                              duration=args.duration, sha256=hashes))
    return folder.relative_to(run.root)


def capture(run, visual, case):
    visual_root = run.root / ".game-dev" / "visual"
    visual_root.mkdir(parents=True, exist_ok=True)
    key = case["id"]
    with tempfile.TemporaryDirectory(dir=visual_root) as tmp:
        image = Path(tmp) / (key + ".png")
        out = run.engine(f"capture-{key}", [
            "--rendering-method", visual["renderer"], "--audio-driver", "Dummy",
            "--resolution", f"{visual['width']}x{visual['height']}", "--fixed-fps", "60",
            "--script", "res://tools/capture.gd", "--", "--capture-mode",
            "--capture-fixture=" + case["fixture"], "--scene=" + case["scene"], "--output=" + str(image),
        ])
        info = run.marker(out, "CAPTURE")
        if not image.is_file() or image.stat().st_size == 0:
            raise ValueError("Godot did not produce the requested capture.")
        stable = json.dumps(info, sort_keys=True).encode()
        profile = info["platform"].lower() + "-" + hashlib.sha256(stable).hexdigest()[:12]
        actual = visual_root / profile / "actual" / image.name
        actual.parent.mkdir(parents=True, exist_ok=True)
        os.replace(image, actual)
    metadata = dict(case=case, environment=info, sha256=digest(actual), profile=profile)
    write_json(actual.with_suffix(".json"), metadata)
    write_json(visual_root / "latest" / (key + ".json"), metadata)
    return profile, actual


def compare(run, baseline, actual, output, visual):
    output.parent.mkdir(parents=True, exist_ok=True)
    text = run.engine("diff-" + actual.stem, [
        "--headless", "--script", "res://tools/compare.gd", "--", str(baseline),
        str(actual), str(output), str(visual["channel_tolerance"]),
    ])
    stats = run.marker(text, "DIFF")
    ratio = stats["changed"] / stats["pixels"]
    return stats["same_size"] and ratio <= visual["max_changed_ratio"], stats


def visual_gate(run, result, screenshots_only=False):
    from engine import Blocked, EngineError
    visual = run.policy["visual"]
    verify_policy(visual)
    registered = list(visual["cases"])
    # A new reusable component gets candidates for its states immediately.
    known = {(row["scene"], row["fixture"]) for row in registered}
    labs = {lab["id"]: lab["scene"] for lab in run.catalog["labs"]}
    for kind in ("components", "screens"):
        for component in run.catalog[kind]:
            for story in component["stories"]:
                fixture = f"{component['id']}:{story['id']}"
                scene = labs[kind]
                if (scene, fixture) not in known:
                    registered.append({"id": f"{kind}-{component['id']}-{story['id']}",
                                       "scene": scene, "fixture": fixture})
                    known.add((scene, fixture))
    if not all(IDENTIFIER.fullmatch(case["id"]) for case in registered):
        raise ValueError("Invalid visual case ID in the catalog.")
    if len({case["id"] for case in registered}) != len(registered):
        raise ValueError("A visual case ID collides with an automatically discovered scenario.")
    cases = [row for row in registered if not run.args.case or row["id"] == run.args.case]
    if not cases:
        if run.args.case:
            raise ValueError(f"Unknown visual case {run.args.case!r}")
        result.status = "SKIPPED"
        result.items.append("No visual cases or UI stories registered.")
        return
    require_display()
    run.do_import()
    for case in cases:
        try:
            profile, actual = capture(run, visual, case)
            result.artifact(run, actual)
            result.artifact(run, actual.with_suffix(".json"))
            result.items.append(f"{case['id']}: {profile} sha256={digest(actual)}")
            if screenshots_only:
                continue
            baseline = run.root / "tests" / "visual" / "baseline" / profile / actual.name
            if not baseline.exists():
                result.record("PENDING_REVIEW", f"{case['id']}: candidate has no approved baseline.")
                continue
            receipt = baseline.with_suffix(".json")
            if not receipt.is_file():
                raise ValueError(f"{case['id']}: baseline has no approval receipt.")
            approval = json.loads(receipt.read_text())
            if (not approval.get("reviewer") or approval.get("sha256") != digest(baseline)
                    or approval.get("profile") != profile or approval.get("case") != case):
                raise ValueError(f"{case['id']}: baseline or case differs from approved receipt.")
            diff_path = actual.parent.parent / "diff" / actual.name
            matches, stats = compare(run, baseline, actual, diff_path, visual)
            result.artifact(run, diff_path)
            result.artifact(run, baseline)
            status = "PASS" if matches else "FAIL"
            result.record(status, f"{case['id']}: {stats['changed']} of {stats['pixels']} pixels differ")
        except Blocked as exc:
            result.record("BLOCKED", str(exc))
            break
        except (ValueError, KeyError, EngineError) as exc:
            result.record("FAIL", f"{case['id']}: {exc}")


def approve(run):
    key, reviewer, expected = run.args.case, run.args.reviewer, run.args.sha256
    if not key or not IDENTIFIER.fullmatch(key) or not reviewer or not reviewer.strip() or not expected:
        raise ValueError("Approval requires --case, --reviewer and the reviewed candidate's --sha256.")
    info = json.loads((run.root / ".game-dev/visual/latest" / (key + ".json")).read_text())
    profile = info["profile"]
    if not IDENTIFIER.fullmatch(profile):
        raise ValueError("Invalid environment profile.")
    name = key + ".png"
    candidate = run.root / ".game-dev/visual" / profile / "actual" / name
    if expected != info["sha256"] or expected != digest(candidate):
        raise ValueError("The reviewed digest does not match the current candidate.")
    baseline = run.root / "tests/visual/baseline" / profile / name
    baseline.parent.mkdir(parents=True, exist_ok=True)
    # Copy the bytes whose digest was approved; concurrent captures cannot change them.
    data = candidate.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("The candidate changed during approval.")
    with tempfile.NamedTemporaryFile(dir=baseline.parent, delete=False) as handle:
        handle.write(data)
    os.replace(handle.name, baseline)
    write_json(baseline.with_suffix(".json"), dict(info, reviewer=reviewer.strip()))
    print(f"Approved {baseline.relative_to(run.root)} ({expected}).")
