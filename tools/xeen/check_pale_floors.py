#!/usr/bin/env python3
"""Floors that glow (D-204, the player's pin DD-19 p2, 2026-11-26: "is the texture of the floor intended?": MM6's
`orair32`, pale mist in a dark frame, laid at 4x on the Hall of Mirages' floor, read as a white floor with a cyan grid,
a missing texture).

Every floor face (its normal pointing up) of every installed Xeen BLV is looked up in the texture masters
(`assets_source/worlds/{xeen,mm6,mm7,mm8}/textures_x4/<texture>.png`). `floor.pale` (error): the master's mean luma
(Rec. 601, 0-255) is LUMA (175) or more, unless the map and texture are kept in `check_pale_floors.yml` with a reason
(snow, cloud planes, sandstone that captures fine; D-100's rendered numbers or a capture path). One line per map and
texture, with the floor area it covers.

  python3 tools/xeen/check_pale_floors.py                  # every installed Xeen BLV; exit 1 on an error
  python3 tools/xeen/check_pale_floors.py --maps xeen_dd19 [--assets ROOT]

The maps are exported with `oymap export` into tools/xeen/check_faces.py's cache.
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_faces  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LUMA = 175.0
WORLDS = ('xeen', 'mm6', 'mm7', 'mm8')
_LUMA = {}


def luma(texture: str) -> float | None:
    if texture not in _LUMA:
        value = None
        for world in WORLDS:
            path = ROOT / 'assets_source' / 'worlds' / world / 'textures_x4' / (texture + '.png')
            if path.exists():
                from PIL import Image, ImageStat
                image = Image.open(path).convert('RGB')
                image.thumbnail((256, 256))
                r, g, b = ImageStat.Stat(image).mean
                value = 0.299 * r + 0.587 * g + 0.114 * b
                break
        _LUMA[texture] = value
    return _LUMA[texture]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--maps', help='comma-separated stems; default every installed Xeen BLV')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'faces_cache'))
    args = parser.parse_args()
    assets = Path(args.assets)
    maps_dir = assets / 'worlds' / 'xeen' / 'maps'
    stems = args.maps.split(',') if args.maps else sorted(p.stem for p in maps_dir.glob('xeen_*.blv'))
    kept_path = Path(__file__).with_name('check_pale_floors.yml')
    kept = {}
    if kept_path.exists():
        for entry in (yaml.safe_load(kept_path.read_text()) or {}).get('kept', []) or []:
            kept[(entry['map'], entry['texture'].lower())] = entry.get('reason', '')
    errors = 0
    for stem in stems:
        path = maps_dir / (stem + '.blv')
        if not path.exists():
            continue
        data = check_faces.export_map(path, assets, Path(args.cache))
        area = defaultdict(float)
        for face in check_faces.faces_of(data):
            if face.normal[2] < 0.7:
                continue
            value = luma(face.texture)
            if value is None or value < LUMA:
                continue
            u, v = check_faces.basis(face.normal)
            flat = [(sum(p[i] * u[i] for i in range(3)), sum(p[i] * v[i] for i in range(3))) for p in face.points]
            area[face.texture] += abs(check_faces.area2(flat))
        for texture, total in sorted(area.items()):
            reason = kept.get((stem, texture))
            if reason is None:
                errors += 1
            print('%s %s floor.pale: %s (luma %d) on %d sq units of floor%s' % (
                stem, 'kept' if reason is not None else 'error', texture, luma(texture), total,
                (' (kept: %s)' % reason) if reason is not None else ''))
    print('%d maps, %d pale floor(s) not kept' % (len(stems), errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
