#!/usr/bin/env python3
"""Assembles the OpenYAMM Guide (output/oy_guide): one site with a book per world, from the books' own builds.

    python3 tools/oy_guide/build.py          # about 5 s; books whose build is missing are left out (and named)

Each book is built by its own generator first (tools/oy_guide/README.md): output/<book>_site/data/guide.js and img/.
This script copies a book's data to <book>/data/guide.js as window.GUIDES[<book>] with its asset paths moved under
<book>/, hard-links its images to <book>/img/, and writes the shell (page.html, index.html, shell.js, shell.css, the
two book apps and data/books.js with each book's front-page card).
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "oy_guide"
WEB = Path(__file__).resolve().parent / "web"
PUBLIC = "https://jasicek.net/openyamm/"

# Tab order is the bar's order. "app" names the front end: world (tools/mm9_site/web/app.js) or maw
# (tools/maw_site/web/app.js). A book with "draft": True is built locally but left out of the public site
# (build.py --public, which deploy.sh uses) until the user publishes it.
BOOKS = [
    {"id": "mm6", "tab": "MM6", "title": "Might and Magic VI: Enroth", "brand": ["MM6", "Enroth"], "app": "world",
     "color": "#5f9fe0",
     "lead": "Enroth as OpenYAMM plays it (Standard MMMerge): quests, maps, teachers, shops, monsters."},
    {"id": "mm7", "tab": "MM7", "title": "Might and Magic VII: Antagarich", "brand": ["MM7", "Antagarich"],
     "app": "world", "color": "#d0664f",
     "lead": "Antagarich as OpenYAMM plays it (Standard MMMerge): quests with the Light and Dark paths, maps, "
             "teachers, shops, monsters."},
    {"id": "mm8", "tab": "MM8", "title": "Might and Magic VIII: Jadame", "brand": ["MM8", "Jadame"], "app": "world",
     "color": "#d9a441",
     "lead": "Jadame as OpenYAMM plays it (Standard MMMerge): quests, maps, teachers, shops, monsters."},
    {"id": "mm9", "tab": "MM9", "title": "Might and Magic IX: Chedian", "brand": ["MM9", "Chedian"], "app": "world",
     "color": "#4fb89a",
     "lead": "MM9 rebuilt on OpenYAMM's engine: quests and walkthroughs, maps, travel, teachers, shops, monsters, "
             "items."},
    {"id": "xeen", "tab": "Xeen", "title": "World of Xeen", "brand": ["Xeen", "Guide"], "app": "world",
     "color": "#a98be6",
     "lead": "MM4 and MM5 rebuilt: both sides of Xeen, the sky and the planes; quests and walkthroughs, maps, travel."},
    {"id": "hesper", "tab": "Hesper", "title": "Hesper", "brand": ["Hesper", "Guide"], "app": "world",
     "color": "#e07a9a",
     "lead": "The Kreegan hive world past the Web of Worlds: Directives and walkthroughs, two outdoor maps and "
             "fourteen dungeons, Implants, bosses, Kreegan items."},
    {"id": "maw", "tab": "MAW", "title": "MAW ruleset", "brand": ["MAW", "Guide"], "app": "maw", "color": "#cfa95e",
     "lead": "The optional MAW ruleset on every world: classes, progression modes, map levels, teachers, crafting."},
]
SEARCH_HINT = {"world": "Search NPCs, quests, items…", "maw": "Search maps, teachers, classes…"}


def book_stats(book: dict, data: dict) -> list[list]:
    """The front-page card's counts."""
    if book["app"] == "maw":
        return [[len(data.get("maps", [])), "maps"], [len(data.get("classes", [])), "class lines"],
                [len(data.get("teachers", [])), "lessons"]]
    quests = data.get("quests", [])
    points = sum(len(m.get("pois", [])) for m in data.get("maps", []))
    return [[len(quests), "quests"], [len(data.get("maps", [])), "maps"], [points, "map points"],
            [len(data.get("monsters", [])), "monsters"]]


def move_assets(value, book: str):
    """Asset paths of a book ("img/...") move under the book's folder; links to the old separate guides become links
    into this one ("https://jasicek.net/openyamm/mm9-guide/#map-x" is "#mm9/map-x")."""
    if isinstance(value, dict):
        return {k: move_assets(v, book) for k, v in value.items()}
    if isinstance(value, list):
        return [move_assets(v, book) for v in value]
    if isinstance(value, str):
        if value.startswith("img/"):
            return f"{book}/{value}"
        value = re.sub(r'((?:src|href)=")img/', rf"\g<1>{book}/img/", value)
        value = re.sub(re.escape(PUBLIC) + r"(mm9|xeen|maw)-guide/(?:#([^\"'\s]*))?",
                       lambda m: f"#{m.group(1)}/{m.group(2) or ''}", value)
    return value


def read_guide(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def link_tree(source: Path, target: Path) -> int:
    """Hard links (copies across file systems) of every file under source; returns the file count."""
    count = 0
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        dest = target / path.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(path, dest)
        except OSError:
            shutil.copy2(path, dest)
        count += 1
    return count


def wrap_page(page: str) -> str:
    """index.html for local use: the page body in a document skeleton (an artifact host adds its own to page.html)."""
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n</head>\n'
            f'<body>\n{page}</body>\n</html>\n')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--public", action="store_true",
                        help="leave out the books marked draft (deploy.sh builds the public site with this)")
    args = parser.parse_args()
    out: Path = args.out

    if out.exists():
        shutil.rmtree(out)
    (out / "data").mkdir(parents=True)

    cards, missing = [], []
    for book in BOOKS:
        if args.public and book.get("draft"):
            print(f"{book['id']}: draft, left out of the public site")
            continue
        site = ROOT / "output" / f"{book['id']}_site"
        guide = site / "data" / "guide.js"
        if not guide.exists():
            missing.append(book["id"])
            continue
        data = move_assets(read_guide(guide), book["id"])
        (out / book["id"] / "data").mkdir(parents=True)
        (out / book["id"] / "data" / "guide.js").write_text(
            f"(window.GUIDES = window.GUIDES || {{}})[{json.dumps(book['id'])}] = "
            + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        images = link_tree(site / "img", out / book["id"] / "img") if (site / "img").exists() else 0
        cards.append({**book, "searchHint": SEARCH_HINT[book["app"]], "stats": book_stats(book, data)})
        print(f"{book['id']}: {images} images")

    (out / "data" / "books.js").write_text(
        "window.OY_BOOKS = " + json.dumps(cards, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    shutil.copy2(ROOT / "tools" / "mm9_site" / "web" / "style.css", out / "style.css")
    shutil.copy2(ROOT / "tools" / "mm9_site" / "web" / "app.js", out / "world.js")
    shutil.copy2(ROOT / "tools" / "maw_site" / "web" / "app.js", out / "maw.js")
    for name in ("shell.js", "shell.css", "page.html"):
        shutil.copy2(WEB / name, out / name)
    (out / "index.html").write_text(wrap_page((WEB / "page.html").read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {out} ({len(cards)} books)" + (f"; not built yet: {', '.join(missing)}" if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
