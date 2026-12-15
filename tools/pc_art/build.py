"""Add the PC art tools to a local copy of the static equipment fitting site."""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile

import yaml
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLES = ROOT / "assets_dev/engine/data_tables"
ICONS = TABLES.parent / "icons_x2"
PORTRAITS = ROOT / "level_generation/ui/hud_inventory/mm9_pc_portraits"
sys.path.insert(0, str(PORTRAITS))
from portraits import slot_usage  # noqa: E402


def rows(name):
    with (TABLES / f"{name}.txt").open() as source:
        return {int(row[0]): row for row in csv.reader(source, delimiter="\t") if row and row[0].isdigit()}


def portrait_data():
    usage = slot_usage()
    frames = []
    for i, line in enumerate((HERE / "frames.txt").read_text().splitlines(), 1):
        label, tip = line.split(" | ")
        events = {event for role in usage[i] for event in role.partition(": ")[2].split(", ") if event}
        frames.append(dict(label=label, tip=tip, events=sorted(events)))
    assert len(frames) == 56 and all(usage[i] for i in range(1, 57))
    clips = {}
    names = {25: "Shake head", 27: "Nod", 33: "Dodge", 58: "Wake up"}
    name = None
    for row in csv.reader((TABLES / "portrait_frame_data.txt").read_text().splitlines(), delimiter="\t"):
        if row and row[0].isdigit():
            if int(row[0]):
                name = names.get(int(row[0]))
            if name:
                clips.setdefault(name, []).append([int(row[1]), int(row[2])])
    hud = yaml.safe_load((TABLES.parent / "ui/gameplay/gameplay.yml").read_text())

    def child(layout, key):
        return next(e for e in layout["children"] if e["id"] == key)

    bar = next(e for e in hud["elements"] if e["id"] == "OutdoorGameplayBasebar")
    slot = child(child(bar, "OutdoorGameplayPartyStrip"), "ObsidianPc1")
    return dict(frames=frames, clips=clips, hud={k: child(slot, "ObsidianPc1" + k)
                                                for k in ("Face", "Rim", "Health", "Mana", "Selection")})


def build(site):
    equipment = json.loads((site / "bench.js").read_text().splitlines()[1].removeprefix("const D = ").removesuffix(";"))
    assert equipment["canvas"] == [350, 756] and equipment["scale"] == 2
    data = portrait_data()
    data["refs"] = equipment["refs"]
    data["bodies"] = []
    out = site / "pc"
    out.mkdir(exist_ok=True)
    for name in ("workshop.js", "workshop.css", "archive.js"):
        shutil.copyfile(HERE / name, out / name)
    diamond = data["hud"]["Selection"]["asset"]["default"]
    shutil.copyfile(ROOT / "assets_source/engine/icons_x2" / f"{diamond}.png", out / "diamond.png")
    chars, types = rows("character_data"), rows("doll_types")
    with ZipFile(site / "openyamm_paperdolls.zip") as pack:
        for doll in equipment["dolls"]:
            t = doll["t"]
            row = chars[doll["bodies"][0]["id"]]
            assert int(row[1]) == t
            prefix = row[19].lower()
            for i in range(1, 57):
                path = ICONS / f"{prefix}{i:02}.png"
                assert Image.open(path).size == (118, 158), path
                shutil.copyfile(path, out / path.name)
            parts = {}
            # CharacterDollTable columns and the offsets used by GameplayPartyOverlayRenderer.
            for key, column, offset in (("body", 9, None), ("open", 17, 8), ("hold", 18, 10),
                                        ("fingers", 14, 12), ("left", 13, 18), ("shield", 11, 14), ("grip", 12, 16)):
                x, y = map(int, row[6:8] if offset is None else types[t][offset:offset + 2])
                file = row[column].lower() + ".png"
                shutil.copyfile(ICONS / file, out / file)
                parts[key] = dict(file=file, x=x * 2, y=-y * 2)
            background = row[8].lower() + ".png"
            shutil.copyfile(ICONS / background, out / background)
            for pose in ("weapon", "empty_hand"):
                mask = pack.read(f'paperdolls/{doll["dir"]}/mask_body_{pose}.png')
                path = out / f"v{t+1}_{pose}.png"
                path.write_bytes(mask)
                assembled = Image.new("RGBA", (350, 756))
                for key in (["body", "hold", "left", "fingers"] if pose == "weapon" else ["body", "open", "left"]):
                    p = parts[key]
                    assembled.alpha_composite(Image.open(out / p["file"]).convert("RGBA"), (p["x"], p["y"]))
                alpha = assembled.getchannel("A").point(lambda a: 255 if a else 0)
                assert not ImageChops.difference(alpha, Image.open(path)).getbbox(), path
            data["bodies"].append(dict(name=doll["name"], prefix=prefix, bg=background, parts=parts))
    (out / "data.js").write_text("const pcData = " + json.dumps(data, separators=(",", ":")) + ";\n")
    index = site / "index.html"
    html = index.read_text()
    start, end = "<!-- PC tools -->", "<!-- End PC tools -->"
    if start in html:
        html = html[:html.index(start)] + html[html.index(end) + len(end):]
    assert html.count("<body>") == 1 and html.count('<div class="wrap">') == 1
    index.write_text(html.replace("<body>", "<body>" + start + (HERE / "workshop.html").read_text() + end))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    build(parser.parse_args().site)
