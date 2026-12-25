#!/usr/bin/env python3
"""Pack the original MM6-MM8 monster bitmaps into indexed sprite atlases (docs/ORIGINAL_SPRITES.md).

The optional "Original monster sprites" content: one atlas per creature family, trimmed 8-bit palette indices and one
256-colour palette per colour tier, so every tier shares its family's pixels. Nothing is resampled or recompressed
lossily, and --check decodes every frame of the result against the source bitmaps.

    tools/cook_original_sprites.py            cook every family into assets_dev/engine/original_sprites
    tools/cook_original_sprites.py --check    compare the installed atlases with the bitmaps, pixel by pixel

Sources: the archived bitmaps (assets_legacy, assets_source), the frame tables of assets_dev/engine/rendering and the
palettes of the worlds. A monster is listed in index.yml, and so drawn from its sprites, only when every frame of all
its actions is packed.
"""
import argparse
import collections
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[1]
WORLDS = ("mm6", "mm7", "mm8")
BITMAP_ROOTS = (
    "assets_source/creatures/mm6/backups/20261004/native_runtime_retired",
    "assets_legacy/sprites_mm7_monsters_20261021",
    "assets_legacy/sprites_mm8_monsters_20261019",
    "assets_legacy/sprites_monsters_remaining_20261021",
    "assets_dev/engine/sprites",
)
# Palettes the worlds' texture folders lack: the extracted original archive.
SPARE_PALETTES = "data/Data/bitmaps.lod"
PAGE_WIDTH = 2048
PAGE_LIMIT = 4096
GUTTER = 1
# MM7 and MM8 monster bitmaps are named by the monster's number; the game derives the atlas from this same prefix
# (originalSpriteFamily, game/render/OriginalSprites.cpp).
NATIVE_FAMILY = re.compile(r"7?m\d{3}")
# The retired x2 atlases of MM6 gave some poses and tiers drawings of their own; the original bitmap is one for all.
REDRAWN = re.compile(r"__(fidget_\d|palette_\d{3})")


def load_yaml(path):
    return yaml.load(Path(path).read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or {}


def split_reference(texture):
    """(family, frame stem) of a frame table's texture_name, or None when it is no monster atlas name."""
    texture = texture.lower()
    if texture.startswith("atlas:"):
        return tuple(texture[6:].split("/", 1))
    match = NATIVE_FAMILY.match(texture)
    return (match.group(0), texture) if match else None


def frame_names(texture, stem, flags):
    """The bitmaps a frame shows from the eight directions, as SpriteFrameTable::resolveTexture names them."""
    # A native name that ends in 0 is one picture for every direction; an atlas name says so with Image1.
    if "Image1" in flags or (not texture.startswith("atlas:") and stem.endswith("0")):
        return [stem]
    if "Images3" in flags:
        return [f"{stem}{octant}" for octant in (0, 2, 4)]
    if "Fidget" in flags:
        return [f"{stem}0", f"{stem}1", f"{stem}2", f"{stem[:-3]}sta3", f"{stem[:-3]}sta4"]
    mirrored = {octant for octant in range(8) if f"Mirror{octant}" in flags}
    return sorted({f"{stem}{8 - octant if octant in mirrored else octant}" for octant in range(8)})


def read_tables(assets):
    rendering = assets / "engine/rendering"
    paths = sorted(rendering.glob("sprite_frame_data*.yml")) + sorted((rendering / "sprite_frames").rglob("*.yml"))
    sprites = {}
    with ProcessPoolExecutor(8) as executor:
        for document in executor.map(load_yaml, paths, chunksize=8):
            for sprite in document.get("sprites") or []:
                sprites.setdefault(str(sprite["sprite_name"]).lower(), sprite)
    return sprites


def read_monsters(assets):
    """{internal name: (its sprite names, the world that binds its model)}"""
    with open(assets / "engine/data_tables/monster_descriptors.txt", encoding="latin-1", newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    header = next(row for row in rows if "InternalName" in row)
    columns = [index for index, name in enumerate(header) if name.startswith("Sprite")]
    name_column = header.index("InternalName")
    descriptors = {row[name_column].strip(): [row[i].strip().lower() for i in columns if i < len(row)]
                   for row in rows if len(row) > name_column}
    monsters = {}
    for world in WORLDS:
        for actor in load_yaml(assets / f"worlds/{world}/models/actors.yml")["actors"]:
            names = descriptors.get(actor["descriptor"])
            if names:
                monsters.setdefault(actor["descriptor"], (
                    sorted({name for name in names if name not in ("", "0", "null")}), world))
    return monsters


def collect_palettes(assets, repo):
    palettes = collections.defaultdict(dict)
    folders = [(world, assets / f"worlds/{world}/textures") for world in WORLDS]
    folders.append(("spare", repo / SPARE_PALETTES))
    for world, folder in folders:
        for path in folder.iterdir() if folder.is_dir() else []:
            match = re.fullmatch(r"pal(\d{3,5})\.act", path.name.lower())
            if match and path.stat().st_size >= 768:
                palettes[int(match.group(1))][world] = path
    return palettes


def read_indices(path):
    """The bitmap's palette indices with every transparent pixel set to 0, as loadIndexedBitmapPixelsBgra keys them."""
    data = Path(path).read_bytes()
    offset, header, width, height = struct.unpack_from("<IIii", data, 10)
    if data[:2] != b"BM" or struct.unpack_from("<HI", data, 28) != (8, 0) or height <= 0:
        raise ValueError(f"{path} is no plain 8-bit bitmap")
    # Read directly: an image library turns a bitmap with a grey palette into brightness values.
    colours = np.zeros((256, 3), np.int16)
    count = min(struct.unpack_from("<I", data, 46)[0] or 256, 256)
    own = np.frombuffer(data, np.uint8, count * 4, 14 + header).reshape(-1, 4)
    colours[:count] = own[:, 2::-1]
    pitch = (width + 3) & ~3
    indices = np.frombuffer(data, np.uint8, pitch * height, offset).reshape(height, pitch)[::-1, :width]
    red, green, blue = colours[:, 0], colours[:, 1], colours[:, 2]
    key = ((red >= 248) & (green <= 8) & (blue >= 248)) | ((red <= 8) & (green >= 248) & (blue >= 248))
    key[0] = True
    return np.where(key[indices], 0, indices).astype(np.uint8)


def crop(indices):
    rows, columns = np.flatnonzero(indices.any(1)), np.flatnonzero(indices.any(0))
    if not len(rows):
        return indices[:1, :1], 0, 0
    return indices[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1], int(columns[0]), int(rows[0])


def pack(shapes):
    """Shelves of descending height: [(page, x, y)] in the order of shapes, and the pages' sizes."""
    width = max(PAGE_WIDTH, max(shape[1] for shape in shapes) + 2 * GUTTER)
    if sum((shape[0] + GUTTER) * (shape[1] + GUTTER) for shape in shapes) < 512 * 512 and width == PAGE_WIDTH:
        width = max(1024, max(shape[1] for shape in shapes) + 2 * GUTTER)
    placements = [None] * len(shapes)
    pages = []
    x = y = shelf = GUTTER
    for index in sorted(range(len(shapes)), key=lambda i: (-shapes[i][0], -shapes[i][1], i)):
        height, frame_width = shapes[index]
        if height + 2 * GUTTER > PAGE_LIMIT or width > PAGE_LIMIT:
            raise ValueError(f"A {frame_width}x{height} frame does not fit an atlas page")
        if not pages or x + frame_width + GUTTER > width:
            y = y + shelf + GUTTER if pages else GUTTER
            x, shelf = GUTTER, height
            if not pages or y + height + GUTTER > PAGE_LIMIT:
                pages.append([width, 0])
                y = GUTTER
        placements[index] = (len(pages) - 1, x, y)
        pages[-1][1] = max(pages[-1][1], y + height + GUTTER)
        x += frame_width + GUTTER
    return placements, pages


def cook_family(job):
    family, frames, palettes, output, cooker = job
    names = sorted(frames)
    images = {}
    canvas = [1, 1]
    for name in names:
        indices = read_indices(frames[name])
        canvas = [max(canvas[0], indices.shape[1]), max(canvas[1], indices.shape[0])]
        images[name] = indices
    # Equal drawings (held poses, tiers that share a frame) are stored once.
    unique, order, placed = {}, [], {}
    for name in names:
        pixels, left, top = crop(images[name])
        key = (pixels.shape, hashlib.sha256(pixels.tobytes()).digest())
        if key not in unique:
            unique[key] = len(order)
            order.append(pixels)
        placed[name] = (unique[key], left, top)
    placements, pages = pack([pixels.shape for pixels in order])
    sheets = [np.zeros((height, width), np.uint8) for width, height in pages]
    for pixels, (page, x, y) in zip(order, placements):
        sheets[page][y:y + pixels.shape[0], x:x + pixels.shape[1]] = pixels
    manifest = {
        "schema_version": 1, "recolor_model": "indexed_palette_v1", "pixels_per_logical_pixel": 1,
        # The bitmaps of a family differ in size and stand centred on their bottom edge; the canvas holds the largest.
        "logical_canvas": canvas, "logical_pivot": [canvas[0] / 2, canvas[1]],
        "pages": [{"size": size, "base": f"atlas/page-{index}.r8"} for index, size in enumerate(pages)],
        "frames": {}, "variants": {}}
    for name in names:
        unique_index, left, top = placed[name]
        page, x, y = placements[unique_index]
        height, width = order[unique_index].shape
        source_height, source_width = images[name].shape
        manifest["frames"][name] = {
            "page": page, "atlas_xywh": [x, y, width, height],
            "crop_origin_px": [left + (canvas[0] - source_width) / 2, top + canvas[1] - source_height]}
    for palette in sorted(palettes):
        manifest["variants"][str(palette)] = {"lookup": f"atlas/pal{palette}.rgba8", "lookup_size": [256, 1]}
    with tempfile.TemporaryDirectory(prefix=f".{family}.cook-", dir=output) as temporary:
        source, staged = Path(temporary) / family, Path(temporary) / "runtime"
        (source / "atlas").mkdir(parents=True)
        (staged / "atlas").mkdir(parents=True)
        for index, sheet in enumerate(sheets):
            sheet.tofile(source / f"atlas/page-{index}.r8")
        for palette, path in palettes.items():
            colours = np.full((256, 4), 255, np.uint8)
            colours[:, :3] = np.frombuffer(Path(path).read_bytes()[:768], np.uint8).reshape(256, 3)
            colours[0] = 0
            for root in (source, staged):
                (root / f"atlas/pal{palette}.rgba8").write_bytes(colours.tobytes())
        (source / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        runtime = dict(manifest, schema_version=2, texture_profile="indexed", pages=[
            {"size": page["size"], "texture": f"runtime/page-{index}.oyatlas"}
            for index, page in enumerate(manifest["pages"])])
        (staged / "manifest.json").write_text(
            json.dumps(runtime, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        subprocess.run([str(cooker), str(source), str(staged)], check=True, stdout=subprocess.DEVNULL)
        for path in staged.rglob("*"):
            path.chmod(0o755 if path.is_dir() else 0o644)
        staged.chmod(0o755)
        staged.rename(output / family)
    disk = sum(path.stat().st_size for path in (output / family).rglob("*") if path.is_file())
    return family, len(names), len(order), sum(width * height for width, height in pages), disk


def check_family(job):
    """Every frame of a cooked family, in every palette, against the source bitmap."""
    family, frames, palettes, installed, cooker = job
    root = installed / family
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    problems = []
    if sorted(manifest["frames"]) != sorted(frames) or sorted(map(int, manifest["variants"])) != sorted(palettes):
        return [f"{family}: its frames or palettes are not the tables'"]
    with tempfile.TemporaryDirectory(prefix="original-sprites-") as temporary:
        subprocess.run([str(cooker), "--indices", str(root), temporary], check=True, stdout=subprocess.DEVNULL)
        sheets = [np.fromfile(Path(temporary) / f"page-{index}.r8", np.uint8).reshape(page["size"][1], page["size"][0])
                  for index, page in enumerate(manifest["pages"])]
    canvas = manifest["logical_canvas"]
    for name, path in frames.items():
        source = read_indices(path)
        frame = manifest["frames"][name]
        x, y, width, height = frame["atlas_xywh"]
        left = frame["crop_origin_px"][0] - (canvas[0] - source.shape[1]) / 2
        top = frame["crop_origin_px"][1] - (canvas[1] - source.shape[0])
        restored = np.zeros_like(source)
        restored[int(top):int(top) + height, int(left):int(left) + width] = (
            sheets[frame["page"]][y:y + height, x:x + width])
        if left != int(left) or not np.array_equal(restored, source):
            problems.append(f"{family}/{name} differs from {path}")
    for palette, path in palettes.items():
        colours = np.fromfile(root / f"atlas/pal{palette}.rgba8", np.uint8).reshape(256, 4)
        original = np.frombuffer(Path(path).read_bytes()[:768], np.uint8).reshape(256, 3)
        if colours[0].any() or not (colours[1:, 3] == 255).all() or not np.array_equal(colours[1:, :3], original[1:]):
            problems.append(f"{family}: palette {palette} differs from {path}")
    return problems


def plan(repo):
    assets = repo / "assets_dev"
    bitmaps = {}
    for root in BITMAP_ROOTS:
        for path in (repo / root).rglob("*"):
            if path.suffix.lower() == ".bmp":
                bitmaps.setdefault(path.stem.lower(), path)
    sprites = read_tables(assets)
    monsters = read_monsters(assets)
    palettes = collect_palettes(assets, repo)
    frames = collections.defaultdict(dict)
    family_palettes = collections.defaultdict(dict)
    drawn, incomplete = [], {}

    def bitmap(name):
        return bitmaps.get(REDRAWN.sub("", name))

    for descriptor, (sprite_names, world) in sorted(monsters.items()):
        problems = []
        wanted = []
        for sprite_name in sprite_names:
            if sprite_name not in sprites:
                problems.append(f"no frames for {sprite_name}")
                continue
            for frame in sprites[sprite_name]["frames"]:
                texture = str(frame["texture_name"]).lower()
                reference = split_reference(texture)
                palette = int(frame.get("palette_id") or 0)
                if texture in ("", "null"):
                    continue
                if reference is None:
                    problems.append(f"{texture} belongs to no family")
                    continue
                family, stem = reference
                choices = palettes.get(palette, {})
                path = choices.get(world) or choices.get("spare") or next(iter(choices.values()), None)
                if path is None:
                    problems.append(f"no palette {palette}")
                for name in frame_names(texture, stem, frame.get("flags") or []):
                    if bitmap(name) is None:
                        problems.append(f"no bitmap {name}")
                    wanted.append((family, name, palette, path))
        if problems:
            incomplete[descriptor] = sorted(set(problems))
            continue
        drawn.append(descriptor)
        for family, name, palette, path in wanted:
            frames[family][name] = bitmap(name)
            known = family_palettes[family].setdefault(palette, path)
            if known.read_bytes()[:768] != path.read_bytes()[:768]:
                raise ValueError(f"{family}: palette {palette} differs between {known} and {path}")
    return frames, family_palettes, drawn, incomplete


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--output", type=Path, help="Default: assets_dev/engine/original_sprites")
    parser.add_argument("--cooker", type=Path,
                        default=REPO / ("build/game/openyamm_sprite_atlas_cook" + (".exe" if os.name == "nt" else "")))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--check", action="store_true", help="Compare the installed atlases with the bitmaps")
    args = parser.parse_args()
    cooker = args.cooker.resolve(strict=True)
    output = (args.output or args.repo / "assets_dev/engine/original_sprites").resolve()
    frames, palettes, drawn, incomplete = plan(args.repo.resolve())
    for descriptor, problems in incomplete.items():
        print(f"Stays 3D: {descriptor}: {'; '.join(problems[:4])}" + (" ..." if len(problems) > 4 else ""))
    index = {"schema": 1, "monsters": drawn}
    if args.check:
        jobs = [(family, frames[family], palettes[family], output / "atlases", cooker) for family in sorted(frames)]
        installed = {path.name for path in (output / "atlases").iterdir()}
        problems = [f"unexpected or missing family: {name}" for name in sorted(installed ^ set(frames))]
        if load_yaml(output / "index.yml") != index:
            problems.append("index.yml is not the tables' monster list")
        with ProcessPoolExecutor(args.jobs) as executor:
            for result in executor.map(check_family, [job for job in jobs if job[0] in installed]):
                problems += result
        print("\n".join(problems) or f"{len(jobs)} families, {sum(map(len, frames.values()))} frames: "
              "every pixel and colour equals the original bitmaps")
        return 1 if problems else 0
    staged = output.with_name(f".{output.name}.cook")
    backup = output.with_name(f".{output.name}.previous")
    for leftover in (staged, backup):
        if leftover.exists():
            raise SystemExit(f"An interrupted cook left {leftover}; check and remove it first")
    (staged / "atlases").mkdir(parents=True)
    try:
        jobs = [(family, frames[family], palettes[family], staged / "atlases", cooker) for family in sorted(frames)]
        with ProcessPoolExecutor(args.jobs) as executor:
            results = list(executor.map(cook_family, jobs))
        header = ("# Generated by tools/cook_original_sprites.py: the monsters the original sprites can draw\n"
                  "# (docs/ORIGINAL_SPRITES.md). Do not edit.\n")
        (staged / "index.yml").write_text(
            header + yaml.safe_dump(index, sort_keys=False, allow_unicode=True), encoding="utf-8", newline="\n")
        if output.exists():
            output.rename(backup)
        staged.rename(output)
    except BaseException:
        shutil.rmtree(staged, ignore_errors=True)
        raise
    if backup.exists():
        shutil.rmtree(backup)
    print(f"{len(results)} families, {len(drawn)} monsters, {sum(r[1] for r in results)} frames "
          f"({sum(r[2] for r in results)} distinct): {sum(r[3] for r in results) / 1e6:.0f} MB of texels, "
          f"{sum(r[4] for r in results) / 1e6:.0f} MB on disk")
    return 0


if __name__ == "__main__":
    sys.exit(main())
