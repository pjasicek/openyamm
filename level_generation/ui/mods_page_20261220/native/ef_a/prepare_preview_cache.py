"""Fills a mods folder's registry cache (<mods>/.registry) for the EF-A tour, offline and without pictures: the signed
live index of tests/fixtures/mod_registry/live (verified again by the game) and the comments of the Browse comments
tour. The cards show no preview; the tour is about the install preview's text.

Usage: python3 prepare_preview_cache.py <mods folder>
"""

import pathlib
import shutil
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
NATIVE = pathlib.Path(__file__).resolve().parents[1]


def main():
    cache = pathlib.Path(sys.argv[1]) / ".registry"
    (cache / "images").mkdir(parents=True, exist_ok=True)
    live = REPO / "tests" / "fixtures" / "mod_registry" / "live"
    shutil.copyfile(live / "index.json", cache / "index.json")
    shutil.copyfile(live / "index.json.sig", cache / "index.json.sig")
    shutil.copyfile(NATIVE / "browse_comments_demo.json", cache / "comments.json")
    print(cache)


if __name__ == "__main__":
    main()
