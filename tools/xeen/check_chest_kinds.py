#!/usr/bin/env python3
"""The Ancients' chest in the Ancients' rooms (D-215 of reviews/D214_D220_DECISION.md; the player's pin DD-16 p1,
2026-11-27: "maybe change the skin of the chest to a more futuristic look", a wooden chest in Corak's Pod).

A chest that stands in a machine room is MM6's Ancient chest, the studio's chest kind `ch5` (the Control Center's);
every other chest keeps its kind. A machine room is a BLV sector in which at least half of the wall face area carries
textures of the Ancients' machine family: names starting `sf`, `sw`, `xa`, `trek` or `gn_mtl`, and `xfgrid` (D-215's
list), and MM7's Lincoln hull set `a1*`-`a3*` (`a` and a digit): DD-16 Corak's Pod, the map of the pin and the first
the decision names, is walled in `a1b`, `a2b`, `a3b` and `a3bs`, which D-215's list left out (no other Xeen BLV uses
the set; D-226).

What is measured, on the built map (`oymap export`) and its scene:
- chests: the scene's `loot_containers` of kind chest; a chest's room is the sector of the highest floor under it; its
  kind is read from the textures of the faces built round it (each studio kind's textures start with the kind's name:
  `ch5frnt`, `7gt002a`), so the check sees the map as it is drawn, not the project; a chest with a skin of its own (a
  sarcophagus, a coffin, a cabinet: no kind's textures) reads as kind `own`;
- a room's walls: the sector's upright drawn faces (portals, invisible faces and the chests' own faces left out), by
  area.

Rules (errors; exit 1):
- `chest.machine_wood`: a chest in a machine room that is not `ch5`. Fix: `kind: ch5` on the chest in the map's
  generator (`chests[].kind` in objects.yml), then rebuild.
- `chest.machine_out`: a `ch5` chest outside a machine room.
- `chest.sunk` (the player's pin DD-17 p1, "clipping": the screen room's chest stood half inside a console): an
  upright face of another solid (a platform, a console, a wall) runs through the chest's box, more than SUNK inside it
  in plan and within its height. The box is the bounds of the chest's own faces; chests turned off the axes are not
  judged. Fix: move the chest clear in the generator (its back may touch a wall, nothing may enter it).

  python3 tools/xeen/check_chest_kinds.py                  # every installed Xeen BLV (assets_dev)
  python3 tools/xeen/check_chest_kinds.py --maps xeen_dd16,xeen_fd04 [--assets ROOT] [--mount STAGE] [--list]
      --list: one line per chest (room, the machine share of its walls, kind), flagged or not
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_arrivals as arrivals  # noqa: E402
import check_faces  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MACHINE = re.compile(r'^(sf|sw|xa|trek|gn_mtl|a[0-9])|^xfgrid$', re.IGNORECASE)
# the studio's chest kinds (openyamm-studio/core/ChestKinds.cpp); the longer names first
KINDS = ['7gt002', 'gt002', 'ch001', 'ch002', 'ch003', 'ch004', 'ch005', 'ch006', 'ch1', 'ch2', 'ch3', 'ch4', 'ch5']
ANCIENT = 'ch5'
SHARE = 0.5
NEAR = 200.0      # a chest's faces lie within this of its place (the widest studio chest is under 256 across)
SUNK = 8.0        # another solid's face this far inside the chest's box is in it
FACE_PORTAL, FACE_INVISIBLE = 0x1, 0x2000


def kind_of(texture: str) -> str | None:
    name = texture.lower()
    return next((k for k in KINDS if name.startswith(k)), None)


def area(points) -> float:
    total = [0.0, 0.0, 0.0]
    for i in range(1, len(points) - 1):
        a = [points[i][k] - points[0][k] for k in range(3)]
        b = [points[i + 1][k] - points[0][k] for k in range(3)]
        total[0] += a[1] * b[2] - a[2] * b[1]
        total[1] += a[2] * b[0] - a[0] * b[2]
        total[2] += a[0] * b[1] - a[1] * b[0]
    return 0.5 * (total[0] ** 2 + total[1] ** 2 + total[2] ** 2) ** 0.5


def floor_sector(geo, faces, point):
    """The sector of the highest floor at or under the point (64 of slack up)."""
    x, y, z = point
    best = None
    for index, (poly, normal) in enumerate(zip(geo.polys, geo.normals)):
        if normal[2] < 0.5 or not (geo.lo[index][0] <= x <= geo.hi[index][0] and geo.lo[index][1] <= y <= geo.hi[index][1]):
            continue
        inside = False
        for e in range(len(poly)):
            x1, y1, x2, y2 = poly[e][0], poly[e][1], poly[(e + 1) % len(poly)][0], poly[(e + 1) % len(poly)][1]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
        if not inside:
            continue
        fz = (geo.ds[index] - normal[0] * x - normal[1] * y) / normal[2]
        face = faces[geo.ids[index]]
        if kind_of(face['texture']):
            continue   # a chest's own lid
        if fz <= z + 64 and (best is None or fz > best[0]):
            best = (fz, face['room'])
    return best[1] if best else None


def own_faces(faces, vertices, at) -> set[int]:
    """The faces of the chest at `at`: the chest-kind face nearest to it (within NEAR) and every chest-kind face joined
    to that one by shared corners (a neighbouring chest of a row shares none)."""
    near = {}
    for index, face in enumerate(faces):
        if not kind_of(face['texture']):
            continue
        pts = [vertices[i] for i in face['vertices']]
        c = [sum(q[k] for q in pts) / len(pts) for k in range(3)]
        if abs(c[0] - at[0]) <= NEAR and abs(c[1] - at[1]) <= NEAR and -64 <= c[2] - at[2] <= NEAR:
            near[index] = ((c[0] - at[0]) ** 2 + (c[1] - at[1]) ** 2, {tuple(round(v) for v in q) for q in pts})
    if not near:
        return set()
    first = min(near, key=lambda i: near[i][0])
    own, corners, grew = {first}, set(near[first][1]), True
    while grew:
        grew = False
        for index, (_, pts) in near.items():
            if index not in own and pts & corners:
                own.add(index)
                corners |= pts
                grew = True
    return own


def crosses(a, b, lo, hi) -> bool:
    """The plan segment a-b passes through the rectangle lo..hi (Liang-Barsky)."""
    t0, t1 = 0.0, 1.0
    for k in range(2):
        d = b[k] - a[k]
        for q, edge in ((-d, a[k] - lo[k]), (d, hi[k] - a[k])):
            if abs(q) < 1e-9:
                if edge < 0:
                    return False
                continue
            t = edge / q
            if q < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return t0 < t1 - 1e-6


def sunk_faces(faces, vertices, own: set[int], box) -> list[int]:
    """The upright faces of other solids that run through the chest's box (SUNK inside it)."""
    lo, hi = box
    if hi[0] - lo[0] <= 2 * SUNK or hi[1] - lo[1] <= 2 * SUNK:
        return []
    inner_lo, inner_hi = (lo[0] + SUNK, lo[1] + SUNK), (hi[0] - SUNK, hi[1] - SUNK)
    out = []
    for index, face in enumerate(faces):
        if index in own or face.get('is_portal') or face['attributes'] & (FACE_PORTAL | FACE_INVISIBLE):
            continue
        normal = face.get('plane_normal') or [0, 0, 65536]
        if abs(normal[2]) > 0.5 * 65536:
            continue
        pts = [vertices[i] for i in face['vertices']]
        if max(q[2] for q in pts) <= lo[2] + SUNK or min(q[2] for q in pts) >= hi[2] - SUNK:
            continue
        along = (-normal[1], normal[0])
        a = min(pts, key=lambda q: q[0] * along[0] + q[1] * along[1])
        b = max(pts, key=lambda q: q[0] * along[0] + q[1] * along[1])
        if crosses(a, b, inner_lo, inner_hi):
            out.append(index)
    return out


def check(path: Path, assets: Path, cache: Path) -> list[dict]:
    """One dict per chest of the map: id, at, sector, share, kind, rule (None when it is right)."""
    scene_path = path.with_suffix('.scene.yml')
    if not scene_path.exists():
        return []
    scene = arrivals.load_yaml(str(scene_path))
    chests = [c for c in (scene.get('loot_containers') or []) if c.get('kind') == 'chest']
    if not chests:
        return []
    data = {'map': check_faces.export_map(path, assets, cache)}
    faces, vertices = data['map']['faces'], data['map']['vertices']
    geo = arrivals.Geometry(data)
    walls: dict[int, list[float]] = {}   # sector -> [machine area, all area]
    for face in faces:
        if face.get('is_portal') or face['attributes'] & (FACE_PORTAL | FACE_INVISIBLE) or kind_of(face['texture']):
            continue
        normal = face.get('plane_normal') or [0, 0, 65536]
        if abs(normal[2]) > 0.5 * 65536 or len(face['vertices']) < 3:
            continue
        size = area([vertices[i] for i in face['vertices']])
        entry = walls.setdefault(face['room'], [0.0, 0.0])
        entry[1] += size
        if MACHINE.search(face['texture']):
            entry[0] += size
    out = []
    for chest in chests:
        p = chest['position']
        at = (float(p['x']), float(p['y']), float(p['z']))
        sector = floor_sector(geo, faces, (at[0], at[1], at[2] + 32))
        machine, total = walls.get(sector, [0.0, 0.0])
        share = machine / total if total else 0.0
        kinds: dict[str, float] = {}
        corners = []
        square = True
        own = own_faces(faces, vertices, at)
        for index in own:
            face = faces[index]
            pts = [vertices[i] for i in face['vertices']]
            kind = kind_of(face['texture'])
            kinds[kind] = kinds.get(kind, 0.0) + area(pts)
            corners += pts
            normal = face.get('plane_normal') or [0, 0, 65536]
            if abs(normal[2]) < 0.2 * 65536 and min(abs(normal[0]), abs(normal[1])) > 0.05 * 65536:
                square = False
        through = []
        if corners and square:
            box = ([min(q[k] for q in corners) for k in range(3)], [max(q[k] for q in corners) for k in range(3)])
            through = sunk_faces(faces, vertices, own, box)
        kind = max(kinds, key=kinds.get) if kinds else 'own'
        rule = None
        if sector is None:
            rule = 'chest.unread'
        elif share >= SHARE and kind != ANCIENT:
            rule = 'chest.machine_wood'
        elif share < SHARE and kind == ANCIENT:
            rule = 'chest.machine_out'
        row = {'map': path.stem, 'id': 'chest:%s' % chest.get('source_name'), 'at': [round(v) for v in at],
               'sector': sector, 'share': share, 'kind': kind}
        out.append(dict(row, rule=rule))
        if through:
            out.append(dict(row, rule='chest.sunk', through=['%d %s' % (i, faces[i]['texture']) for i in through[:4]]))
    return out


def describe(row: dict) -> str:
    text = '%s %s at %s: sector %s, machine walls %.0f %%, kind %s' % (
        row['map'], row['id'], row['at'], row['sector'], 100 * row['share'], row['kind'])
    if row['rule'] == 'chest.machine_wood':
        return '%s %s -> kind: ch5 (D-215)' % (row['rule'], text)
    if row['rule'] == 'chest.sunk':
        return '%s %s -> faces of another solid run through it: %s' % (row['rule'], text, ', '.join(row['through']))
    if row['rule'] == 'chest.machine_out':
        return '%s %s -> not a machine room: its own kind' % (row['rule'], text)
    if row['rule']:
        return '%s %s -> no floor under the chest in the built map' % (row['rule'], text)
    return 'ok ' + text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--mount', help='a stage whose worlds/xeen/maps win over the assets')
    parser.add_argument('--maps', help='comma-separated stems; default every Xeen BLV')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'faces_cache'))
    parser.add_argument('--list', action='store_true', help='one line per chest, flagged or not')
    args = parser.parse_args()
    assets = Path(args.assets)
    dirs = ([Path(args.mount) / 'worlds' / 'xeen' / 'maps'] if args.mount else []) + [assets / 'worlds' / 'xeen' / 'maps']
    stems = args.maps.split(',') if args.maps else sorted(p.stem for p in dirs[-1].glob('xeen_*.blv'))
    stems = [s if s.startswith('xeen_') else 'xeen_' + s for s in stems]
    cache = Path(args.cache) / 'mount' if args.mount else Path(args.cache)
    errors = chests = 0
    for stem in stems:
        path = next((d / (stem + '.blv') for d in dirs if (d / (stem + '.blv')).exists()), None)
        if path is None:
            continue
        for row in check(path, assets, cache):
            chests += row['rule'] != 'chest.sunk'
            if row['rule']:
                errors += 1
            if row['rule'] or args.list:
                print(describe(row))
    print('%d maps, %d chests, %d error(s)' % (len(stems), chests, errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
