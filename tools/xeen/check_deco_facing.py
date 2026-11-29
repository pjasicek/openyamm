#!/usr/bin/env python3
"""Statues that look at the wall (F83, the player's pin DD-12 p3, 2026-11-26: "is there a reason why the statues are
looking at the wall": Alamar's four statues on plinths along the east wall of DD-12's fifth level, placed without a
`facing`, so they faced east, into the wall a plinth's width away).

A decoration with a front (the statue rows in FRONTED) faces along its entity `facing` (degrees anticlockwise from +x,
the studio's `decorations[].facing`). From a point 128 over its foot (over a basin's kerb) a level ray runs ahead and one behind; the
first drawn face each meets (portals and invisible faces are passed) gives the room ahead and behind. `deco.faces_wall`
(error): less than NEAR ahead while behind there is at least twice as much room and more than NEAR: the statue stands
with its face to a wall and its back to the room. A statue in a niche or against a wall facing out has the wall behind.

  python3 tools/xeen/check_deco_facing.py                 # every installed Xeen BLV (assets_dev); exit 1 on an error
  python3 tools/xeen/check_deco_facing.py --maps xeen_dd12 [--assets ROOT] [--mount STAGE]

The maps are exported with `oymap export` into tools/xeen/check_faces.py's cache.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_faces  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
# decoration_data.txt InternalName of the decorations whose model has a front (statues and figures)
FRONTED = {'7dec55', '7dec54', 'dec01', 'dec95'}   # sta1a, MM6's fountain, is round: no front
NEAR = 256.0


def decoration_names(assets: Path) -> dict[int, str]:
    """decoration_list_id -> InternalName (the list id is the table's row number - 1)."""
    names = {}
    for path in (assets / 'engine' / 'data_tables' / 'decoration_data.txt',
                 assets / 'worlds' / 'xeen' / 'models' / 'decoration_data.txt'):
        if not path.exists():
            continue
        for line in path.read_text(encoding='latin-1').splitlines():
            parts = line.split('\t')
            if len(parts) > 1 and parts[0].strip().isdigit():
                names[int(parts[0]) - 1] = parts[1].strip().lower()
    return names


def ray_distance(faces, origin, direction) -> float:
    best = math.inf
    for face in faces:
        n = face.normal
        denominator = sum(n[axis] * direction[axis] for axis in range(3))
        if abs(denominator) < 1e-9:
            continue
        t = -(sum(n[axis] * origin[axis] for axis in range(3)) + face.d) / denominator
        if t <= 1.0 or t >= best:
            continue
        point = [origin[axis] + direction[axis] * t for axis in range(3)]
        ax = max(range(3), key=lambda i: abs(n[i]))
        i, j = [k for k in range(3) if k != ax]
        inside = False
        poly = face.points
        for k in range(len(poly)):
            x1, y1 = poly[k][i], poly[k][j]
            x2, y2 = poly[k - 1][i], poly[k - 1][j]
            if (y1 > point[j]) != (y2 > point[j]) and point[i] < (x2 - x1) * (point[j] - y1) / (y2 - y1) + x1:
                inside = not inside
        if inside:
            best = t
    return best


def check(path: Path, assets: Path, cache: Path, names: dict[int, str]) -> list[str]:
    data = check_faces.export_map(path, assets, cache)
    faces = check_faces.faces_of(data)
    found = []
    for entity in data.get('entities', []):
        name = names.get(entity['decoration_list_id'], '')
        if name not in FRONTED:
            continue
        x, y, z = entity['position']
        angle = math.radians(entity.get('facing') or 0)
        ahead = (math.cos(angle), math.sin(angle), 0.0)
        origin = (x, y, z + 128)
        front = ray_distance(faces, origin, ahead)
        back = ray_distance(faces, origin, tuple(-c for c in ahead))
        if front < NEAR and back > NEAR and back >= 2 * front:
            found.append('%s error deco.faces_wall: %s (%s) at %s facing %s: a wall %d ahead, %s behind' % (
                path.stem, entity['name'], name, entity['position'], entity.get('facing') or 0, front,
                'open' if back == math.inf else '%d' % back))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--mount', help='a stage whose worlds/xeen/maps win over the assets')
    parser.add_argument('--maps', help='comma-separated stems; default every Xeen BLV')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'faces_cache'))
    args = parser.parse_args()
    assets = Path(args.assets)
    dirs = ([Path(args.mount) / 'worlds' / 'xeen' / 'maps'] if args.mount else []) + [assets / 'worlds' / 'xeen' / 'maps']
    stems = args.maps.split(',') if args.maps else sorted(p.stem for p in dirs[-1].glob('xeen_*.blv'))
    names = decoration_names(assets)
    cache = Path(args.cache) / 'mount' if args.mount else Path(args.cache)
    errors = 0
    for stem in stems:
        path = next((d / (stem + '.blv') for d in dirs if (d / (stem + '.blv')).exists()), None)
        if path is None:
            continue
        for line in check(path, assets, cache, names):
            print(line)
            errors += 1
    print('%d maps, %d statue(s) facing a wall' % (len(stems), errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
