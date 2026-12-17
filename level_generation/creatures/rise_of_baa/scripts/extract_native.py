#!/usr/bin/env python3
"""Extract Rise of Baa's native monster frames (Maestro's sprites) as the inputs for Codex HD masters.

Reads the mod's install in reference/hotn_mods/rise_of_baa_2.0 (git-ignored; see its README for the rights): MonList
names each monster's frame groups (stand, walk, attack, shoot, stun, die, dead, fidget), SFT lists each group's frames
and palette, and the frames are in Data/mmmerge.sprites.lod (palettes pal<id> in Data/mmmerge.bitmaps.lod).

    extract_native.py [--set xm1023 ...] [--out level_generation/creatures/rise_of_baa/native]

Writes per sprite set:
    <out>/<set>/<action>/<frame><view>.png   every frame, views 0-4 (front, 3/4 front, side, 3/4 back, back), RGBA
    <out>/<set>/standing_views.png           the five views of the first standing frame, side by side
    <out>/<set>/attack_front.png             view 0 of every attack frame, in order
    <out>/<set>/info.json                    monster rows, MonList tints, palettes, frame counts and sizes
Transparent pixels are palette index 0; nothing magenta or black is background in the PNGs.
"""

import argparse
import csv
import json
import struct
import zlib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
MOD = ROOT / "reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0"
ACTIONS = ["stand", "walk", "attack", "shoot", "stun", "die", "dead", "fidget"]
FIRST_NEW_ID = 656


def read_lod(path):
    with path.open("rb") as stream:
        header = stream.read(0x120)
        version = header[4:12].split(b"\0")[0]
        base, _size, _unk, count = struct.unpack_from("<IIII", header, 0x110)
        count &= 0xFFFF
        entry_size = 0x4C if version == b"MMVIII" else 0x20
        name_size = 0x40 if version == b"MMVIII" else 0x10
        stream.seek(base)
        table = stream.read(count * entry_size)
    entries = {}
    for index in range(count):
        entry = table[index * entry_size:(index + 1) * entry_size]
        name = entry[:name_size].split(b"\0")[0].decode("latin-1").lower()
        offset, size = struct.unpack_from("<II", entry, name_size)
        entries[name] = (base + offset, size)
    return entries


def entry_bytes(path, index, name):
    if name not in index:
        return None
    offset, size = index[name]
    with path.open("rb") as stream:
        stream.seek(offset)
        return stream.read(size)


def decode_sprite(raw, palette):
    data_size, width, height, _pal, _unk, _yskip, _unk2, unpacked = struct.unpack_from("<IhhhhhhI", raw, 12)
    lines = [struct.unpack_from("<hhI", raw, 32 + row * 8) for row in range(height)]
    body = raw[32 + height * 8:32 + height * 8 + data_size]
    pixels = zlib.decompress(body) if unpacked else body
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    out = image.load()
    for row, (begin, end, offset) in enumerate(lines):
        if begin < 0:
            continue
        for column in range(begin, end + 1):
            index = pixels[offset + column - begin]
            if index:
                out[column, row] = (palette[index * 3], palette[index * 3 + 1], palette[index * 3 + 2], 255)
    return image


def read_table(path):
    with path.open(encoding="latin-1", newline="") as stream:
        return list(csv.reader(stream, delimiter="\t"))


def sft_groups():
    groups, group = {}, None
    for row in read_table(MOD / "Data/Tables/SFT.txt")[1:]:
        if len(row) < 23:
            continue
        group = row[1].strip().lower() or group
        if group:
            groups.setdefault(group, []).append((row[2].strip().lower(), row[22].strip()))
    return groups


def strip(images, background=(0, 0, 0, 0), gap=8):
    width = sum(image.width for image in images) + gap * (len(images) - 1)
    height = max(image.height for image in images)
    sheet = Image.new("RGBA", (width, height), background)
    x = 0
    for image in images:
        sheet.paste(image, (x, height - image.height), image)
        x += image.width + gap
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", nargs="*", help="sprite sets to extract (default: every Rise of Baa set)")
    parser.add_argument("--out", type=Path, default=ROOT / "level_generation/creatures/rise_of_baa/native")
    args = parser.parse_args()

    names = {int(row[0]): row[1].strip() for row in read_table(MOD / "DataFiles/MONSTERS.txt")
             if row and row[0].strip().isdigit()}
    monlist = read_table(MOD / "Data/Tables/MonList.txt")
    header = monlist[0]
    first_action = header.index("FramesStand")
    sets = {}
    for row in monlist[1:]:
        if len(row) < first_action + len(ACTIONS) or not row[0].strip().isdigit():
            continue
        monster_id = int(row[0]) + 1
        groups = [row[first_action + i].strip().lower() for i in range(len(ACTIONS))]
        stand = groups[0]
        # a stand group may reuse another group (the Corrupted Angel stands on its walk frames, Xm1002w)
        sprite_set = stand[:-1] if stand.endswith("s") else stand
        if args.set and sprite_set not in [name.lower() for name in args.set]:
            continue
        if not args.set and (monster_id < FIRST_NEW_ID or not sprite_set.startswith("xm")):
            continue
        info = sets.setdefault(sprite_set, {"groups": dict(zip(ACTIONS, groups)), "monsters": []})
        info["monsters"].append({"id": monster_id, "monlist_name": row[13].strip(),
                                 "name": names.get(monster_id, ""),
                                 "tint_rgba": [int(row[7] or 0), int(row[6] or 0), int(row[5] or 0),
                                               int(row[8] or 0)]})

    sprite_lod = MOD / "Data/mmmerge.sprites.lod"
    bitmap_lod = MOD / "Data/mmmerge.bitmaps.lod"
    sprite_index, bitmap_index = read_lod(sprite_lod), read_lod(bitmap_lod)
    sft = sft_groups()
    palettes = {}

    for sprite_set, info in sorted(sets.items()):
        target = args.out / sprite_set
        info["frames"] = {}
        standing, attack = [], []
        for action, group in info["groups"].items():
            if group in [info["groups"][done] for done in info["frames"]] or group not in sft:
                continue
            written = []
            for frame, palette_id in sft[group]:
                if palette_id not in palettes:
                    raw_palette = entry_bytes(bitmap_lod, bitmap_index, f"pal{palette_id}")
                    palettes[palette_id] = raw_palette[-768:] if raw_palette else None
                palette = palettes[palette_id]
                if palette is None:
                    continue
                for view in range(5):
                    raw = entry_bytes(sprite_lod, sprite_index, f"{frame}{view}")
                    if raw is None:
                        continue
                    image = decode_sprite(raw, palette)
                    path = target / action / f"{frame}{view}.png"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    image.save(path)
                    written.append({"file": str(path.relative_to(args.out)), "size": list(image.size),
                                    "palette": palette_id})
                    if action == "stand" and frame == sft[group][0][0]:
                        standing.append(image)
                    if action == "attack" and view == 0:
                        attack.append(image)
            info["frames"][action] = written
        if standing:
            strip(standing).save(target / "standing_views.png")
        if attack:
            strip(attack).save(target / "attack_front.png")
        if target.exists():
            (target / "info.json").write_text(json.dumps(info, indent=1))
        counts = {action: len(frames) for action, frames in info["frames"].items()}
        print(sprite_set, len(info["monsters"]), "monsters", counts)


if __name__ == "__main__":
    main()
