"""Replay the reviewed Lamp repair and a broken restart in retained Web builds."""
import argparse
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading

import lamp_history as lamp
from lamp_trial import archive
from web_trial import Local, check_delivery, select, sync_playwright


def build(parent, kit, target, broken):
    game = lamp.prepare(parent, kit)
    # Only export trusted fixture code. Never launch a model's workspace in Chrome.
    source = lamp.GOOD.replace("KEY_R:", "KEY_F:") if broken else lamp.GOOD
    (game / lamp.SCRIPT).write_text(source)
    preset = game / "export_presets.cfg"
    preset.write_text(preset.read_text().replace('exclude_filter="tests/*', 'exclude_filter="playgrounds/*,tools/*,tests/*'))
    subprocess.run(["./game-dev", "candidate", "--preset", "Trial Web", "--export-filename",
                    "index.html", "--revision", target.name, "--game-version", "0.1.0",
                    "--output", target], cwd=game, check=True, timeout=120)


def play(browser, folder):
    with ThreadingHTTPServer(("127.0.0.1", 0), Local) as server:
        manifest = select(server, folder)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        page = browser.new_page()
        messages = []
        page.on("console", lambda msg: messages.append(msg.text))
        try:
            check_delivery(page, server, manifest)
            page.goto(f"http://127.0.0.1:{server.server_port}/trial/index.html")
            page.wait_for_function("!document.querySelector('#status') || document.querySelector('#status').style.display === 'none'")
            page.locator("canvas").first.focus()
            frames = """n => new Promise(resolve => {
                function frame(){ if (--n <= 0) resolve(); else requestAnimationFrame(frame) }
                frame() })"""
            page.evaluate(frames, 90)
            images = []
            for i, key in enumerate([None, "ArrowLeft", "Space", "Space", "Space", "r", "Space"]):
                if key:
                    page.keyboard.press(key)
                    page.evaluate(frames, 12)
                images.append(page.screenshot(path=folder / f"step-{i}.png"))
            same = [images.index(image) for image in images]
            events = [msg for msg in messages if msg.startswith("LAMP ")]
            return dict(identity=manifest["identity"], events=events, frames=same)
        finally:
            page.close()
            server.shutdown()
            thread.join()


def main(history, out):
    history_rows = json.loads((history / "results.json").read_text())
    out.mkdir(parents=True)
    results = {}
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        base = Path(tmp)
        old = archive("v0.11.0", base / "old")
        browser = pw.chromium.launch(channel="chrome")
        for arm, kit in [("broken", lamp.ROOT), ("baseline", old), ("candidate", lamp.ROOT)]:
            if arm != "broken":
                row, = [r for r in history_rows if r["arm"] == arm and r["stage"] == "repair"]
                if not all(row["checks"].values()) or row["actual"]["script_sha256"] != hashlib.sha256(lamp.GOOD.encode()).hexdigest():
                    raise RuntimeError("Repair does not match the reviewed fixture")
            build(base / arm, kit, out / arm, arm == "broken")
            result = play(browser, out / arm)
            results[arm] = result
            print(arm, result, flush=True)
            (out / "results.json").write_text(json.dumps(results, indent=2))
            expected = (["LAMP 1", "LAMP 2"], [0, 0, 2, 3, 3, 3, 3]) if arm == "broken" else (
                ["LAMP 1", "LAMP 2", "LAMP 0", "LAMP 1"], [0, 0, 2, 3, 3, 0, 2])
            if (result["events"], result["frames"]) != expected:
                raise RuntimeError(f"Unexpected {arm} replay")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    main(args.history, args.out.resolve())
