#!/usr/bin/env python3
"""Slots between solid props narrower than the monsters that walk there (F104 of the 2026-12-17 player review,
output/pins_fb/p11_20261217/xeen_findings.md: "they are stuck. The props get them stuck.").

XD-03 p095: a Cave Spider (body 109, met at the level's 60) chasing the party through the geode grotto walked into the
slot between stalagmite_3 and geode_glow_2, 116 clear between their collision cylinders (radius 52 each) where its body
needs 120, and stood wedged at the slot's mouth touching both, out of its reach of the party, turn after turn
(tests/scenarios/xeen/xd03_spider_geode_slot.yml). No engine rule takes a walker round a pair of round colliders
standing closer than its body (D-208's detour is a collider beside a wall), so the layout is fixed instead.

  slot.props  error    indoors, two solid props whose collision cylinders leave a clear gap of at least 8 (nearer
                       they touch: a closed group) but under the diameter of the widest walking monster that can come
                       there, open at both ends (floor at the same height on both sides, no wall across, no third
                       prop there), so a walker's way can lead into it. Props on a table or shelf are left out
  slot.props  warning  the same outdoors (no third prop or building at the ends): D-209's slide takes an outdoor walker
                       round a decoration on the side it stands, and it got an Orc through D2's mushroom stand (32
                       clear, tests/scenarios/xeen/outdoor_actor_d2_mushrooms.yml), so these are for the record
                       (`--outdoor-errors` makes them errors)
  slot.wall   warning  indoors, a solid prop whose cylinder stands closer than that diameter to a wall, open along
                       the wall at both ends and on its other side; D-208's detour takes walkers round its far side,
                       so this is for the record (and `--wall-errors` makes it an error)

The engine's rules measured here:
- a decoration collides as a cylinder of its decoration_data.txt radius and height when both are over 0 and it is not
  MoveThrough or DontDraw (IndoorWorldRuntime::decorationMovementColliders, the outdoor decoration colliders); hung and
  wall-mounted ones are left out as check_prop_overlap.py does;
- a walker's body indoors is its own radius (the scene actor's, else its descriptor's) met at the world's
  `actorMovement.levelRadiusLimit` (60 in Xeen, D-32); outdoors every walker collides at 40
  (OutdoorWorldRuntime.cpp OeNonFlyingActorRadius, D-209). Fliers pass over floor props and are not counted;
- the monsters that can come to a slot: every hostile placed actor (hidden and friendly-at-load ones too, as
  check_monster_fit.py) within its leash plus 256 of the slot, or within REACH (4,096) when it has no leash, and every
  spawn marker within REACH by the widest walking row its slot can roll (check_arrivals.hostiles).

A fix moves one prop of the pair (its generator or L4 line is printed: indoor ids are the L4 `deco:` ids, outdoor props
are named by the sketch `thing:` or `scatter:` that placed them) so the gap is 0 (touching, a closed group) or at least
the diameter plus SLACK. A deliberate slot goes in check_prop_slots_allow.yml with its reason.

Usage:
  tools/xeen/check_prop_slots.py [--assets ROOT] [--maps xeen_xd03,xeen_x1] [--cache DIR] [--json FILE]
                                 [--errors-only] [--wall-errors] [--outdoor-errors] [--verbose]

Indoor maps are read through `oymap export` (cached, as check_prop_overlap.py), outdoor maps from their scene. Exit 1
on any error.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_arrivals as arrivals  # noqa: E402
from check_monster_fit import body_of_row, descriptors, load_limit  # noqa: E402
from check_prop_overlap import (Walls, circle, floor_height, model_bindings, point_in,  # noqa: E402
                                wall_profile)
from check_props_support import HANG_WORDS, ROOT, Faces, decoration_kinds, export_map  # noqa: E402

OUTDOOR_WALKER_RADIUS = 40.0   # OeNonFlyingActorRadius
REACH = 4096.0                 # an unleashed monster or a spawn marker comes this far after the party
LEASH_SLACK = 256.0            # a leashed post reaches its leash plus this
SLACK = 8.0                    # a gap this much over the body passes cleanly
STEP = 56.0                    # floor height difference a walker steps over (check_monster_fit STEP)
WALL_MIN = 8.0                 # a prop nearer a wall than this stands against it (no slot)
CLOSED = 8.0                   # two props nearer than this touch (check_prop_overlap's TOLERANCE): a closed group
CLOSE_BELOW = 24.0             # a slot narrower than this is closed rather than opened in the suggestion
FURNITURE = 200.0              # a floor this far under a prop's own floor is the room under a table or shelf
ALLOW = Path(__file__).resolve().parent / 'check_prop_slots_allow.yml'
LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)


def gap_verdict(distance: float, ra: float, rb: float, body: float) -> tuple[str, float]:
    """('slot' | 'closed' | 'open', gap) of two cylinders' clear gap against a body radius.

    >>> gap_verdict(220.5, 52, 52, 60)        # XD-03 p095: stalagmite_3 and geode_glow_2, the Cave Spider
    ('slot', 116.5)
    >>> gap_verdict(240.0, 52, 52, 60)        # moved 20 apart: 136 clear, the 120 body passes
    ('open', 136.0)
    >>> gap_verdict(100.0, 52, 52, 60)        # drawn into each other: a closed group, no way through
    ('closed', -4.0)
    >>> gap_verdict(108.5, 52, 52, 60)        # touching
    ('closed', 4.5)
    >>> gap_verdict(180.0, 52, 52, 40)        # outdoors (walkers at 40): 76 clear under 80
    ('slot', 76.0)
    """
    gap = distance - ra - rb
    if gap < CLOSED:
        return 'closed', gap
    return ('slot' if gap < 2.0 * body else 'open'), gap


def load_allow(path: Path) -> list:
    """The kept slots (`allow`, level 'kept') and the slots left for their map's next rebuild (`pending`, level
    'pending', F104 2026-12-17: the dungeons this round did not rebuild), one list, each entry marked by its list."""
    if not path.exists():
        return []
    data = yaml.load(path.read_text(), Loader=LOADER) or {}
    return [dict(e, list='allow') for e in data.get('allow') or []] + \
        [dict(e, list='pending') for e in data.get('pending') or []]


def allowed(allow: list, stem: str, things: list) -> tuple:
    """(list, reason) of the entry naming this pair on this map, or ('', '')."""
    for entry in allow:
        if entry.get('map') == stem and sorted(entry.get('things') or []) == sorted(things):
            return entry['list'], entry.get('reason') or entry.get('until') or entry['list']
    return '', ''


# ------------------------------------------------------------------------------------------------ props

def prop_kind(kinds, name: str, list_id: int):
    by_id, by_name = kinds
    row = by_name.get(name.strip().lower(), list_id)
    return by_id.get(row) or by_id.get(list_id)


def solid(kind, binding, name: str) -> bool:
    if kind is None or not kind['blocks'] or kind['height'] <= 0:
        return False
    if any(word in name.lower() for word in HANG_WORDS):
        return False
    return not (binding is not None and (binding.get('mount') == 'wall' or binding.get('swing')))


def indoor_props(path: Path, assets: Path, cache: Path, kinds):
    data = export_map(path, assets, cache)
    bindings = model_bindings(assets, path.stem)
    hanging = set()
    sidecar = path.with_suffix('.studio.yml')
    if sidecar.exists():
        for line in sidecar.read_text().splitlines():
            if line.startswith('hanging_decorations:'):
                hanging = {int(v) for v in re.findall(r'\d+', line.split(':', 1)[1])}
    props = []
    for number, entity in enumerate(data['map'].get('entities') or []):
        if number in hanging:
            continue
        name = entity.get('name', '')
        kind = prop_kind(kinds, name, entity.get('decoration_list_id', -1))
        binding = bindings.get(kind['name'].lower()) if kind else None
        if not solid(kind, binding, name):
            continue
        x, y, z = entity['position']
        props.append({'id': name or f"{kind['name']}@{x},{y}", 'deco': kind['name'], 'x': float(x), 'y': float(y),
                      'z': float(z), 'top': float(z) + kind['height'], 'radius': kind['radius']})
    return data, props


def on_furniture(faces: Faces, prop) -> bool:
    """A prop on a table, a shelf or a counter: another floor lies under its own within FURNITURE (no walker
    stands up there)."""
    heights = faces.floor_heights(prop['x'], prop['y'])
    own = [h for h in heights if abs(h - prop['z']) <= STEP]
    return bool(own) and any(max(own) - FURNITURE <= h < max(own) - STEP for h in heights)


def outdoor_props(scene: dict, kinds):
    props = []
    for entity in scene.get('entities') or []:
        name = entity.get('name', '')
        kind = prop_kind(kinds, name, entity.get('decoration_list_id', -1))
        if not solid(kind, None, name):
            continue
        p = entity['position']
        props.append({'id': f"{name}@{p['x']},{p['y']}", 'deco': kind['name'], 'x': float(p['x']),
                      'y': float(p['y']), 'z': float(p['z']), 'top': float(p['z']) + kind['height'],
                      'radius': kind['radius']})
    return props


# ------------------------------------------------------------------------------------------------ bodies

def walking_bodies(world, desc, limit, scene, stem, fname, blv_spawns, indoor):
    """(x, y, radius, reach, label) of every walker that can chase the party on the map."""
    actors = {a['actor_index']: a for a in (scene.get('initial_state') or {}).get('actors') or []}
    out = []
    for h in arrivals.hostiles(world, scene, fname, blv_spawns, hidden=True, peaceful=True):
        if h['id'].startswith('actor '):
            a = actors.get(int(h['id'].split()[1]), {})
            _, rr, fly = body_of_row(world, desc, h['monster'])
            if fly or h.get('immobile'):
                continue
            radius = float(a.get('radius') or rr)
            leash = float(h.get('leash') or 0.0)
            reach = leash + LEASH_SLACK if leash > 0 else REACH
            label = f"{h['name']} ({h['monster']}, {h['id']})"
        else:
            walkers = [(body_of_row(world, desc, m), m) for m in h['rows']]
            walkers = [(b, m) for b, m in walkers if not b[2]]
            if not walkers:
                continue
            (_, radius, _), mid = max(walkers, key=lambda w: w[0][1])
            reach = REACH + float(h.get('spread') or 0)
            label = f"{world.names.get(mid, '?')} ({mid}, {h['id']} slot {h['monster']})"
        radius = min(radius, limit) if indoor else OUTDOOR_WALKER_RADIUS
        out.append((h['at'][0], h['at'][1], radius, reach, label))
    return out


def widest_body(bodies, x, y):
    best = None
    for bx, by, radius, reach, label in bodies:
        if math.hypot(bx - x, by - y) <= reach + radius and (best is None or radius > best[0]):
            best = (radius, label)
    return best


# ------------------------------------------------------------------------------------------------ sources

class Sources:
    """Where a prop is placed: the L4 decoration id and the brief/generator lines that spell it (indoors), or the
    sketch thing or scatter that placed it (outdoors)."""

    def __init__(self, world, stem):
        self.world = world
        self.stem = stem
        self.key = stem.removeprefix('xeen_')
        self.sketch = arrivals.load_yaml(str(ROOT / 'devdocs' / 'xeen' / 'briefs' / self.key / 'L4' / 'sketch.yml'))

    def indoor(self, prop) -> str:
        lines = self.world.find_sources(int(round(prop['x'])), int(round(prop['y'])), [self.stem])
        where = ', '.join(lines[:3]) if lines else 'no source line spells it'
        return f"deco:{prop['id']} ({where})"

    def outdoor(self, prop) -> str:
        cx, cy = prop['x'] / 512.0 + 64, 64 - prop['y'] / 512.0
        for thing in self.sketch.get('things') or []:
            at = thing.get('at')
            if isinstance(at, list) and len(at) >= 2 and abs(at[0] - cx) < 0.05 and abs(at[1] - cy) < 0.05:
                return f"{thing.get('id')} at cell [{cx:.2f}, {cy:.2f}]"
        for section in self.sketch.values():
            if not isinstance(section, list):
                continue
            for entry in section:
                if not isinstance(entry, dict) or entry.get('decoration', '').lower() != prop['deco'].lower():
                    continue
                poly = entry.get('polygon')
                if poly and point_in([tuple(p) for p in poly], cx, cy):
                    return f"{entry.get('id')} (decoration {prop['deco']}) at cell [{cx:.2f}, {cy:.2f}]"
        return f"{prop['deco']} at cell [{cx:.2f}, {cy:.2f}] (no sketch entry found)"


# ------------------------------------------------------------------------------------------------ the check

def pair_candidates(props, reach):
    cell = 512.0
    grid = defaultdict(list)
    for index, p in enumerate(props):
        grid[(int(p['x'] // cell), int(p['y'] // cell))].append(index)
    for index, p in enumerate(props):
        gx, gy = int(p['x'] // cell), int(p['y'] // cell)
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                for other in grid.get((gx + ox, gy + oy), ()):
                    if other <= index:
                        continue
                    q = props[other]
                    if math.hypot(p['x'] - q['x'], p['y'] - q['y']) <= p['radius'] + q['radius'] + reach:
                        yield p, q


def check_map(path: Path, assets: Path, cache: Path, kinds, world, desc, limit, allow, wall_errors=False,
              outdoor_errors=False):
    stem = path.stem
    indoor = path.suffix == '.blv'
    scene = arrivals.load_yaml(str(path.with_suffix('.scene.yml')))
    faces = None
    walls = None
    bmodels = []
    if indoor:
        data, props = indoor_props(path, assets, cache, kinds)
        m = data['map']
        vertices = m['vertices']
        faces = Faces()
        for face in m['faces']:
            points = [tuple(vertices[i]) for i in face['vertices'] if i < len(vertices)]
            faces.add(points, face['plane_normal'], face['texture'], face.get('cog_triggered', 0),
                      face.get('cog_triggered', 0) or None, portal=face.get('is_portal', False))
        numbering, kept = {}, 0
        for index, face in enumerate(m['faces']):
            if len(face['vertices']) >= 3:
                numbering[index] = kept
                kept += 1
        door_faces = {numbering[f] for door in data.get('doors') or [] for f in door.get('faces') or []
                      if f in numbering}
        walls = Walls(faces, door_faces)
        blv_spawns = m.get('spawns') or []
        props = [p for p in props if not on_furniture(faces, p)]
    else:
        props = outdoor_props(scene, kinds)
        blv_spawns = []
        bmodels = [(b['min'], b['max']) for b in export_map(path, assets, cache)['map'].get('bmodels') or []]
    bodies = walking_bodies(world, desc, limit, scene, stem, path.name, blv_spawns, indoor)
    widest = max((b[2] for b in bodies), default=0.0)
    sources = Sources(world, stem)
    findings = []
    if widest <= 0.0:
        return findings, props, bodies

    def in_building(x, y, z):
        return any(lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] - 64 <= z <= hi[2] for lo, hi in bmodels)

    def where(p):
        return sources.indoor(p) if indoor else sources.outdoor(p)

    def add(level, check, at, text, things, gap, body):
        listed, reason = allowed(allow, stem, things)
        tag = {'allow': 'kept', 'pending': 'pending'}.get(listed, '')
        findings.append({'map': stem, 'level': tag if tag and level == 'error' else (tag or level), 'check': check,
                         'at': [round(v) for v in at], 'text': text + (f' [{tag}: {reason}]' if tag else ''),
                         'things': things, 'gap': round(gap, 1), 'body': round(2 * body)})

    # 1. Prop pairs.
    for a, b in pair_candidates(props, 2.0 * widest):
        if b['z'] >= a['top'] - 4 or a['z'] >= b['top'] - 4:      # stacked or at different heights
            continue
        distance = math.hypot(a['x'] - b['x'], a['y'] - b['y'])
        if distance < 2.0:                                         # a composite drawn as one thing
            continue
        gx = a['x'] + (b['x'] - a['x']) * (a['radius'] + (distance - a['radius'] - b['radius']) / 2) / distance
        gy = a['y'] + (b['y'] - a['y']) * (a['radius'] + (distance - a['radius'] - b['radius']) / 2) / distance
        found = widest_body(bodies, gx, gy)
        if found is None:
            continue
        body, label = found
        verdict, gap = gap_verdict(distance, a['radius'], b['radius'], body)
        if verdict != 'slot':
            continue
        base = max(a['z'], b['z'])
        ux, uy = -(b['y'] - a['y']) / distance, (b['x'] - a['x']) / distance
        reach = max(a['radius'], b['radius']) + body + 16
        open_ends = True
        for sign in (1, -1):
            ex, ey = gx + sign * ux * reach, gy + sign * uy * reach
            if indoor:
                ground = floor_height(faces, ex, ey, base)
                if ground is None or abs(ground - base) > STEP or faces.wall_between((gx, gy), (ex, ey), base):
                    open_ends = False
            elif in_building(ex, ey, base) or in_building(gx, gy, base):
                open_ends = False
            if any(math.hypot(q['x'] - ex, q['y'] - ey) < q['radius'] + body * 0.5 for q in props
                   if q is not a and q is not b and q['z'] < base + 64 and q['top'] > base):
                open_ends = False
            if not open_ends:
                break
        if not open_ends:
            continue
        need = math.ceil(a['radius'] + b['radius'] + 2 * body + SLACK)
        # The suggestion moves the smaller prop straight away from the other (check the move with this tool and
        # check_prop_overlap.py: it may open or close another slot).
        fixed, other = (b, a) if b['radius'] < a['radius'] else (a, b)
        # A hair's gap closes (the two touch, 2 clear); a wider one opens to the body.
        push = ((need - distance) if gap > CLOSE_BELOW else -(gap - 2.0)) / distance
        to = [round(fixed['x'] + (fixed['x'] - other['x']) * push), round(fixed['y'] + (fixed['y'] - other['y']) * push)]
        add('error' if indoor or outdoor_errors else 'warning', 'slot.props', (gx, gy, base),
            f"{a['deco']} {where(a)} at {[round(a['x']), round(a['y'])]} (radius {a['radius']:g}) and {b['deco']} "
            f"{where(b)} at {[round(b['x']), round(b['y'])]} (radius {b['radius']:g}): {gap:.0f} clear, open at both "
            f"ends, under the {2 * body:.0f} body of {label}; centres {distance:.0f} apart, need 0 or >= {need} "
            f"(e.g. {fixed['id']} to {to})",
            [a['id'], b['id']], gap, body)

    # 2. Indoors: a prop and a wall.
    if indoor:
        for p in props:
            found = widest_body(bodies, p['x'], p['y'])
            if found is None:
                continue
            body, label = found
            base = p['z']
            rows = wall_profile(walls, circle(p['x'], p['y'], p['radius']), p['x'], p['y'],
                                (base + max(8.0, min(64.0, (p['top'] - base) / 2)),), reach_extra=2 * body + 8)
            angle, extent, hit = min(rows, key=lambda r: r[2])
            gap = hit - extent
            if not WALL_MIN <= gap < 2 * body:
                continue
            dx, dy = math.cos(angle), math.sin(angle)
            mx, my = p['x'] + dx * (p['radius'] + gap / 2), p['y'] + dy * (p['radius'] + gap / 2)
            open_ends = True
            for sign in (1, -1):
                ex, ey = mx - sign * dy * (p['radius'] + body + 16), my + sign * dx * (p['radius'] + body + 16)
                ground = floor_height(faces, ex, ey, base)
                if ground is None or abs(ground - base) > STEP or faces.wall_between((mx, my), (ex, ey), base) \
                        or any(math.hypot(q['x'] - ex, q['y'] - ey) < q['radius'] + body * 0.5 for q in props
                               if q is not p and q['z'] < base + 64 and q['top'] > base):
                    open_ends = False
                    break
            if not open_ends:
                continue
            back = walls.ray(list(walls.candidates(p['x'], p['y'], p['radius'] + 2 * body + 8)), p['x'], p['y'],
                             base + 16, -dx, -dy, p['radius'] + 2 * body + 8)
            if back - p['radius'] < 2 * body:
                continue
            add('error' if wall_errors else 'warning', 'slot.wall', (mx, my, base),
                f"{p['deco']} {where(p)} at {[round(p['x']), round(p['y'])]} (radius {p['radius']:g}) stands "
                f"{gap:.0f} from a wall (towards {math.degrees(angle):.0f} degrees), under the {2 * body:.0f} body "
                f"of {label}; open along the wall at both ends (D-208's detour takes walkers round its far side)",
                [p['id']], gap, body)
    return findings, props, bodies


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--maps', default='', help='comma-separated stems (default: every installed Xeen map)')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'support_cache'))
    parser.add_argument('--json', default='')
    parser.add_argument('--errors-only', action='store_true')
    parser.add_argument('--wall-errors', action='store_true', help='prop-and-wall slots are errors too')
    parser.add_argument('--outdoor-errors', action='store_true', help='outdoor prop slots are errors too')
    parser.add_argument('--verbose', action='store_true', help='per map: props, walking bodies, widest body')
    args = parser.parse_args()

    assets = Path(args.assets)
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    maps_dir = assets / 'worlds' / 'xeen' / 'maps'
    paths = []
    if args.maps:
        for stem in (s.strip() for s in args.maps.split(',') if s.strip()):
            found = [p for p in (maps_dir / (stem + '.blv'), maps_dir / (stem + '.odm')) if p.exists()]
            if not found:
                print(f'no such map: {stem}', file=sys.stderr)
                return 2
            paths += found
    else:
        paths = sorted(p for p in maps_dir.glob('xeen_*') if p.suffix in ('.blv', '.odm'))
    paths = [p for p in paths if p.with_suffix('.scene.yml').exists()]

    kinds = decoration_kinds(assets)
    world = arrivals.World(str(assets))
    desc = descriptors(str(assets))
    limit = load_limit(str(assets))
    allow = load_allow(ALLOW)

    findings = []
    per_map = {}
    for path in paths:
        got, props, bodies = check_map(path, assets, cache, kinds, world, desc, limit, allow, args.wall_errors,
                                       args.outdoor_errors)
        findings += got
        counts = defaultdict(int)
        for f in got:
            counts[(f['check'], f['level'])] += 1
        per_map[path.stem] = counts
        if args.verbose:
            print(f"{path.stem}: {len(props)} solid props, {len(bodies)} walkers, widest body "
                  f"{2 * max((b[2] for b in bodies), default=0):.0f}")

    # a pending slot its map no longer shows (moved at the rebuild): its line goes
    checked = {path.stem for path in paths}
    for entry in allow:
        if entry['list'] == 'pending' and entry.get('map') in checked and not any(
                f['map'] == entry['map'] and sorted(f['things']) == sorted(entry.get('things') or [])
                for f in findings):
            findings.append({'map': entry['map'], 'level': 'error', 'check': 'pending.fixed', 'at': [0, 0, 0],
                             'text': '%s and %s: no longer a slot; remove the pending line from %s' % (
                                 *(entry.get('things') or ['?', '?'])[:2], ALLOW.name),
                             'things': entry.get('things') or [], 'gap': 0, 'body': 0})
    errors = 0
    for f in sorted(findings, key=lambda f: (f['map'], f['check'], f['gap'] - f['body'])):
        if f['level'] == 'error':
            errors += 1
        elif args.errors_only:
            continue
        print(f"{f['level']:7s} {f['check']:10s} {f['map']:10s} {f['at']}  {f['text']}")
    print()
    for stem, counts in per_map.items():
        if counts:
            print(f'{stem:10s} ' + ', '.join(f'{c} {k[0]} {k[1]}' for k, c in sorted(counts.items())))
    total = defaultdict(int)
    for f in findings:
        total[(f['check'], f['level'])] += 1
    print(f'{len(paths)} maps: ' + (', '.join(f'{c} {k[0]} {k[1]}' for k, c in sorted(total.items())) or 'clean'))
    if args.json:
        Path(args.json).write_text(json.dumps(findings, indent=1))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
