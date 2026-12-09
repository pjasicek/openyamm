#!/usr/bin/env python3
"""Build the viewer's manifest and captures, and stage a lean copy of the study for publishing.

Writes viewer_manifest.js and captures/<id>/*.jpg (JPEG copies of each mockup's previews), then copies what the
viewer and the live mockups load into publish/ (no work folders, no PNG previews).
"""

import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PUBLISH = ROOT / "publish"

STATES = [("typical", "Typical"), ("all", "All"), ("expiring", "Expiring"), ("none", "None")]
SIZES = [("2560", "2560 × 1440 · 5"), ("1600", "1600 × 900 · 1")]

ENTRIES = [
    {
        "id": "final3", "group": "Final combinations", "tag": "picked", "name": "Final 3 · Around the minimap",
        "folder": "final_3_minimap",
        "summary": "Today's skull and armour doll as two medallions high on the minimap's left rim, the commands as "
                   "studs on its right rim, gold · time · food plate above, today's star for member buffs.",
        "about": "<b>The user's pick</b> (default view): today's layered skull and armour-doll panels as two "
                 "medallions on the left rim, raised to just under the plate's left end; resistances and the Wizard "
                 "Eye inside them as today. The five commands as studs on the right rim, Final 2's gold · time · food "
                 "plate, Fly / Levitate / Water Walk left of the plate, and today's personal-buff star by each "
                 "portrait. Options: <b>Crescent</b> (A's medallion per buff, rim gems, eye jewel) and <b>Beads</b> "
                 "(C's rosary). The page checks every state for overlaps (none). See "
                 "<code>final_3_minimap/README.md</code>.",
    },
    {
        "id": "final1", "group": "Final combinations", "tag": "final", "name": "Final 1 · Medallions",
        "folder": "final_1_medallions",
        "summary": "Today's armour doll and skull as two small medallions on the minimap rim, beads on the "
                   "portraits, slim top bar (or bottom left).",
        "about": "<b>Combines</b> D's medallions and flyout, C's portrait beads (capped at three, then +N) and D's "
                 "slim or bottom-left menu bar. Keeps the approved buff art. See <code>final_1_medallions/README.md"
                 "</code>.",
    },
    {
        "id": "final2", "group": "Final combinations", "tag": "final", "name": "Final 2 · Timed tray",
        "folder": "final_2_tray",
        "summary": "Grouped slots with the time under each, left of a gold · time · food plate; beads on the "
                   "portraits; commands slim top left or as studs.",
        "about": "<b>Combines</b> E's grouped tray and ledger plate, C's portrait beads (capped at three, then +N), "
                 "and a slim command bar (A/D) or E's studs on the minimap rim. See <code>final_2_tray/README.md"
                 "</code>.",
    },
    {
        "id": "a", "group": "The five proposals", "name": "A · Around the minimap", "folder": "proposal_a",
        "summary": "Resistance gems in the minimap rim, Wizard Eye under the clock, a crescent of medallions, "
                   "slim top bar.",
        "about": "Party buffs gather round the minimap: six gems set into the rim's lower arc, the eye hanging under "
                 "the clock, up to 11 round medallions in a crescent on the left rim, movement icons by the clock. "
                 "Slim top bar (528 × 51 px instead of 894 × 78). Frees 67–77 % of today's top-left area. "
                 "Weak: small medallions, crowded with 20 buffs.",
        "controls": [("state", "State", STATES + [("hover", "Hover party"), ("hover_member", "Hover member")]),
                     ("w", "Size", SIZES)],
    },
    {
        "id": "b", "group": "The five proposals", "name": "B · Inside the party frame", "folder": "proposal_b",
        "summary": "The frame grows a compartment at each end: travel and senses left, protection right, "
                   "resistance gems on the rail.",
        "about": "The reporter's own idea. The party frame grows wings only when buffs need them; the portraits never "
                 "move. Gems sit in the right ornament's rail, personal buffs rise along the mana arc. Frees "
                 "31–51 k px² in the top left. Weak: the bottom gets busy with every buff on, and the left wing "
                 "touches the turn-based Pass button.",
        "controls": [("state", "State", STATES + [("hover", "Hover wing"), ("hoverpc", "Hover member")]),
                     ("w", "Size", SIZES), ("maw", "MAW", [("0", "Off"), ("1", "On")])],
    },
    {
        "id": "c", "group": "The five proposals", "name": "C · Rosary and astrolabe", "folder": "proposal_c",
        "summary": "Personal buffs as beads along each mana arc; party buffs as a ring of beads round the minimap.",
        "about": "Every buff hangs off its owner: up to 8 beads per member along the mana arc (then +N), party buffs "
                 "as 40 px beads in one or two rings round the minimap, resistances folded into one bead. Frees 71 % "
                 "of the buff art area. Weak: beads come close to the next portrait's HP arc, the rings get dense.",
        "controls": [("state", "State", STATES + [("hover", "Hover member"), ("hoverparty", "Hover party"),
                                                   ("before", "Today")]),
                     ("w", "Size", SIZES)],
    },
    {
        "id": "d", "group": "The five proposals", "name": "D · Medallions and menu bar", "folder": "proposal_d",
        "summary": "Armour doll and skull shrink to 90 px medallions on the minimap rim with a flyout; menu bar "
                   "top, slim or bottom left.",
        "about": "Keeps the approved layered art at 90 px, with a hover/click flyout holding both full panels and "
                 "every buff's time. The menu bar can be slim or move to the bottom left, where the turn dock and "
                 "combat log stack above it. Frees 72 % of the buff area. Weak: resistances need the flyout at "
                 "1600 × 900.",
        "controls": [("state", "State", STATES + [("hover", "Hover party"), ("hovermember", "Hover member")]),
                     ("menu", "Menu", [("top", "Top"), ("slim", "Slim"), ("bottom", "Bottom left")]),
                     ("tb", "Turn-based", [("0", "Off"), ("1", "On")]),
                     ("log", "Combat log", [("0", "Off"), ("1", "On")]),
                     ("w", "Size", SIZES)],
    },
    {
        "id": "e", "group": "The five proposals", "name": "E · Compass hub", "folder": "proposal_e",
        "summary": "No top bar: gold · time · food plate, commands as studs on the minimap rim, a grouped tray "
                   "with times.",
        "about": "Everything at the two anchors the HUD already has. Gold and food join the clock plate, the five "
                 "commands become studs on the minimap rim, party buffs form a tray grouped Travel | Wards | Battle | "
                 "Senses with the time under each slot. The top left is empty in every state. Weak: the top right is "
                 "dense, and the commands move.",
        "controls": [("state", "State", STATES + [("hover", "Hover tray"), ("hovermember", "Hover member"),
                                                   ("shared", "Shared buff")]),
                     ("w", "Size", SIZES)],
    },
    {
        "id": "today", "group": "Reference", "name": "Today's HUD", "folder": None,
        "summary": "The reporter's screenshot and today's HUD with every party buff, at 2560 × 1440.",
        "about": "The problem: the armour-doll and skull panels and the 894 × 78 px top bar take the top left of the "
                 "3D view at 2560 × 1440. MM6's original showed per-character buffs under the portraits and the "
                 "resistance gems beside the map.",
    },
]

REFERENCE_SHOTS = [
    ("refs/current_5members_allbuffs_2560x1440.png", "Today, five members, every party buff"),
    ("refs/current_5members_nobuffs_2560x1440.png", "Today, no buffs"),
    ("refs/issue94_user_2560x1440.png", "The reporter's screenshot with their notes"),
    ("refs/issue94_mm6_original_640x480.png", "MM6's original HUD"),
    ("refs/current_solo_1600x900.png", "Today's solo-run HUD"),
]


def jpeg(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_mtime >= source.stat().st_mtime:
        return
    image = Image.open(source).convert("RGB")
    if image.width > 1920:
        image = image.resize((1920, round(image.height * 1920 / image.width)), Image.LANCZOS)
    temp = target.with_name("." + target.name + ".tmp")
    image.save(temp, "JPEG", quality=84, optimize=True)
    temp.chmod(0o644)
    temp.replace(target)


def captures(entry: dict) -> list:
    if entry["folder"] is None:
        shots = []
        for path, caption in REFERENCE_SHOTS:
            target = ROOT / "captures" / "today" / (Path(path).stem + ".jpg")
            jpeg(ROOT / path, target)
            shots.append([str(target.relative_to(ROOT)), caption])
        return shots
    shots = []
    for source in sorted((ROOT / entry["folder"] / "previews").glob("*")):
        if source.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue
        target = ROOT / "captures" / entry["id"] / (source.stem + ".jpg")
        jpeg(source, target)
        shots.append([str(target.relative_to(ROOT)), source.stem.replace("_", " ")])
    return shots


def final_controls(folder: Path) -> list:
    """A final mockup describes its own controls in controls.json, written by its author."""
    path = folder / "controls.json"
    if not path.exists():
        return [("state", "State", STATES), ("w", "Size", SIZES)]
    return [(c["param"], c["label"], [tuple(v) for v in c["values"]]) for c in json.loads(path.read_text())]


def main() -> int:
    manifest = []
    for entry in ENTRIES:
        folder = ROOT / entry["folder"] if entry["folder"] else None
        if folder is not None and not (folder / "index.html").exists():
            print(f"skipped {entry['id']}: no index.html", file=sys.stderr)
            continue
        controls = entry.get("controls")
        if folder is not None and controls is None:
            controls = final_controls(folder)
        manifest.append({
            "id": entry["id"], "group": entry["group"], "tag": entry.get("tag", ""), "name": entry["name"],
            "summary": entry["summary"], "about": entry["about"],
            "page": f"{entry['folder']}/index.html" if folder is not None else None,
            "fixed": {},
            "controls": [{"param": p, "label": l, "values": [list(v) for v in values]}
                         for p, l, values in (controls or [])],
            "shots": captures(entry),
        })
    text = "window.MOCKUPS = " + json.dumps(manifest, indent=1, ensure_ascii=False) + ";\n"
    (ROOT / "viewer_manifest.js").write_text(text)
    print(f"manifest: {len(manifest)} mockups, {sum(len(m['shots']) for m in manifest)} captures")

    if "--stage" in sys.argv:
        stage()
    return 0


def stage() -> None:
    if PUBLISH.exists():
        shutil.rmtree(PUBLISH)
    keep_dirs = ["shared/fonts", "shared/art", "captures"]
    files = [ROOT / "viewer.html", ROOT / "viewer_manifest.js"]
    for name in keep_dirs:
        files += [p for p in (ROOT / name).rglob("*") if p.is_file()]
    for folder in ["final_1_medallions", "final_2_tray", "final_3_minimap", "proposal_a", "proposal_b", "proposal_c", "proposal_d",
                   "proposal_e"]:
        base = ROOT / folder
        if not base.exists():
            continue
        for path in base.rglob("*"):
            relative = path.relative_to(base).parts
            if path.is_file() and relative[0] not in ("previews", "work", "tools"):
                # Proposal E's fonts are copies of shared/fonts; the staged page loads those (512-file limit).
                if folder == "proposal_e" and relative[0] == "fonts":
                    continue
                files.append(path)
    # Files the originals load from the shared folders.
    files += [ROOT / "shared/art/obsidian_buff_resistances.png"]
    files += [p for p in (ROOT / "refs").glob("current_*.png")]
    total = 0
    for path in sorted(set(files)):
        target = PUBLISH / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        total += path.stat().st_size
    # Backdrops as JPEG in the staged copy: the pages name them literally, so their references are renamed too.
    backdrop = re.compile(r"(?<!\w)((?:backdrop|bg_|current_)[^'\"`)]*?)\.png")
    for path in list(PUBLISH.rglob("*.png")):
        if backdrop.fullmatch(path.name) and path.stat().st_size > 400_000:
            Image.open(path).convert("RGB").save(path.with_suffix(".jpg"), "JPEG", quality=90, optimize=True)
            path.unlink()
    for page in PUBLISH.rglob("index.html"):
        page.write_text(backdrop.sub(r"\1.jpg", page.read_text()))
    page = PUBLISH / "proposal_e" / "index.html"
    page.write_text(page.read_text().replace("url(fonts/", "url(../shared/fonts/"))
    total = sum(p.stat().st_size for p in PUBLISH.rglob("*") if p.is_file())
    count = sum(1 for p in PUBLISH.rglob("*") if p.is_file())
    print(f"staged {count} files, {total / 1e6:.1f} MB in {PUBLISH}")


if __name__ == "__main__":
    sys.exit(main())
