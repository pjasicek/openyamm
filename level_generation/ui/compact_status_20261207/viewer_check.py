#!/usr/bin/env python3
"""Load the staged viewer and every mockup state with headless Chrome; report files the pages ask for and miss.

Serves publish/ on 127.0.0.1:8949, opens each entry of viewer_manifest.js in each value of each control (one control
at a time, the others at their first value), and screenshots the viewer for a look.
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLISH = ROOT / "publish"
OUT = ROOT / "work_viewer_check"
PORT = 8949


def chrome(url: str, shot: Path, width: int = 2560, height: int = 1440) -> None:
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={width},{height}", "--virtual-time-budget=4000",
                    f"--screenshot={shot}", url], capture_output=True, timeout=120)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    log = open(OUT / "server.log", "w")
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1",
                               "--directory", str(PUBLISH)], stdout=log, stderr=log)
    try:
        time.sleep(1)
        text = (PUBLISH / "viewer_manifest.js").read_text()
        manifest = json.loads(text[text.index("=") + 1:].rstrip().rstrip(";"))
        base = f"http://127.0.0.1:{PORT}/"
        chrome(base + "viewer.html", OUT / "viewer.png", 1800, 1100)
        for entry in manifest:
            chrome(base + "viewer.html?m=" + entry["id"], OUT / f"viewer_{entry['id']}.png", 1800, 1100)
            if not entry["page"]:
                continue
            for control in entry["controls"]:
                for value, _ in control["values"]:
                    url = f"{base}{entry['page']}?capture=1&{control['param']}={value}"
                    chrome(url, OUT / f"{entry['id']}_{control['param']}_{value}.png")
    finally:
        server.terminate()
        server.wait()
        log.close()
    missing = sorted(set(re.findall(r'"GET ([^ ]+) HTTP/1\.[01]" 404', (OUT / "server.log").read_text())))
    for path in missing:
        print("404", path)
    print(f"{len(missing)} missing files")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
