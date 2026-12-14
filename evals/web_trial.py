"""Run retained Field Survey exports in isolated Chromium on loopback."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import mimetypes
from pathlib import Path
import platform
import sys
import threading
from urllib.parse import urlsplit
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"template/tools"))
from candidate import verify


class Local(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if path not in self.server.routes:
            self.send_error(404)
            return
        source = self.server.routes[path]
        data = source.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",mimetypes.guess_type(str(source))[0] or "application/octet-stream")
        self.send_header("Cache-Control","no-cache")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def select(server, folder):
    manifest = verify(folder/"manifest.json")
    if manifest["target"] != "Web" or manifest["entry"] != "index.html":
        raise ValueError("Field Survey Web export required")
    server.routes = {"/trial/"+row["name"]: folder/"payload"/row["name"] for row in manifest["files"]}
    return manifest


def hud(page, path):
    raw = page.screenshot(path=path)
    return Image.open(io.BytesIO(raw)).convert("RGB").crop((0,580,480,640))


def route(page, server, manifest, folder, sample):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    url = f"http://127.0.0.1:{server.server_port}/trial/"
    page.goto(url+"index.html")
    page.wait_for_function("document.querySelector('#status')?.style.display === 'none' || !document.querySelector('#status')",timeout=45000)
    page.locator("canvas").first.focus()
    page.evaluate("""() => new Promise(resolve => {
        let n=0; function step(){ if (++n===120) resolve(); else requestAnimationFrame(step) }
        requestAnimationFrame(step) })""")
    before = hud(page,folder/"before.png")
    page.keyboard.press("Enter")
    page.wait_for_function("document.hasFocus()")
    measurements = page.evaluate("""n => new Promise(resolve => {
        const frames=[], memory=[];
        let last, lost=false;
        function step(t){
            if (document.hidden || !document.hasFocus()) lost=true;
            if (last!==undefined) frames.push(t-last);
            if (performance.memory && frames.length%30===0) memory.push(performance.memory.usedJSHeapSize);
            last=t;
            if (frames.length<n) requestAnimationFrame(step);
            else resolve({frames_ms:frames,memory_bytes:memory,lost});
        } requestAnimationFrame(step)
    })""", sample)
    after = hud(page,folder/"after.png")
    if measurements["lost"] or not ImageChops.difference(before,after).getbbox() or errors:
        raise ValueError(f"Unconfirmed HUD response, lost focus or engine error: {errors[:2]}")
    check_delivery(page,server,manifest)
    measurements["hud"] = [hashlib.sha256(crop.tobytes()).hexdigest() for crop in [before,after]]
    return measurements


def check_delivery(page, server, manifest):
    url = f"http://127.0.0.1:{server.server_port}/trial/"
    for row in manifest["files"]:
        response = page.request.get(url+row["name"])
        if (response.status != 200 or hashlib.sha256(response.body()).hexdigest()!=row["sha256"]
                or response.headers["content-type"].split(";")[0] != (mimetypes.guess_type(row["name"])[0] or "application/octet-stream")):
            raise ValueError("delivery mismatch: "+row["name"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builds", nargs="+",type=Path)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--frames",type=int,default=600)
    parser.add_argument("--runs",type=int,default=3)
    parser.add_argument("--channel",default="chrome")
    parser.add_argument("--hardware",required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    server = ThreadingHTTPServer(("127.0.0.1",0),Local)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=args.channel,args=["--enable-precise-memory-info"])
            for index in range(args.runs):
                for build in (args.builds if index%2==0 else reversed(args.builds)):
                    folder = args.out/(build.name+"-"+str(index))
                    folder.mkdir()
                    manifest = select(server,build)
                    page = browser.new_page(viewport={"width":960,"height":640})
                    result = route(page,server,manifest,folder,args.frames)
                    page.close()
                    result.update(identity=manifest["identity"], target=[args.hardware,platform.platform(),browser.version,
                        manifest["godot"],"Chromium headless 960x640","JS heap bytes"], scenario="Field Survey seed 42 Enter",
                        warmup=120, run=index)
                    (folder/"sample.json").write_text(json.dumps(result))
                    print(folder.name, len(result["frames_ms"]),flush=True)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
