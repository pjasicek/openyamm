"""Fills a mods folder's registry cache (<mods>/.registry) for the offline Browse comments tour.

The index and its signature are the live ones kept in tests/fixtures/mod_registry/live (the game verifies them again);
the comments are browse_comments_demo.json; the pictures are fetched from the registry once, named as the game's cache
names them (SHA-256 of the URL).

Usage: python3 prepare_browse_cache.py <mods folder>
"""

import hashlib
import json
import pathlib
import shutil
import sys
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[4]
HERE = pathlib.Path(__file__).resolve().parent
SITE = "https://mods.jasicek.net/"


def main():
    mods = pathlib.Path(sys.argv[1])
    cache = mods / ".registry"
    (cache / "images").mkdir(parents=True, exist_ok=True)
    live = REPO / "tests" / "fixtures" / "mod_registry" / "live"
    shutil.copyfile(live / "index.json", cache / "index.json")
    shutil.copyfile(live / "index.json.sig", cache / "index.json.sig")
    shutil.copyfile(HERE / "browse_comments_demo.json", cache / "comments.json")
    index = json.loads((live / "index.json").read_text(encoding="utf-8"))
    for mod in index["mods"]:
        for picture in [mod["preview"]] + mod.get("gallery", []):
            for url in (picture["url"], picture["thumb"]):
                if not url.startswith(SITE):
                    continue
                target = cache / "images" / (hashlib.sha256(url.encode()).hexdigest() + ".png")
                if not target.exists():
                    with urllib.request.urlopen(url, timeout=60) as response:
                        target.write_bytes(response.read(8 * 1024 * 1024))
    print(cache)


if __name__ == "__main__":
    main()
