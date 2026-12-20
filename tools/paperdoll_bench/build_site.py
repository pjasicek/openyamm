"""Build the paperdoll fitting bench (oyeditor.jasicek.net/paperdoll) from assets_dev.

Writes the static site: the hand-made page (index.html, bench.js, bench.css), the generated bench_data.js, layers/
(per doll type and per portrait, every layer placed on the 350 x 756 doll canvas, plus the reference items) and
openyamm_paperdolls.zip (the modder pack: the guide, manifest.json, each doll type's bodies, masks and fitted Full
Plate example, and the bench layers). Then tools/pc_art/build.py adds the PC portrait and paperdoll tabs.

Sources: assets_dev/engine/data_tables (character_data, doll_types, items, complex_item_pictures), the MM9 items and
picture rows, the icon packages of engine/icon_packages.txt, the foot masks in
assets_dev/worlds/mm9/state/armor_foot_exclusions/ and the armor lengths and foot rules of
tools/mm9_import_discovery/mm9_armor_foot_exclusions.yml. Layers are stacked as
render_paperdoll_equipment_preview.py and the game's character screen do.
"""
import argparse
import csv
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools/mm9_import_discovery"))
import render_paperdoll_equipment_preview as preview  # noqa: E402

TABLES = preview.ENGINE_TABLE_ROOT
FOOT_MASKS = ROOT / "assets_dev/worlds/mm9/state/armor_foot_exclusions"
FOOT_RULES = ROOT / "tools/mm9_import_discovery/mm9_armor_foot_exclusions.yml"
DEFAULT_OUT = ROOT / "output/paperdoll_bench/site"

SCALE = preview.PHYSICAL_SCALE
CANVAS = (preview.PAPERDOLL_WIDTH * SCALE, preview.PAPERDOLL_HEIGHT * SCALE)
SLOTS = ("Armor", "Helm", "Belt", "Boots", "Cloak")
DOLL_TYPES = {0: ("human_male", "Human male"), 1: ("human_female", "Human female"), 2: ("minotaur", "Minotaur"),
              3: ("troll", "Troll"), 4: ("dwarf", "Dwarf")}
# The bench's ghost item per slot; the armor is also the pack's fitted example on every doll type.
REFERENCE_ITEMS = {"Armor": 10110, "Helm": 109, "Belt": 117, "Boots": 132, "Cloak": 122}
POSES = {"weapon": True, "empty_hand": False}
# Zone guide colours: body, feet, and the armor length lines (as the guide's key shows them).
ZONE_BODY = (90, 90, 90)
ZONE_FEET = (220, 40, 40)
ZONE_LINES = {"short_torso": (255, 220, 0), "hip_length": (0, 200, 255), "thigh_length": (120, 255, 120)}
FEET_OVERLAY = (230, 30, 30)
MASK_GUIDE_ITEM = (138, 138, 138, 255)
MASK_GUIDE_BACKGROUND = (255, 0, 255, 255)
# Every entry of the pack gets this date so that a rebuild from unchanged data gives the same bytes.
ZIP_DATE = (2026, 11, 25, 0, 0, 0)


def table_rows(name):
    with (TABLES / f"{name}.txt").open(encoding="utf-8", newline="") as source:
        return [row for row in csv.reader(source, delimiter="\t") if row and row[0].strip().isdigit()]


def png_bytes(image, optimize=False):
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=optimize)
    return buffer.getvalue()


def physical(point):
    return point[0] * SCALE, point[1] * SCALE


def on_canvas(layer, point, canvas=None):
    """The layer composited at a logical table point onto the doll canvas (a new transparent one by default)."""
    canvas = canvas if canvas is not None else Image.new("RGBA", CANVAS)
    x, y = physical(point)

    if x < 0 or y < 0:
        layer = layer.crop((max(0, -x), max(0, -y), layer.width, layer.height))
        x, y = max(0, x), max(0, y)

    canvas.alpha_composite(layer, (x, y))
    return canvas


def binary_alpha(image):
    return image.getchannel("A").point(lambda value: 255 if value else 0)


def body_name(row, body_asset):
    """A portrait's label: its world and the table note without the layout remark, or the body asset."""
    world = row[25].strip().upper()
    note = re.sub(r"\s*\([^()]*bod[^()]*\)$", "", row[24].strip()).replace("(conditional portrait)", "(condition)")
    note = note or body_asset.removesuffix("bod")
    return note if note.casefold().startswith(world.casefold() + " ") else f"{world} {note}"


class Bench:
    def __init__(self):
        self.assets = preview.AssetIndex(preview.declared_icon_roots())
        self.dolls = preview.read_character_dolls(TABLES / "character_data.txt")
        self.types = preview.read_doll_types(TABLES / "doll_types.txt")
        self.representatives = preview.representative_dolls(self.dolls)
        self.items = preview.read_items(TABLES / "items.txt", "engine")
        self.items.update(preview.read_items(preview.MM9_TABLE_ROOT / "items.txt", "mm9"))
        self.offsets = preview.read_complex_picture_offsets(TABLES / "complex_item_pictures.txt")
        self.offsets.update(preview.read_complex_picture_offsets(preview.MM9_TABLE_ROOT / "complex_item_pictures.txt"))
        rules = yaml.safe_load(FOOT_RULES.read_text(encoding="utf-8"))
        self.foot_rules = rules["doll_types"]
        self.profiles = {name: None if profile["max_global_y_exclusive"] is None
                         else {str(t): y for t, y in profile["max_global_y_exclusive"].items()}
                         for name, profile in rules["coverage_profiles"].items()}
        self.rows = {int(row[0]): row for row in table_rows("character_data")}
        self.layer_cache = {}

    def layer(self, asset):
        """An icon at physical scale, or None for an empty or missing asset (the game draws nothing then)."""
        if asset in ("", "none", "null"):
            return None
        if asset not in self.layer_cache:
            path = self.assets.find(asset)
            self.layer_cache[asset] = None if path is None else preview.load_layer(path, True, self.assets.tier(path))
        return self.layer_cache[asset]

    def icon_bytes(self, asset):
        """An item icon as the pack ships it: RGBA at physical scale."""
        layer = self.layer(asset)
        assert layer is not None, asset
        return png_bytes(layer)

    def parts(self, doll):
        """The body and hand layers of a portrait, each on its own full canvas, keyed by the bench's file names."""
        doll_type = self.types[doll.doll_type]
        placed = {}
        for key, asset, point in (("body", doll.body_asset, (doll.body_x, doll.body_y)),
                                  ("fingers", doll.right_hand_fingers_asset, doll_type.right_hand_fingers),
                                  ("lhand", doll.left_hand_open_asset, doll_type.left_hand_fingers),
                                  ("rhand_hold", doll.right_hand_hold_asset, doll_type.right_hand_closed),
                                  ("rhand_open", doll.right_hand_open_asset, doll_type.right_hand_open)):
            layer = self.layer(asset)
            placed[key] = on_canvas(layer, point) if layer is not None else Image.new("RGBA", CANVAS)
        return placed

    def background(self, doll):
        layer = self.layer(doll.background_asset)
        return layer.crop((0, 0, *CANVAS))

    def foot_mask(self, t):
        mask = Image.open(FOOT_MASKS / f"doll_type_{t}.png").convert("L")
        assert mask.size == (preview.PAPERDOLL_WIDTH, preview.PAPERDOLL_HEIGHT), mask.size
        return mask.resize(CANVAS, Image.Resampling.NEAREST).point(lambda value: 255 if value else 0)

    def bodies(self, t):
        """Every portrait of the doll type whose body art exists, in table order."""
        result = []
        for doll in self.dolls.values():
            if doll.doll_type == t and self.layer(doll.body_asset) is not None:
                row = self.rows[doll.id]
                result.append(dict(id=doll.id, name=body_name(row, row[9].strip()), sex=row[4].strip()))
        names = [body["name"] for body in result]
        for body in result:
            if names.count(body["name"]) > 1:
                body["name"] += " woman" if body["sex"] == "1" else " man"
        return [dict(id=body["id"], name=body["name"], prefix=f"layers/t{t}b{body['id']}_") for body in result]

    def portrait_count(self, t):
        return sum(1 for doll in self.dolls.values() if doll.doll_type == t and doll.body_asset != "none")

    def reference(self, slot, t, holding):
        item = self.items[REFERENCE_ITEMS[slot]]
        asset, path, suffix = preview.resolve_item_asset(item, t, holding, "runtime", self.assets)
        assert path is not None and suffix, (item.id, t, holding)
        return item, asset, suffix, self.offsets[item.id][t]


def build_base(out, bench):
    layers = out / "layers"
    if layers.exists():
        shutil.rmtree(layers)
    layers.mkdir(parents=True)
    pack = {}
    dolls, pack_dolls, manifest_types = [], [], {}
    zones_font = ImageFont.load_default()

    for t, (key, label) in DOLL_TYPES.items():
        doll_type = bench.types[t]
        folder = f"type{t}_{key}"
        can = {slot: doll_type.can_equip[slot] for slot in SLOTS}
        entry = dict(name=label, v=f"v{t + 1}", dir=folder, can=can)
        pack_dolls.append(dict(t=t, **entry, foot=f"{folder}/mask_foot_exclusion.png", prefix=f"bench/t{t}_"))
        bodies = bench.bodies(t)
        dolls.append(dict(t=t, bodies=bodies, **entry, foot=f"layers/t{t}_feetmask.png", prefix=f"layers/t{t}_"))

        for body in bodies:
            for part, image in bench.parts(bench.dolls[body["id"]]).items():
                (layers / f"t{t}b{body['id']}_{part}.png").write_bytes(png_bytes(image, optimize=True))

        representative = bench.representatives[t]
        parts = bench.parts(representative)
        background = bench.background(representative)
        foot = bench.foot_mask(t)
        feet = Image.new("RGBA", CANVAS, (*FEET_OVERLAY, 0))
        feet.putalpha(foot)
        type_layers = dict(bg=background, **parts, feet=feet)
        for part, image in type_layers.items():
            data = png_bytes(image)
            (layers / f"t{t}_{part}.png").write_bytes(data)
            pack[f"bench/t{t}_{part}.png"] = data
        (layers / f"t{t}_feetmask.png").write_bytes(png_bytes(foot))

        files = {"mask_foot_exclusion.png": png_bytes(foot)}
        example = bench.items[REFERENCE_ITEMS["Armor"]]
        example_offsets = {}
        for pose, holding in POSES.items():
            hand = parts["rhand_hold"] if holding else parts["rhand_open"]
            stack = [parts["body"], hand, parts["lhand"]] + ([parts["fingers"]] if holding else [])
            doll, on_background = Image.new("RGBA", CANVAS), background.copy()
            for part in stack:
                doll.alpha_composite(part)
                on_background.alpha_composite(part)
            files[f"doll_{pose}.png"] = png_bytes(doll)
            files[f"doll_{pose}_on_background.png"] = png_bytes(on_background)
            body_mask = binary_alpha(doll)
            files[f"mask_body_{pose}.png"] = png_bytes(body_mask)

            zones = Image.new("RGB", CANVAS)
            zones.paste(ZONE_BODY, mask=body_mask)
            zones.paste(ZONE_FEET, mask=foot)
            draw = ImageDraw.Draw(zones)
            for name, colour in ZONE_LINES.items():
                y = bench.profiles[name][str(t)] * SCALE
                draw.rectangle((0, y, CANVAS[0] - 1, y + SCALE - 1), fill=colour)
                draw.text((4, y - 12), name, fill=colour, font=zones_font)
            files[f"zones_{pose}.png"] = png_bytes(zones)

            item, asset, suffix, point = bench.reference("Armor", t, holding)
            example_offsets[suffix] = list(point)
            layer = bench.layer(asset)
            files[f"example_{asset}_layer.png"] = bench.icon_bytes(asset)
            guide = Image.new("RGBA", layer.size, MASK_GUIDE_BACKGROUND)
            guide.paste(MASK_GUIDE_ITEM, mask=binary_alpha(layer))
            files[f"example_{asset}_mask_guide.png"] = png_bytes(guide)
            files[f"example_{asset}_mask_on_canvas.png"] = png_bytes(binary_alpha(on_canvas(layer, point)))
            equipped = Image.alpha_composite(Image.alpha_composite(background, parts["body"]), hand)
            equipped.alpha_composite(parts["lhand"])
            on_canvas(layer, point, equipped)
            if holding:
                equipped.alpha_composite(parts["fingers"])
            files[f"example_{example.icon_name}_equipped_{pose}.png"] = png_bytes(equipped)

        for name, data in files.items():
            pack[f"{folder}/{name}"] = data
        manifest_types[str(t)] = dict(
            name=key, character_id=representative.id, body_asset=representative.body_asset,
            background_asset=representative.background_asset,
            body_offset_logical=[representative.body_x, representative.body_y], can_equip=can,
            foot_exclusion_rule=bench.foot_rules[t], example_offsets_logical=example_offsets, files=sorted(files))

    refs, pack_refs = {}, {}
    for slot in SLOTS:
        item = bench.items[REFERENCE_ITEMS[slot]]
        per_type, pack_per_type = {}, {}
        for t in DOLL_TYPES:
            if not bench.types[t].can_equip[slot]:
                continue
            poses, pack_poses = {}, {}
            for pose, holding in (("weapon", True), ("empty", False)):
                _, asset, suffix, point = bench.reference(slot, t, holding)
                name = f"ref_{slot.lower()}_{asset}.png"
                data = bench.icon_bytes(asset)
                (layers / name).write_bytes(data)
                pack[f"bench/{name}"] = data
                poses[pose] = dict(file=f"layers/{name}", suffix=suffix, x=point[0], y=point[1])
                pack_poses[pose] = dict(poses[pose], file=f"bench/{name}")
            per_type[str(t)], pack_per_type[str(t)] = poses, pack_poses
        refs[slot] = dict(id=item.id, name=item.name, icon=item.icon_name, dolls=per_type)
        pack_refs[slot] = dict(refs[slot], dolls=pack_per_type)

    data = dict(canvas=list(CANVAS), scale=SCALE, z=preview.ITEM_Z_INDEX, dolls=dolls, refs=refs,
                profiles=bench.profiles)
    pack_data = dict(data, dolls=pack_dolls, refs=pack_refs)
    (out / "bench_data.js").write_text("const D = " + json.dumps(data, separators=(",", ":")) + ";\n")
    pack["bench/data.json"] = json.dumps(pack_data, indent=1).encode()

    example = bench.items[REFERENCE_ITEMS["Armor"]]
    manifest = dict(canvas_logical=[preview.PAPERDOLL_WIDTH, preview.PAPERDOLL_HEIGHT], physical_scale=SCALE,
                    canvas_physical=list(CANVAS),
                    example_item=dict(id=example.id, name=example.name, icon=example.icon_name, slot="Armor"),
                    armor_coverage_profiles_max_logical_y_exclusive=bench.profiles, doll_types=manifest_types)
    pack["manifest.json"] = json.dumps(manifest, indent=2).encode()

    guide = (HERE / "guide/index.html").read_text(encoding="utf-8")
    counts = {t: bench.portrait_count(t) for t in DOLL_TYPES}
    fills = {"@BENCH_DATA@": json.dumps(pack_data, separators=(",", ":")),
             "@PORTRAITS_TOTAL@": str(sum(counts.values())),
             **{f"@PORTRAITS_{t}@": str(count) for t, count in counts.items()}}
    for token, value in fills.items():
        assert guide.count(token) == 1, token
        guide = guide.replace(token, value)
    pack["index.html"] = guide.encode()
    pack["README.txt"] = (HERE / "guide/README.txt").read_bytes()

    with ZipFile(out / "openyamm_paperdolls.zip", "w", ZIP_DEFLATED) as archive:
        for name in sorted(pack):
            info = ZipInfo("paperdolls/" + name, ZIP_DATE)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, pack[name])

    for name in ("index.html", "bench.js", "bench.css"):
        shutil.copyfile(HERE / name, out / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="site folder to write (default: %(default)s)")
    parser.add_argument("--no-pc-tabs", action="store_true", help="skip tools/pc_art/build.py (base site only)")
    arguments = parser.parse_args()
    out = arguments.out.resolve()
    if out == HERE or HERE in out.parents:
        parser.error("write the site outside tools/paperdoll_bench (it holds sources only)")
    out.mkdir(parents=True, exist_ok=True)
    build_base(out, Bench())
    print(f"base site written to {out}")
    if not arguments.no_pc_tabs:
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/pc_art/build.py"), str(out)], check=True)
        print("PC tabs added")


if __name__ == "__main__":
    main()
