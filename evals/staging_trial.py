"""Rehearse broken delivery and restoration using two isolated Field Survey builds."""
import argparse
import json
from pathlib import Path
import threading
import shutil
import tempfile
from http.server import ThreadingHTTPServer

from web_trial import Local, check_delivery, route, select, sync_playwright, verify


def rehearse(args, server, browser):
    previous = select(server,args.previous)
    proposed = verify(args.candidate/"manifest.json")
    a,b = previous["identity"], proposed["identity"]
    if a==b:
        raise ValueError("Supply two distinct Field Survey builds")
    context = browser.new_context(viewport={"width":960,"height":640})
    def play(label):
        folder = args.out/label
        folder.mkdir()
        page = context.new_page()
        observation = route(page,server,previous,folder,30)
        page.close()
        return observation["hud"]
    original = play("cold")
    # These exports have no persistent gameplay state. A real game needs a compatibility check.
    with tempfile.TemporaryDirectory() as tmp:
        broken = Path(tmp)/"broken"
        shutil.copytree(args.candidate,broken)
        (broken/"payload/index.pck").unlink()
        live = server.routes
        try:
            select(server,broken)
        except ValueError as exc:
            if "inventory mismatch" not in str(exc) or server.routes is not live:
                raise
            preflight = str(exc)
        else:
            raise ValueError("Incomplete package mistakenly promoted")
    page = context.new_page()
    select(server,args.candidate)
    try:
        check_delivery(page,server,proposed)
        server.routes["/trial/index.pck"] = args.previous/"payload/index.pck"
        try:
            check_delivery(page,server,proposed)
        except ValueError as exc:
            if str(exc)!="delivery mismatch: index.pck":
                raise
            detected = str(exc)
        else:
            raise ValueError("Injected stale pack was not detected")
    finally:
        restored = select(server,args.previous)
        page.close()
    if restored["identity"]!=a or play("returning")!=original:
        raise ValueError("Rollback failed")
    context.close()
    return dict(previous=a,candidate=b,preflight=preflight,detected=detected,restored=a,hud=original,
                browser=browser.version,scope="loopback, same browser profile, no player saves")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous",type=Path)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--channel",default="chrome")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    server = ThreadingHTTPServer(("127.0.0.1",0),Local)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=args.channel)
            result = rehearse(args,server,browser)
            browser.close()
            (args.out/"result.json").write_text(json.dumps(result,indent=2))
            print(json.dumps(result))
    finally:
        server.shutdown()
        server.server_close()
