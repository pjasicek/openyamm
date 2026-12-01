#!/usr/bin/env python3
"""Nothing stands in a doorway (F91 of reviews/PLAYER_FEEDBACK_20261130.md, the player's pin XD-19 p2: "why is the
lighter standing there?", a standing brazier 96 inside the middle of the Demons' quarters' only door).

The user's rule (2026-11-20, lanes/README.md "Props and dressing"): no prop may block a door, a doorway, a passage or
the walking line between them. `oymap audit`'s `dressing.door` and `dressing.doorway` hold it for containers (barrels,
sacks, crates) only, and its walking line needs two openings in a room: a set piece (a brazier, a statue, a pillar, a
fire) in front of a dead-end room's only door passed. This check holds the door rule for every blocking floor
decoration of the Xeen indoor maps.

What is measured, on the built map (`oymap export`):
- openings: the BLV's portal faces merged per pair of sectors and plane (tools/xeen/check_monster_fit.py Openings);
  only wall openings a walker can use from the decoration's side (their foot within a step of a floor there), at
  least WAY wide and HIGH high (a window or a slit is not a way); an opening has a door when a door leaf lies in it;
- blocking floor decorations: the map's entities whose row blocks movement as the game reads it (radius and height
  over 0, not MoveThrough or DontDraw: IndoorWorldRuntime::decorationMovementColliders) and that stand on a floor
  (their foot within a step of the floor under them: a sconce, a chandelier or a hung cage is not on the way; the
  standing torch `flamb00`, which the other prop checks take for a hung one by its name, is), not wall-mounted by
  their model binding, not in the studio's list of hanging decorations, not plants;
- a decoration stands in a doorway when its centre lies in front of the opening, on its floor, nearer than DEPTH
  (192 with a door leaf, 320 without: the audit's numbers for containers) to the opening's plane, and sideways within
  the opening's own width. It blocks the doorway when its body (its collision circle) leaves less than FREE (128,
  the audit's walking-line number; a monster's capped body is 120 wide, the party's 74) on both sides, measured two
  ways: from the body to each jamb of the opening (a brazier 96 inside the middle of a 192 door leaves 106 to each
  jamb), and from the body along the opening's wall direction to the first wall of its own room on each side (a rock
  in a tunnel as wide as its mouth). A pile of bones at one jamb with the rest of the doorway free, or a stalagmite
  300 inside a wide cave room, is not in the way.
- a niche is not a doorway: a decoration whose own sector has that opening as its only one and a floor under
  NICHE (a hearth's or a forge's alcove holding its fire) is where it belongs.

Rule (error; exit 1): `doorway.blocked`. Fix: move the decoration out of the doorway's span, beside it or along the
wall, in the map's generator. Sites looked at and kept are listed in KEPT with their reason.

Warning (printed, exit unchanged; D-235): `doorway.pinched`, a decoration of radius PINCH_RADIUS (24) or more whose
centre stands within its radius plus FREE (128) of the opening's plane, inside its span, and leaves under FREE on one
side: not blocked, but at the doorway's mouth (the indoor twin of DRESSING.md's outdoor rule "any other floor prop of
radius 24 or more within its radius plus 128 in front of a house door"). Fix: move it in the map's generator at the
map's next rebuild (no rebuild for this alone); the sites waiting for their map's rebuild are PINCHED_LATER, a line
that no longer matches is named for deletion. `--all` also lists the decorations that stand in a doorway's span and
leave a side free (`doorway.beside`, not a finding).

  python3 tools/xeen/check_doorway_clear.py                    # every installed Xeen BLV (assets_dev)
  python3 tools/xeen/check_doorway_clear.py --maps xeen_xd19 [--assets ROOT] [--mount STAGE] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_arrivals as arrivals  # noqa: E402
import check_monster_fit as fit  # noqa: E402
from check_prop_overlap import PLANT_WORDS, model_bindings  # noqa: E402
from check_props_support import read_table  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEPTH_DOOR = 192.0      # in front of a door leaf's opening (dressing.door)
DEPTH_OPEN = 320.0      # in front of an open doorway (dressing.doorway)
WAY, HIGH = 96.0, 160.0  # an opening narrower or lower than this is no way for the party
FREE = 128.0            # a side of the doorway narrower than this beside the decoration is no way round it
NICHE = 100000.0        # a one-opening sector with less floor than this is a niche (about 316 square)
PINCH_RADIUS = 24.0     # D-235: doorway.pinched counts decorations of this radius or more
# (map stem, decoration name) -> reason
KEPT: dict[tuple[str, str], str] = {}
# D-235 (2026-12-01): doorway.pinched sites the map lanes (A7/A8) handle at each map's next rebuild, in its generator.
# (map stem, decoration name) -> what to do; delete the line when the warning no longer names the site.
PINCHED_LATER: dict[tuple[str, str], str] = {
    ('xeen_xd01', 'shaft_trash'): 'clutter (trash heap, 25 free): move it away from the mouth',
    ('xeen_xd02', 'blue_grotto_108'): 'set piece (Memory Crystal by the grotto pool, 34 free beside a door): move '
                                      'it or keep it in KEPT with a line, the lane\'s call',
    ('xeen_xd02', 'foot_drift_37'): 'clutter (rock, 75 free): move it away from the mouth',
    ('xeen_xd03', 'stalagmite_3'): 'clutter (stalagmite, 103 free): move it away from the mouth',
    ('xeen_xd03', 'flambeau_far_2'): 'set piece (standing torch inside the jamb of a 768-wide arch, 120 free): '
                                     'fine to keep; give it a KEPT line at the rebuild',
    ('xeen_xd27', 'ledge_skull'): 'clutter (skull, 108 free): move it away from the mouth',
}


def solid_rows(assets: Path) -> dict[int, dict]:
    """decoration_list_id -> the rows that block movement in the game (name, hint, radius, height)."""
    rows = {}
    for table in (assets / 'engine' / 'data_tables' / 'decoration_data.txt',
                  assets / 'worlds' / 'xeen' / 'models' / 'decoration_data.txt'):
        if not table.exists():
            continue
        for cells in read_table(table):
            if len(cells) < 12 or not cells[0].strip().isdigit():
                continue
            radius, height = float(cells[4] or 0), float(cells[5] or 0)
            if radius <= 0 or height <= 0 or 'MoveThrough' in cells[11] or 'DontDraw' in cells[11]:
                continue
            if 'party start' in (cells[1] + ' ' + cells[2]).lower():
                continue
            rows[int(cells[0]) - 1] = {'name': cells[1].strip(), 'hint': cells[2].strip(), 'radius': radius,
                                       'height': height}
    return rows


def side_room(vertices, faces, p, direction, z) -> float:
    """How far a level ray from p (plan) along `direction` runs before an upright drawn face that spans height z."""
    best = float('inf')
    for face in faces:
        if face.get('is_portal') or face['attributes'] & 0x2001:
            continue
        normal = face.get('plane_normal') or [0, 0, 65536]
        if abs(normal[2]) > 0.5 * 65536 or len(face['vertices']) < 3:
            continue
        pts = [vertices[i] for i in face['vertices']]
        if not (min(q[2] for q in pts) <= z <= max(q[2] for q in pts)):
            continue
        n = np.array([normal[0], normal[1]], float)
        n /= max(np.linalg.norm(n), 1e-9)
        t = np.array([-n[1], n[0]])
        ext = [float(np.array(q[:2], float) @ t) for q in pts]
        a = np.array(pts[0][:2], float)
        denom = float(direction @ n)
        if abs(denom) < 1e-6:
            continue
        dist = float((a - p) @ n) / denom
        if dist <= 0 or dist >= best:
            continue
        hit = p + direction * dist
        if min(ext) - 1 <= float(hit @ t) <= max(ext) + 1:
            best = dist
    return best


def check_map(stem: str, assets: Path, mount: str | None, cache: str | None, rows) -> list[dict]:
    data = fit.export(stem, str(assets), mount, cache)
    m = data['map']
    faces = m['faces']
    geo = arrivals.Geometry(data)
    openings = [o for o in fit.Openings(data).list
                if o['kind'] == 'wall' and o['width'] >= WAY and o['height'] >= HIGH]
    maps = (Path(mount) / 'worlds' / 'xeen' / 'maps') if mount else assets / 'worlds' / 'xeen' / 'maps'
    sidecar = maps / (stem + '.studio.yml')
    if not sidecar.exists():
        sidecar = assets / 'worlds' / 'xeen' / 'maps' / (stem + '.studio.yml')
    hanging = set()
    if sidecar.exists():
        for line in sidecar.read_text().splitlines():
            if line.startswith('hanging_decorations:'):
                hanging = {int(v) for v in re.findall(r'\d+', line.split(':', 1)[1])}
    bindings = model_bindings(assets, stem)
    ways = {}
    for o in openings:
        for r in o['rooms']:
            ways[r] = ways.get(r, 0) + 1
    floor_area = {}
    for index, normal in enumerate(geo.normals):
        if normal[2] > 0.5:
            poly = geo.polys[index]
            twice = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1]
                        for k in range(len(poly)))
            room = faces[geo.ids[index]]['room']
            floor_area[room] = floor_area.get(room, 0.0) + abs(twice) / 2
    out = []
    for number, entity in enumerate(m.get('entities') or []):
        if number in hanging:
            continue
        name = entity.get('name', '')
        kind = rows.get(entity.get('decoration_list_id', -1))
        if kind is None:
            continue
        binding = bindings.get(kind['name'].lower())
        if binding is not None and (binding.get('mount') == 'wall' or binding.get('swing')):
            continue
        words = f"{kind['name']} {kind['hint']} {Path(str((binding or {}).get('model') or '')).stem}".lower()
        if PLANT_WORDS.search(words):
            continue
        x, y, z = (float(v) for v in entity['position'])
        under = fit.floor_room(geo, faces, [x, y, z + 32])
        if not under:
            continue
        floor_z, room = under
        if z - floor_z > fit.STEP:      # stands on furniture, a shelf or a ledge: not on the way
            continue
        for o in openings:
            if room not in o['rooms'] or not (o['zmin'] - fit.STEP <= floor_z <= o['zmin'] + fit.STEP):
                continue
            a, b = (np.array(p, float) for p in o['seg'])
            along = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            p = np.array([x, y])
            s = float((p - a) @ along)                      # along the opening, from its first jamb
            depth = abs(float((p - a) @ np.array([-along[1], along[0]])))
            limit = DEPTH_DOOR if o['door'] else DEPTH_OPEN
            if depth >= limit or abs(s - o['width'] / 2) > o['width'] / 2:
                continue
            if not fit.walk_foot(geo, faces, o, room):
                continue
            if ways.get(room, 0) <= 1 and floor_area.get(room, 0.0) < NICHE:
                continue
            jambs = (float(np.linalg.norm(p - a)) - kind['radius'], float(np.linalg.norm(p - b)) - kind['radius'])
            walls = tuple(side_room(m['vertices'], faces, p, d, floor_z + 60) - kind['radius'] for d in (-along, along))
            free = jambs if max(jambs) < FREE or max(walls) >= FREE else walls
            free = (max(0.0, free[0]), max(0.0, free[1]))
            if max(free) < FREE:
                rule = 'doorway.blocked'
            elif kind['radius'] >= PINCH_RADIUS and depth < kind['radius'] + FREE and min(free) < FREE:
                rule = 'doorway.pinched'
            else:
                rule = 'doorway.beside'
            out.append({'map': stem, 'rule': rule,
                        'name': name, 'kind': kind['name'], 'hint': kind['hint'],
                        'radius': kind['radius'], 'at': [round(v) for v in (x, y, z)], 'sector': room,
                        'opening': {'centre': [round(float(v)) for v in o['centre']], 'width': round(o['width']),
                                    'height': round(o['height']), 'door': bool(o['door']), 'rooms': list(o['rooms'])},
                        'depth': round(depth), 'off_middle': round(abs(s - o['width'] / 2)),
                        'free': [round(free[0]), round(free[1])],
                        'kept': KEPT.get((stem, name)), 'later': PINCHED_LATER.get((stem, name))})
            break
    return out


def describe(r: dict) -> str:
    o = r['opening']
    text = ('%s %s: %s (%s %s, radius %d) at %s stands %d in front of the %s at %s (%d wide, sectors %s), %d off its '
            'middle: %d and %d free beside it' % (
                r['map'], r['rule'], r['name'], r['kind'], r['hint'], r['radius'], r['at'], r['depth'],
                'door' if o['door'] else 'open doorway', o['centre'], o['width'], o['rooms'], r['off_middle'],
                min(r['free'][0], 9999), min(r['free'][1], 9999)))
    if r['rule'] == 'doorway.pinched':
        text = 'warning ' + text + (' [next rebuild: %s]' % r['later'] if r['later']
                                    else ' [new: not in PINCHED_LATER]')
    return text + (' [kept: %s]' % r['kept'] if r['kept'] else '')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--mount', help='a stage whose worlds/xeen/maps win over the assets')
    parser.add_argument('--maps', help='comma-separated stems; default every Xeen BLV with a scene')
    parser.add_argument('--cache', help='directory to keep the oymap exports in')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--all', action='store_true', help='also list doorway.beside (not an error)')
    args = parser.parse_args()
    assets = Path(args.assets).resolve()
    maps_dir = assets / 'worlds' / 'xeen' / 'maps'
    stems = ([s if s.startswith('xeen_') else 'xeen_' + s for s in args.maps.split(',') if s]
             if args.maps else sorted(p.stem for p in maps_dir.glob('xeen_*.blv')))
    rows = solid_rows(assets)
    results = []
    for stem in stems:
        results += check_map(stem, assets, args.mount, args.cache, rows)
    blocked = [r for r in results if r['rule'] == 'doorway.blocked']
    errors = [r for r in blocked if not r['kept']]
    pinched = [r for r in results if r['rule'] == 'doorway.pinched' and not r['kept']]
    shown = results if args.all else blocked + pinched
    if args.json:
        print(json.dumps(shown, indent=1))
        return 1 if errors else 0
    for r in shown:
        print(describe(r))
    found = {(r['map'], r['name']) for r in pinched}
    for stem, name in sorted(set(PINCHED_LATER) - found):
        if stem in stems:
            print('warning doorway.pinched: %s %s no longer pinches its doorway: drop its PINCHED_LATER line' % (
                stem, name))
    print('%d maps, %d decoration(s) blocking a doorway, %d kept, %d pinching one (warning, %d listed for the next '
          'rebuild), %d beside a jamb' % (
              len(stems), len(errors), len(blocked) - len(errors), len(pinched),
              sum(1 for r in pinched if r['later']), len(results) - len(blocked) - len(pinched)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
