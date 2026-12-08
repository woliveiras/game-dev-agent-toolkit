"""Godot discovery and bounded subprocesses shared by the quality gates."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


class Blocked(Exception):
    """The host cannot perform the requested check."""


class EngineError(Exception):
    """The engine ran but the requested operation failed."""


def executable():
    configured = os.environ.get("GODOT_BIN")
    candidates = [configured] if configured else ["godot", "godot4", "/Applications/Godot.app/Contents/MacOS/Godot"]
    for candidate in candidates:
        found = shutil.which(candidate)
        if found:
            return found
    raise Blocked("Godot editor unavailable. Set GODOT_BIN to your editor executable.")


def result_marker(out, marker):
    matched = [line[len(marker) + 1:] for line in out.splitlines() if line.startswith(marker + " ")]
    if not matched:
        raise EngineError(f"The engine did not finish the {marker} check.")
    return json.loads(matched[-1])


def call(binary, arguments, root, log, timeout):
    try:
        proc = subprocess.run([binary, *arguments], cwd=root, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=timeout, check=False)
        output = proc.stdout.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired as exc:
        log.write_bytes(exc.stdout or b"")
        raise EngineError(f"{log.stem} exceeded the {timeout}s timeout.") from exc
    log.write_text(output, encoding="utf-8")
    if proc.returncode or re.search(r"^\s*(?:SCRIPT ERROR|ERROR):", output, re.MULTILINE):
        lines = [s.strip() for s in output.splitlines() if re.search(r"error|failed|missing", s, re.I)]
        failure = EngineError(f"{log.stem} failed ({proc.returncode}): " + " / ".join(lines[:3]))
        if re.search(r"^\s*(?:SCRIPT ERROR|ERROR:.*res://)", output, re.MULTILINE):
            raise failure
        unavailable_data = r"(?:could not create|cannot (?:save|create)|failed to open|error attempting to create)[^\n]*(?:app_userdata/|editor_settings[^/\n]*\.tres|user://logs/)"
        if re.search(unavailable_data, output, re.I):
            raise Blocked("Godot cannot write its user data or editor settings in this environment.")
        if re.search(r"no (?:display|rendering device)|cannot (?:open|connect to) (?:a |the )?(?:display|window server)|couldn't connect to wayland display|unable to initialize the video driver|display server.*(?:unavailable|failed)|unable to open.*display", output, re.I):
            raise Blocked(f"No working graphical display for {log.stem}.")
        if log.stem == "export-release" and re.search(r"(?:no|missing|not found|cannot find|could not find|does not exist).*?(?:export template|sdk)|(?:export template|sdk).*?(?:missing|not found|does not exist)", output, re.I):
            raise Blocked("Matching export templates or target SDK are unavailable.")
        raise failure
    return output
