#!/usr/bin/env python3
"""Install the contributed Xeen armour ladder's art (DECISIONS U-20) from tools/xeen/armour_art.yml.

For every item (armour, helm, boots of each set):

- the inventory icon: the original cropped to its opaque box and fitted into the engine's footprint for its slot
  (armour 3x3 cells, helm and boots 2x2) at the x2 tier, as worlds/xeen/icons_x2/xeen_item_<id>.png;
- the paper-doll layers: each full-canvas original (350x756, 2x the doll panel) cleaned and cropped to the box both
  poses of a doll type share, as xeen_item_<id>v<n>[a].png, and that box's top-left in logical doll pixels written to
  worlds/xeen/source/item_dolls.yml (the complex_item_pictures offsets gen_items writes).

Cleaning: the engine picks a worn item on the doll by any pixel with alpha above 0, so the near-invisible pixels the
originals carry across the canvas (alpha 1-15, and small specks away from the garment) are removed; the garment and
the soft edge next to it are kept unchanged.

Usage: armour_art.py [--check] [--report PATH]. --check compares without writing. Files are written to a temporary
name and renamed into place (assets_dev files are hard-linked into output snapshots).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import xeenlib

MANIFEST = Path(__file__).with_name('armour_art.yml')
ICON_ROOT = xeenlib.WORLD / 'icons_x2'
DOLL_OFFSETS = xeenlib.SOURCE / 'item_dolls.yml'
FIRST_ID = 12600
SLOTS = ('armor', 'helm', 'boots')
CANVAS = (350, 756)
TIER = 2
DOLL_TYPES = 5  # 0-4; type 5 is the dragon, which wears nothing
# Doll types that wear a slot (doll_types.txt): the minotaur (type 2) wears no helm and no boots.
WEARS = {'armor': (0, 1, 2, 3, 4), 'helm': (0, 1, 3, 4), 'boots': (0, 1, 3, 4), 'cloak': (0, 1, 2, 3, 4),
         'belt': (0, 1, 2, 3, 4)}
# Inventory icon boxes at the x2 tier: inside the engine's slot steps (1 + (logical - 14) // 32), like the engine's
# own armour (about 200x206, 3x3), helms and boots (about 130x140, 2x2). The accessories' boxes are D-247's.
ICON_BOX = {'armor': (206, 206), 'helm': (144, 144), 'boots': (144, 144),
            'gauntlets': (90, 150), 'small_shield': (150, 150), 'large_shield': (206, 276), 'cloak': (176, 90),
            'belt': (150, 90), 'ring': (64, 64), 'amulet': (88, 88), 'wakazashi': (64, 258), 'nunchakas': (120, 258),
            # The third delivery's weapons (D-249); the Xeen Slayer Sword keeps Iron Feather's 1x6 footprint.
            'bardiche': (150, 532), 'flamberge': (120, 464), 'glaive': (134, 576), 'naginata': (134, 576),
            'katana': (90, 368), 'staff': (154, 576), 'slayer_sword': (90, 378),
            # The fourth delivery's two-handed maces (D-255): 2x8 cells, like the bardiches' height.
            'great_mace': (154, 532)}
# The accessories (U-21): their kinds and which of them have paper-doll layers. The engine draws a worn cloak from
# <icon>v<n>a only, and doll types 2 and 3 (minotaur, troll) from variant 1 (GameplayScreenRuntime
# usesAlternateCloakEquippedVariant): the contributor's v1, v2, v5 become v1a, v2a, v5a, and types 2 and 3 place the
# v1 layer top-centre on the box of the contributor's own v3 / v4 drawing (D-247). Belts are v1-v5 as delivered.
ACCESSORY_KINDS = SLOTS + ('gauntlets', 'small_shield', 'large_shield', 'cloak', 'belt', 'ring', 'amulet', 'wakazashi',
                   'nunchakas', 'bardiche', 'flamberge', 'glaive', 'naginata', 'katana', 'staff', 'slayer_sword',
                   'great_mace')
DOLL_KINDS = ('cloak', 'belt')
# Accessory ids: the deliveries' normal items and artifacts 12700-12899, and the own-art artifacts 12500-12599 (the
# Xeen Slayer Sword's picture, D-249 Q5; the fourth delivery's artifacts and Concordia 12521, D-255).
ACCESSORY_ID_RANGES = (range(12500, 12600), range(12700, 12900))
CLOAK_DRAWN = (0, 1, 4)   # doll types whose own cloak layer the engine draws
CLOAK_ON_V1 = (2, 3)      # doll types the engine draws with variant 1
ICON_OPAQUE = 240         # an icon pixel at or above this alpha is made opaque (Kensei's body is 247)
SOLID_ALPHA = 16    # a pixel at or above this belongs to a garment part
KEEP_AREA = 300     # a part this large stays wherever it is
NEAR = 6            # a smaller part stays when it is this close to a large one (straps, pendants, tassels)
EDGE = 2            # soft edge kept around the kept parts


def item_id(set_n: int, slot: str) -> int:
    return FIRST_ID + 3 * (set_n - 1) + SLOTS.index(slot)


def clean_alpha(image: Image.Image) -> tuple[Image.Image, dict]:
    """The image with only its garment's pixels: faint pixels and stray specks get alpha 0."""
    rgba = np.array(image.convert('RGBA'))
    alpha = rgba[:, :, 3]
    solid = alpha >= SOLID_ALPHA
    labels, count = ndimage.label(solid, structure=np.ones((3, 3), bool))
    areas = ndimage.sum(solid, labels, index=np.arange(1, count + 1)) if count else np.array([])
    large = np.isin(labels, np.flatnonzero(areas >= KEEP_AREA) + 1)
    near_large = ndimage.binary_dilation(large, iterations=NEAR) if large.any() else large
    kept_labels = set(np.unique(labels[near_large & solid]).tolist()) | set((np.flatnonzero(areas >= KEEP_AREA) + 1).tolist())
    kept_labels.discard(0)
    kept = np.isin(labels, sorted(kept_labels))
    keep = ndimage.binary_dilation(kept, iterations=EDGE) & (alpha > 0) if kept.any() else kept
    dropped_specks = [int(areas[label - 1]) for label in range(1, count + 1) if label not in kept_labels]
    removed = int(((alpha > 0) & ~keep).sum())
    rgba[~keep] = 0
    stats = {'removed_pixels': removed, 'dropped_specks': len(dropped_specks),
             'largest_dropped_speck': max(dropped_specks, default=0)}
    return Image.fromarray(rgba, 'RGBA'), stats


def even_box(box: tuple[int, int, int, int], limit: tuple[int, int]) -> tuple[int, int, int, int]:
    """A box with even edges, so the crop's logical offset is a whole doll pixel."""
    x0, y0, x1, y1 = box
    return x0 - x0 % 2, y0 - y0 % 2, min(limit[0], x1 + x1 % 2), min(limit[1], y1 + y1 % 2)


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


class Writer:
    def __init__(self, check: bool):
        self.check = check
        self.differences: list[str] = []
        self.written: list[str] = []

    def put(self, path: Path, data: bytes):
        old = path.read_bytes() if path.exists() else None
        if old == data:
            return
        if self.check:
            self.differences.append(str(path.relative_to(xeenlib.ROOT)))
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f'.{path.name}.tmp')
        temporary.write_bytes(data)
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
        self.written.append(str(path.relative_to(xeenlib.ROOT)))


def doll_layers(folder: Path, prefix: str, slot: str, where: str) -> dict[int, dict[str, Image.Image]]:
    """Per doll type its poses: {'': weapon pose, 'a': no-weapon pose} (armour) or {'': layer} (helm, boots)."""
    layers: dict[int, dict[str, Image.Image]] = {}
    for doll_type in WEARS[slot]:
        poses = {}
        for suffix in ('', 'a') if slot == 'armor' else ('',):
            path = folder / f'{prefix}v{doll_type + 1}{suffix}.png'
            if path.exists():
                image = Image.open(path)
                if image.size != CANVAS:
                    raise xeenlib.BuildError(f'{where}: {path.name} is {image.size}, not the {CANVAS} doll canvas')
                poses[suffix] = image
        if '' not in poses:
            raise xeenlib.BuildError(f'{where}: no {prefix}v{doll_type + 1}.png')
        layers[doll_type] = poses
    extra = sorted(path.name for path in folder.glob(f'{prefix}v*.png')
                   if path.stem[len(prefix):].lstrip('v').rstrip('a').isdigit()
                   and int(path.stem[len(prefix):].lstrip('v').rstrip('a')) - 1 not in WEARS[slot])
    if extra:
        raise xeenlib.BuildError(f'{where}: doll files for a type that cannot wear a {slot}: {extra}')
    return layers


def install_worn(writer: Writer, report: dict, folder: Path, icon_file: str, doll: str, slot: str, identifier: int,
                 where: str) -> list[list[int]]:
    """One worn armour, helm or boots piece: its icon and its doll layers; returns its doll offsets."""
    name = f'xeen_item_{identifier}'
    icon, icon_stats = clean_alpha(Image.open(folder / icon_file))
    icon = icon.crop(icon.getbbox())
    icon.thumbnail(ICON_BOX[slot], Image.Resampling.LANCZOS)
    writer.put(ICON_ROOT / f'{name}.png', png_bytes(icon))
    report[name] = {'icon': list(icon.size), **{f'icon_{k}': v for k, v in icon_stats.items()}}

    points = [[0, 0] for _ in range(6)]
    for doll_type, poses in doll_layers(folder, doll, slot, where).items():
        cleaned = {suffix: clean_alpha(image) for suffix, image in poses.items()}
        boxes = [image.getbbox() for image, _ in cleaned.values() if image.getbbox()]
        if not boxes:
            raise xeenlib.BuildError(f'{where}: {doll}v{doll_type + 1} is empty')
        box = even_box((min(b[0] for b in boxes), min(b[1] for b in boxes),
                        max(b[2] for b in boxes), max(b[3] for b in boxes)), CANVAS)
        points[doll_type] = [box[0] // TIER, box[1] // TIER]
        for suffix, (image, stats) in cleaned.items():
            layer = f'{name}v{doll_type + 1}{suffix}'
            writer.put(ICON_ROOT / f'{layer}.png', png_bytes(image.crop(box)))
            report[layer] = {'box': list(box), **stats}
    return points


def install(check: bool) -> dict:
    manifest = xeenlib.load_yaml(MANIFEST)
    source_root = xeenlib.ROOT / manifest['source_root']
    writer = Writer(check)
    offsets: dict[int, list[list[int]]] = {}
    report: dict[str, dict] = {}

    for spec in manifest['sets']:
        folder = source_root / spec['folder']
        for slot in SLOTS:
            identifier = item_id(spec['n'], slot)
            offsets[identifier] = install_worn(writer, report, folder, spec[slot]['icon'], spec[slot]['doll'], slot,
                                               identifier, f"armour_art.yml set {spec['n']} {slot}")

    accessory_root = xeenlib.ROOT / manifest['accessories_root']
    for spec in manifest.get('accessories') or []:
        identifier, kind = spec['id'], spec['kind']
        where = f'armour_art.yml accessory {identifier}'
        if kind not in ACCESSORY_KINDS:
            raise xeenlib.BuildError(f'{where}: kind {kind!r} is not one of {ACCESSORY_KINDS}')
        if identifier in offsets or not any(identifier in id_range for id_range in ACCESSORY_ID_RANGES):
            raise xeenlib.BuildError(f'{where}: accessory ids are 12500-12599 and 12700-12899, each once')
        folder = accessory_root / spec['folder']
        if kind in SLOTS:
            offsets[identifier] = install_worn(writer, report, folder, spec['icon'], spec['doll'], kind, identifier,
                                               where)
            continue
        name = f'xeen_item_{identifier}'
        icon, icon_stats = clean_alpha(Image.open(folder / spec['icon']))
        rgba = np.array(icon)
        rgba[:, :, 3][rgba[:, :, 3] >= ICON_OPAQUE] = 255
        icon = Image.fromarray(rgba, 'RGBA')
        icon = icon.crop(icon.getbbox())
        icon.thumbnail(ICON_BOX[kind], Image.Resampling.LANCZOS)
        writer.put(ICON_ROOT / f'{name}.png', png_bytes(icon))
        report[name] = {'icon': list(icon.size), **{f'icon_{k}': v for k, v in icon_stats.items()}}
        if kind not in DOLL_KINDS:
            if spec.get('doll'):
                raise xeenlib.BuildError(f'{where}: a {kind} is not drawn on the paper doll')
            continue
        boxes: dict[int, tuple] = {}
        crops: dict[int, Image.Image] = {}
        for doll_type, poses in doll_layers(folder, spec['doll'], kind, where).items():
            image, stats = clean_alpha(poses[''])
            if not image.getbbox():
                raise xeenlib.BuildError(f"{where}: {spec['doll']}v{doll_type + 1} is empty")
            boxes[doll_type] = even_box(image.getbbox(), CANVAS)
            crops[doll_type] = image.crop(boxes[doll_type])
            report[f'{name}v{doll_type + 1}'] = {'box': list(boxes[doll_type]), **stats}
        points = [[0, 0] for _ in range(6)]
        drawn = CLOAK_DRAWN if kind == 'cloak' else WEARS[kind]
        for doll_type in drawn:
            suffix = 'a' if kind == 'cloak' else ''
            writer.put(ICON_ROOT / f'{name}v{doll_type + 1}{suffix}.png', png_bytes(crops[doll_type]))
            points[doll_type] = [boxes[doll_type][0] // TIER, boxes[doll_type][1] // TIER]
        if kind == 'cloak':
            width = boxes[0][2] - boxes[0][0]
            for doll_type in CLOAK_ON_V1:
                x0, y0, x1, _ = boxes[doll_type]
                points[doll_type] = [((x0 + x1) // 2 - width // 2) // TIER, y0 // TIER]
        offsets[identifier] = points

    header = ('# Generated by tools/xeen/armour_art.py from tools/xeen/armour_art.yml; do not edit.\n'
              '# Paper-doll offsets of the armour ladder (DECISIONS U-20) and the worn accessories (U-21): item id -> '
              '[x, y] per doll type 0-5 in logical doll pixels.\n')
    body = 'schema: xeen.itemDolls.v1\nitems:\n' + ''.join(
        f'  {identifier}: {json.dumps(points)}\n' for identifier, points in sorted(offsets.items()))
    writer.put(DOLL_OFFSETS, (header + body).encode())
    return {'writer': writer, 'report': report}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--check', action='store_true', help='compare without writing')
    parser.add_argument('--report', type=Path, help='write a JSON report of crops and removed pixels')
    arguments = parser.parse_args()
    try:
        result = install(arguments.check)
    except xeenlib.BuildError as error:
        print(f'armour_art: {error}', file=sys.stderr)
        return 1
    writer = result['writer']
    if arguments.report:
        arguments.report.write_text(json.dumps(result['report'], indent=1))
    if arguments.check:
        for path in writer.differences:
            print(f'differs: {path}')
        return 1 if writer.differences else 0
    print(f'armour_art: {len(writer.written)} files written, {len(result["report"])} images')
    return 0


if __name__ == '__main__':
    sys.exit(main())
