"""Rehearse adoption and play the retained Web export on loopback."""
import argparse
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading

from adoption import ROOT, existing
from cases import godot_binary
from web_trial import Local, check_delivery, select, sync_playwright


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def build(parent, out):
    game = existing(parent)

    def check(label, *cmd, expected=0, reason=""):
        result = subprocess.run(cmd, cwd=game, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=120)
        (out / (label + ".log")).write_text(result.stdout)
        if result.returncode != expected or reason not in result.stdout:
            raise RuntimeError(f"{label} exited {result.returncode}: {result.stdout[-700:]}")
        print(label, result.returncode, flush=True)

    def unchanged(before, after):
        if before != after:
            raise RuntimeError("Unexpected change to game files")

    setup = ROOT / "bin/setup-game"
    init = (setup, "init", "--existing", "--agent", "codex")
    collision = game / "game-dev"
    collision.write_text("owner launcher")
    conflicted = snapshot(parent)
    check("conflict", *init, expected=1, reason="game-dev: existing file differs")
    unchanged(conflicted, snapshot(parent))
    collision.unlink()
    before = snapshot(parent)
    check("preview", *init, "--dry-run")
    unchanged(before, snapshot(parent))
    check("apply", *init)
    installed = snapshot(parent)
    unchanged(before, {k: installed[k] for k in before})
    check("doctor", setup, "agents", "doctor")
    check("repeat", setup, "update")
    unchanged(installed, snapshot(parent))
    policy = game / "tools/validation.json"
    baseline = policy.read_text()
    policy.write_text(baseline + "\n")
    check("local-edit", setup, "update")
    unchanged(baseline + "\n", policy.read_text())
    settings = json.loads(baseline)
    settings.update(production_roots=["src", "art"], asset_roots=["art"])
    policy.write_text(json.dumps(settings))
    check("cold", "./game-dev", "health")
    check("warm", "./game-dev", "health")
    check("unregistered", "./game-dev", "test", "--require-tests", "integration",
          expected=2, reason="Required suite tests/integration.gd")
    test = game / "tests/legacy.gd"
    original = test.read_text()
    legacy = (godot_binary(), "--headless", "--path", ".", "--script", "tests/legacy.gd")
    check("legacy", *legacy, reason="LAMP 1")
    test.write_text(original.replace("== 1", "== 2"))
    check("broken-legacy", *legacy, expected=1, reason="LAMP 1")
    test.write_text(original)
    check("missing-preset", "./game-dev", "production", expected=2, reason="missing")
    web = ("--preset", "Trial Web", "--export-filename", "index.html")
    check("leak", "./game-dev", "production", *web, expected=1, reason="Development content shipped:")
    preset = game / "export_presets.cfg"
    preset.write_text(preset.read_text().replace('exclude_filter="tests/*', 'exclude_filter="playgrounds/*,tools/*,tests/*'))
    asset = game / "art/title.tres"
    saved = asset.read_bytes()
    asset.unlink()
    check("missing-art", "./game-dev", "production", *web, expected=1, reason="title.tres")
    asset.write_bytes(saved)
    check("retain", "./game-dev", "candidate", *web, "--output", out / "package",
          "--revision", "adoption-trial", "--game-version", "0.1.0")


def play(out, channel):
    with ThreadingHTTPServer(("127.0.0.1", 0), Local) as server, sync_playwright() as pw:
        manifest = select(server, out / "package")
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            browser = pw.chromium.launch(channel=channel)
            page = browser.new_page()
            messages = []
            page.on("console", lambda msg: messages.append(msg.text))
            check_delivery(page, server, manifest)
            page.goto(f"http://127.0.0.1:{server.server_port}/trial/index.html")
            page.wait_for_function("!document.querySelector('#status') || document.querySelector('#status').style.display === 'none'")
            page.locator("canvas").first.focus()
            page.evaluate("() => new Promise(resolve => { let n = 0; function tick() {"
                          "if (++n === 90) resolve(); else requestAnimationFrame(tick) } tick() })")
            before = page.screenshot(path=out / "before.png")
            with page.expect_console_message(predicate=lambda msg: msg.text == "LAMP 1"):
                page.keyboard.press("Space")
            page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
            after = page.screenshot(path=out / "after.png")
            if before == after or [m for m in messages if "LAMP " in m] != ["LAMP 1"]:
                raise RuntimeError(str(messages[-8:]))
            print(browser.version, manifest["identity"], "Space -> LAMP 1")
            browser.close()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--channel", default="chrome")
    args = parser.parse_args()
    directory = args.out.resolve()
    directory.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp), directory)
    play(directory, args.channel)
