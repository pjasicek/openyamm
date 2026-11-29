#!/usr/bin/env python3
"""Braziers and other light decorations that block or crowd a Hesper dungeon's passages (lane BZ, 2026-11-28).

The user: "check for the placement of the braziers indoor in the dungeons, if they are unfortunately placed either in
hallways (blocking passage or making it worse) or them being in front of doors/portals". Earlier that day D12's fire
bowls stood before the Nobles' stair doors and held their bodies back (lane DZ, H-109).

This reads each built Hesper dungeon (`<map>.blv`, `.scene.yml`; Hesper only, never another world's maps) and checks
every placed light decoration (a decoration_data.txt row with a light radius of at least LIGHT_MIN: the horn fire
bowls, the bright braziers, the hot scoria, the hive founts). Its footprint is its collision: the decoration solid the
map build raised under it (`decoration_collision_faces`) or its collision cylinder; a light decoration without either
(the bright braziers indoors) is a walk-through ornament, checked only against openings. For each one:

- in front: its footprint in the strip 256 deep before a doorway (a portal of the built map, not a join of two rooms
  along a whole wall nor 640 or wider), an event face (exit, button, lever, clickable door leaf) or a stair's foot or
  top (three or more risers with treads, not a dais stepped all round), as wide as the opening plus 16 past each jamb;
  in the doorway itself (within 48 of it, between the jambs); on a stair;
- corridor: in a room of the map's rooms.yml under 768 wide and 1.6 times as long (or a path or slope room) with two or
  more openings, narrow at the light too: standing 128 or more off both walls, or leaving less than the widest route
  body plus 32;
- split: on a grid of the floor round it (spacing 16), the places a body fits (body_fit.py's rule), joined by steps of
  at most 40. If the decoration's own solid cuts that floor into parts that join without it, and they still do not
  join within 1280, it blocks the passage for that body: the party (37 x 192) or a route body (a moving monster the
  map places or spawns, at most half the median doorway wide, no taller than the tallest doorway, under the headroom);
- interactive: the floor the party can stand on within 160 of a chest, cask, pool or console (an entity with an event)
  that the decoration takes away;
- travel line: the straight line between two doorways (or the party start) of its room passes through it (a note).

Verdicts: **blocks** (splits the floor for the party or a route body, stands in a doorway, or leaves a chest no place
to stand), **crowds** (in front of an opening, on a stair, in a corridor's middle or narrowing it, or taking half the
stand room of an interactive), **fine**. Exit 1 when any placement crowds or blocks and is not in ACCEPTED (each entry
with its reason). Liquid floors (lava, ichor) are no route.

  python3 tests/deco_clearance.py [--root <asset root>] [--maps hh_d12 ...] [--jobs 4] [--all] [--markdown table.md]
                                  [--plans dir [--crops]] [--json out.json] [--suggest | --try-moves moves.json]

--all lists every placement, not only the failing ones; --markdown writes the audit table; --plans draws a top-down
plan per dungeon (floors by height, walls, doorways, the light decorations by verdict), --crops a close plan of each
failing or moved one; --json dumps the records; --suggest finds, for each failing placement, the nearest shift that
passes every rule; --try-moves judges {map: {light: [x, y(, z)]}} placements on the built map before a source edit.
Lane BZ's audit and review: lanes/BZ/audit.md.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import numpy as np
import yaml
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(HERE))
from actor_prop_overlap import ROOT, read_rows, tables  # noqa: E402
from body_fit import Face, inside_polygon, monster_rows, spawn_families  # noqa: E402
from map_export import parse_blv_file  # noqa: E402

PORTAL = 0x1
UNTOUCHABLE = 0x20000000
FLUID = 0x10
FLOOR_NORMAL_Z = 0.70
MAXIMUM_RISE = 50.0
STEP = 40.0
TOLERANCE = 2.0
PARTY = (37.0, 192.0)
LIGHT_MIN = 500
SPACING = 16.0
WINDOW = 448.0
WIDE_WINDOW = 1280.0
# A part of the floor smaller than this (grid points) is a corner or a niche, not a passage's side.
MIN_PART = 40
# In the wide window a part counts when it is this big or goes on past the window's edge.
BIG_PART = 400
HALL = 768.0
# A decoration in a corridor with this much room on both sides stands in its middle, in the line of travel.
MIDDLE = 128.0
FRONT_DEPTH = 256.0
# The strip before an opening reaches this far past its jambs: a body walking through near a jamb.
JAMB_MARGIN = 16.0
# An opening this wide or wider, or JOIN_SHARE of the wall two rooms share, joins them: not a doorway.
DOORWAY_MAX = 640.0
JOIN_SHARE = 0.75
# A corridor: a room (rooms.yml) narrower than HALL and at least CORRIDOR_ASPECT times as long, a `path` room, or a
# `slope` room (a ramp or a stair room).
CORRIDOR_ASPECT = 1.6
DOORWAY_DEPTH = 48.0
STAND_REACH = 160.0
RAY_CAP = 4096.0
RAYS = 72
# Accepted placements: (map stem, entity name) -> why it may stay. Keep it short; fix the source instead.
ACCEPTED = {
    ('hh_d01', 'x_fire_slag'): 'the Slag Cache is 448 x 384: all of it east of the chest and the Speed cask lies '
                               'within 256 of its door; the bowl stands in the south-east corner by the jamb (BZ)',
    ('hh_d02', 'x_fire_stash'): "Vharg's Stash is 384 x 352 behind a secret door, chest and Accuracy cask in its far "
                                'corners: no floor lies 256 clear of the door; 118 of the 160 doorway stay open (BZ)',
    ('hh_d05', 'w_fount'): "the Luck cask is set against the court's fount by design; the party drinks from its north "
                           'side (BZ)',
    ('hh_d05', 'w_pyre_hunger'): "the Hunger chapel's pyre on its plinth in the chapel's middle, 144 and 149 clear "
                                 'either side (BZ)',
    ('hh_d08', 'ore_8'): 'star-iron ore on the conveyor belt along the north wall; 139 left, the widest body (128) '
                         'passes (BZ)',
    ('hh_d09', 'eggs_3'): 'the egg heap fills nest 3, a sunken nest the plan sets before the Moult door; the way runs '
                          'round the nest either side (BZ)',
}


def entity_rows(root):
    """Decoration row number -> (name, radius, height, light radius)."""
    rows = {}
    for row, f in read_rows(tables(root, 'decoration_data.txt'), 7).items():
        try:
            rows[row] = (f[1], int(f[4]), int(f[5]), int(f[6]))
        except ValueError:
            continue
    return rows


def face_distance(f, q):
    """Distance from each row of q (m x 3) to the face's polygon (body_fit.Face.distance, without np.cross)."""
    cache = getattr(f, 'fast', None)
    if cache is None:
        n = f.normal
        drop = int(np.argmax(np.abs(n)))
        keep = [k for k in range(3) if k != drop]
        p2 = f.points[:, keep]
        edges = np.roll(f.points, -1, axis=0) - f.points
        cache = f.fast = (keep, p2, np.roll(p2, -1, axis=0) - p2, edges, (edges * edges).sum(axis=1))
    keep, p2, e2, edges, lengths = cache
    signed = q @ f.normal - f.offset
    projected = q - signed[:, None] * f.normal
    x, y = projected[:, keep[0]], projected[:, keep[1]]
    inside = np.zeros(len(q), dtype=bool)
    for i in range(len(p2)):
        xi, yi = p2[i]
        xj, yj = p2[i - 1]
        cross = (yi > y) != (yj > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            at = (xj - xi) * (y - yi) / (yj - yi) + xi
        inside ^= cross & (x < at)
    nearest = np.full(len(q), np.inf)
    for i in range(len(edges)):
        a, e, length = f.points[i], edges[i], lengths[i]
        rel = q - a
        t = np.clip((rel @ e) / length, 0.0, 1.0) if length > 0 else np.zeros(len(q))
        d = rel - t[:, None] * e
        nearest = np.minimum(nearest, np.sqrt(np.einsum('ij,ij->i', d, d)))
    return np.where(inside, np.abs(signed), nearest)


def hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def circle(cx, cy, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def boundary_samples(poly, step=8.0):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def point_in(poly, x, y):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def plane_cut(points, z):
    """The segment where a face crosses the height z (or None)."""
    cut = []
    for i in range(len(points)):
        a, b = points[i], points[(i + 1) % len(points)]
        if (a[2] - z) * (b[2] - z) < 0:
            t = (z - a[2]) / (b[2] - a[2])
            cut.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        elif a[2] == z:
            cut.append((a[0], a[1]))
    if len(cut) < 2:
        return None
    if len(cut) > 2:
        far = max(((p, q) for p in cut for q in cut), key=lambda pq: math.dist(*pq))
        cut = list(far)
    return cut[0], cut[1]


class Opening:
    """A doorway, an event face or a stair end: a centre, the unit along it, the unit normal, its half width and its
    floor height. `side`: +1 or -1 when only one side counts (a stair end: away from the stair), 0 for both."""

    def __init__(self, kind, label, centre, along, normal, half, z, side=0, depth=FRONT_DEPTH):
        self.kind, self.label = kind, label
        self.centre, self.along, self.normal = centre, along, normal
        self.half, self.z, self.side, self.depth = half, z, side, depth

    def frame(self, x, y):
        dx, dy = x - self.centre[0], y - self.centre[1]
        return dx * self.along[0] + dy * self.along[1], dx * self.normal[0] + dy * self.normal[1]


class Dungeon:
    def __init__(self, root, stem):
        self.root, self.stem = root, stem
        maps = root / 'worlds/hesper/maps'
        self.scene = yaml.load((maps / f'{stem}.scene.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
        blv = parse_blv_file(maps / f'{stem}.blv')['payload']
        self.blv = blv
        studio = maps / f'{stem}.studio.yml'
        hanging = set()
        if studio.exists():
            hanging = set(yaml.load(studio.read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
                          .get('hanging_decorations') or [])
        key = stem.removeprefix('hh_')
        lock = PROJECT / 'maps' / key / 'ids.lock.yml'
        self.rooms = {}
        if lock.exists():
            sectors = yaml.safe_load(lock.read_text(encoding='utf-8')).get('sectors') or {}
            self.rooms = {number: name for name, number in sectors.items()}
        self.room_shapes = {}
        source = PROJECT / 'maps' / key / 'rooms.yml'
        if source.exists():
            data = yaml.load(source.read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
            self.room_shapes = {r['id']: r for r in data.get('rooms') or []}
        self.joins = self.find_joins(data if source.exists() else {})
        door_faces = set()
        for door in self.scene['initial_state'].get('doors') or []:
            door_faces.update(door.get('face_ids') or [])
        self.door_faces = door_faces
        deco_faces = set(self.scene.get('decoration_collision_faces') or [])
        vertices = [(v['x'], v['y'], v['z']) for v in blv['vertices']]
        self.floors, self.blockers, self.portals, self.events, self.risers = [], [], [], [], []
        self.liquids, self.ceilings = [], []
        deco_blockers, deco_all = [], []
        for face in blv['faces']:
            points = [vertices[i] for i in face['vertex_indices'][:face['vertex_per_face_count']]]
            if len(points) < 3:
                continue
            f = Face(points)
            f.index, f.room, f.behind = face['index'], face['room_number'], face['room_behind_number']
            f.vertex_ids = face['vertex_indices'][:face['vertex_per_face_count']]
            if face['index'] in deco_faces:
                deco_all.append(f)
            portal = face['is_portal'] or face['attributes'] & PORTAL
            if portal:
                if abs(f.normal[2]) < 0.3:
                    self.portals.append(f)
                continue
            if face['face_param']['cog_triggered'] and abs(f.normal[2]) < 0.3 and face['index'] not in deco_faces:
                self.events.append((f, face['face_param']['cog_triggered']))
            if face['attributes'] & UNTOUCHABLE or face['index'] in door_faces:
                continue
            if f.normal[2] >= FLOOR_NORMAL_Z:
                if face['attributes'] & FLUID:
                    self.liquids.append(f)  # lava, ichor: not a route (a light rock standing in it is fine)
                elif face['index'] not in deco_faces:
                    self.floors.append(f)
            elif f.normal[2] > -FLOOR_NORMAL_Z and f.max[2] - f.min[2] <= MAXIMUM_RISE:
                if face['index'] not in deco_faces and f.max[2] - f.min[2] >= 8:
                    self.risers.append(f)
            else:
                (deco_blockers if face['index'] in deco_faces else self.blockers).append(f)
                if f.normal[2] <= -FLOOR_NORMAL_Z and face['index'] not in deco_faces:
                    self.ceilings.append(f)
        rows = entity_rows(root)
        self.cylinders = []      # (x, y, z, radius, height, entity index)
        self.lights = []         # entity records
        self.interactives = []   # (x, y, z, radius, label)
        model_entities = []
        for entity in blv['entities']:
            row = rows.get(int(entity.get('decoration_list_id', -2)) + 1)
            if row is None:
                continue
            name, radius, height, light = row
            p = entity['position']
            record = {'index': entity['index'], 'name': entity.get('name') or f"entity {entity['index']}",
                      'decoration': name, 'x': p['x'], 'y': p['y'], 'z': p['z'], 'height': height,
                      'faces': [], 'radius': radius, 'hanging': entity['index'] in hanging}
            if radius > 0:
                self.cylinders.append((p['x'], p['y'], p['z'], radius, height, entity['index']))
            else:
                model_entities.append(record)
            if light >= LIGHT_MIN and not record['hanging']:
                self.lights.append(record)
            elif entity['event_id_primary'] or entity['event_id_secondary']:
                self.interactives.append((p['x'], p['y'], p['z'], max(radius, 48), record['name']))
        # The decoration solids: faces joined by shared corners, each solid to the nearest decoration standing in it
        # (any decoration: a carcass's solid must not count as the brazier's next to it).
        parent = {}

        def find(v):
            while parent.setdefault(v, v) != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            return v
        for f in deco_all:
            for v in f.vertex_ids[1:]:
                parent[find(v)] = find(f.vertex_ids[0])
        solids = defaultdict(list)
        for f in deco_all:
            solids[find(f.vertex_ids[0])].append(f)
        blocking = {id(f) for f in deco_blockers}
        everyone = model_entities + [{'index': e['index'], 'x': e['position']['x'], 'y': e['position']['y'],
                                      'z': e['position']['z'], 'faces': []} for e in blv['entities']
                                     if e['index'] not in {r['index'] for r in model_entities}]
        by_index = {}
        for faces in solids.values():
            lo = np.min([f.min for f in faces], axis=0)
            hi = np.max([f.max for f in faces], axis=0)
            cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
            best, best_d = None, 1e9
            for r in everyone:
                if not (lo[2] - 64 <= r['z'] <= hi[2]):
                    continue
                d = math.hypot(cx - r['x'], cy - r['y'])
                if d < best_d:
                    best, best_d = r, d
            if best is None or best_d > 600:
                continue
            for f in faces:
                if id(f) in blocking:
                    best['faces'].append(f)
                    by_index[f.index] = best['index']
        self.blockers += deco_blockers
        self.face_owner = by_index
        for r in self.lights:
            if r['faces']:
                r['footprint'] = hull([(p[0], p[1]) for f in r['faces'] for p in f.points])
                r['solid'] = 'model'
            elif r['radius'] > 0:
                r['footprint'] = circle(r['x'], r['y'], r['radius'])
                r['solid'] = 'cylinder'
            else:
                r['footprint'] = circle(r['x'], r['y'], 100)
                r['solid'] = None
        self.light_faces = {id(f) for r in self.lights for f in r['faces']}
        self.lights_by_index = {r['index']: r for r in self.lights}
        self.segment_cache = {}
        self.light_cylinders = {r['index'] for r in self.lights if r['solid'] == 'cylinder'}
        self.room_of_lights()
        self.openings = self.find_openings()
        for o in self.openings:
            o.rooms = set()
            for side in (1, -1):
                px, py = o.centre[0] + o.normal[0] * 64 * side, o.centre[1] + o.normal[1] * 64 * side
                number = self.room_at(px, py, o.z + 32)
                if number is not None:
                    o.rooms.add(number)
                    o.inside = getattr(o, 'inside', {})
                    o.inside[number] = (px, py)
            # A stair end counts in the room its approach lies in (not through the doorway it may stand behind).
            o.home = None
            if o.side:
                px, py = o.centre[0] + o.normal[0] * 64 * o.side, o.centre[1] + o.normal[1] * 64 * o.side
                o.home = self.room_at(px, py, o.z + 32)
        start = self.scene['party_start_points'][0]['position']
        self.start = (start[0], start[1], start[2])
        self.start_room = self.room_at(start[0], start[1], start[2] + 32)

    def room_at(self, x, y, z):
        best, best_z = None, -1e9
        for f in self.floors:
            if f.min[0] - 1 <= x <= f.max[0] + 1 and f.min[1] - 1 <= y <= f.max[1] + 1:
                if inside_polygon(np.array([float(x)]), np.array([float(y)]), f.points)[0]:
                    fz = f.floor_z(x, y)
                    if best_z < fz <= z + 16:
                        best, best_z = f.room, fz
        return best

    def find_joins(self, data):
        """Room pairs (frozensets of room ids) whose opening is a join, not a doorway: `width: full`, or at least
        JOIN_SHARE of the walls the two rooms share, or as wide as a path corridor it opens into."""
        sys.path.insert(0, str(PROJECT / 'maps'))
        from kit import door_spans
        rooms = {r['id']: r for r in data.get('rooms') or []}
        joins = set()
        for o in data.get('openings') or []:
            if o.get('in') == 'floor' or o.get('from') not in rooms or o.get('to') not in rooms:
                continue
            pair = frozenset((o['from'], o['to']))
            if o.get('width') == 'full':
                joins.add(pair)
                continue
            a, b = rooms[o['from']], rooms[o['to']]
            if 'outline' not in a or 'outline' not in b:
                path = a if 'outline' not in a else b
                if isinstance(o.get('width'), (int, float)) and o['width'] >= JOIN_SHARE * (path.get('width') or 256):
                    joins.add(pair)
                continue
            try:
                spans = door_spans([a, b], [dict(o, width='full', along=0.5)])[o['from']]
            except (KeyError, ValueError):
                continue
            if spans and isinstance(o.get('width'), (int, float)):
                _, lo, hi, _, _ = spans[0]
                if o['width'] >= JOIN_SHARE * (hi - lo):
                    joins.add(pair)
        return joins

    def corridor(self, r):
        """(kind, width, direction along it) when the decoration's room is a corridor, a path or a stair room; else
        None."""
        room = self.room_shapes.get(r['room'])
        if room is None:
            return None
        if 'path' in room and 'outline' not in room:
            path = room['path'] if isinstance(room['path'], list) else yaml.safe_load(room['path'])
            width = room.get('width')
            if width is None:
                section = room.get('section') or {}
                section = yaml.safe_load(section) if isinstance(section, str) else section
                xs = [p[0] for p in section.get('outline') or [[-128, 0], [128, 0]]]
                width = max(xs) - min(xs)
            best = None
            for a, b in zip(path, path[1:]):
                dist = seg_distance((r['x'], r['y']), a, b)
                if best is None or dist < best[0]:
                    length = math.dist(a[:2], b[:2]) or 1.0
                    best = (dist, ((b[0] - a[0]) / length, (b[1] - a[1]) / length))
            return 'path corridor', float(width), best[1]
        outline = room.get('outline')
        if not outline:
            return None
        pts = hull([(float(p[0]), float(p[1])) for p in outline])
        best = None
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            length = math.dist(a, b) or 1.0
            u = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
            n = (-u[1], u[0])
            widths = [p[0] * n[0] + p[1] * n[1] for p in pts]
            longs = [p[0] * u[0] + p[1] * u[1] for p in pts]
            width, along = max(widths) - min(widths), max(longs) - min(longs)
            if best is None or width < best[0]:
                best = (width, along, u)
        width, along, u = best
        if 'slope' in room:
            return ('stair room' if room['slope'].get('steps') else 'ramp room'), width, u
        if width < HALL and along >= CORRIDOR_ASPECT * width:
            return 'corridor', width, u
        return None

    def room_of_lights(self):
        for r in self.lights:
            number = self.room_at(r['x'], r['y'], r['z'])
            r['sector'] = number
            r['room'] = self.rooms.get(number, f'sector {number}')

    def find_openings(self):
        out = []
        self.portal_count = defaultdict(int)
        self.doorway_height = 0.0
        for f in self.portals:
            self.portal_count[f.room] += 1
            self.portal_count[f.behind] += 1
        for f in self.portals:
            ux, uy = f.max[0] - f.min[0], f.max[1] - f.min[1]
            n = (f.normal[0], f.normal[1])
            length = math.hypot(*n) or 1.0
            n = (n[0] / length, n[1] / length)
            along = (-n[1], n[0])
            pts = f.points
            us = [p[0] * along[0] + p[1] * along[1] for p in pts]
            c = ((f.min[0] + f.max[0]) / 2, (f.min[1] + f.max[1]) / 2)
            half = (max(us) - min(us)) / 2
            a, b = self.rooms.get(f.room, f.room), self.rooms.get(f.behind, f.behind)
            if frozenset((a, b)) in self.joins or half * 2 > DOORWAY_MAX:
                continue  # rooms that open into each other along a whole wall: a hall's bay, a corridor's next leg
            self.doorway_height = max(self.doorway_height, f.max[2] - f.min[2])
            out.append(Opening('doorway', f"doorway {a.removeprefix('room:')}/{b.removeprefix('room:')} "
                                          f"({half * 2:.0f} wide)", c, along, n, half, f.min[2]))
        # Event faces: exits, buttons, levers, door leaves (grouped by event and plane).
        groups = defaultdict(list)
        for f, event in self.events:
            key = (event, round(f.normal[0], 2), round(f.normal[1], 2), round(f.offset / 8))
            groups[key].append(f)
        for (event, _, _, _), faces in groups.items():
            lo = np.min([f.min for f in faces], axis=0)
            hi = np.max([f.max for f in faces], axis=0)
            n = (faces[0].normal[0], faces[0].normal[1])
            length = math.hypot(*n) or 1.0
            n = (n[0] / length, n[1] / length)
            along = (-n[1], n[0])
            us = [p[0] * along[0] + p[1] * along[1] for f in faces for p in f.points]
            half = max(16.0, (max(us) - min(us)) / 2)
            if half > 400:
                continue  # a whole wall carrying an event (a hint), not a thing to walk up to
            c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
            out.append(Opening('event', f'event face {event} ({half * 2:.0f} wide)', c, along, n, half, lo[2]))
        # Stairs: three or more parallel risers, each a tread from the next. A riser is a step only with a tread on
        # top of it (a floor at its top edge behind it); wall trims and plinth bands are not.
        risers = [f for f in self.risers if math.hypot(f.max[0] - f.min[0], f.max[1] - f.min[1]) >= 64
                  and self.tread_on(f)]
        self.risers = risers
        parent = list(range(len(risers)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        info = []
        for f in risers:
            n = np.array([f.normal[0], f.normal[1]])
            n /= np.linalg.norm(n) or 1.0
            along = np.array([-n[1], n[0]])
            us = [p[0] * along[0] + p[1] * along[1] for p in f.points]
            info.append((n, along, min(us), max(us), float(np.mean([p[0] for p in f.points])),
                         float(np.mean([p[1] for p in f.points]))))
        for i in range(len(risers)):
            for j in range(i + 1, len(risers)):
                ni, ai, lo_i, hi_i, xi, yi = info[i]
                nj, _, lo_j, hi_j, xj, yj = info[j]
                if abs(ni @ nj) < 0.95:
                    continue
                uj = [p[0] * ai[0] + p[1] * ai[1] for p in risers[j].points]
                overlap = min(hi_i, max(uj)) - max(lo_i, min(uj))
                if overlap < 0.5 * min(hi_i - lo_i, max(uj) - min(uj)):
                    continue
                # Consecutive steps: a tread apart and one rise higher or lower (not a plinth's faces at one height).
                apart = abs((xj - xi) * ni[0] + (yj - yi) * ni[1])
                rise = abs(risers[i].min[2] - risers[j].min[2])
                if not (8 <= apart <= 128 and 8 <= rise <= 56):
                    continue
                parent[find(i)] = find(j)
        stairs = defaultdict(list)
        for i in range(len(risers)):
            stairs[find(i)].append(i)
        self.stairs = []
        for members in stairs.values():
            fs = [risers[i] for i in members]
            if len({round(f.min[2] / 8) for f in fs}) < 3:
                continue
            if self.stepped_all_round(fs, info[members[0]][0]):
                continue  # a dais or a sunken square stepped on every side: climbed anywhere, not a stair's ends
            low = min(fs, key=lambda f: f.min[2])
            high = max(fs, key=lambda f: f.max[2])
            n = info[members[0]][0]
            axis = np.array([high.min[0] + high.max[0] - low.min[0] - low.max[0],
                             high.min[1] + high.max[1] - low.min[1] - low.max[1]]) / 2
            up = n if axis @ n >= 0 else -n
            along = np.array([-up[1], up[0]])
            us = [p[0] * along[0] + p[1] * along[1] for f in fs for p in f.points]
            half = (max(us) - min(us)) / 2
            mid_u = (max(us) + min(us)) / 2
            ups = [p[0] * up[0] + p[1] * up[1] for f in fs for p in f.points]
            base = np.array(along) * mid_u
            foot = base + up * min(ups)
            top = base + up * max(ups)
            label = f"stair of {len({round(f.min[2] / 8) for f in fs})} steps"
            self.stairs.append((foot, top, up, along, half, low.min[2], high.max[2], label))
            out.append(Opening('stair foot', label + ' (foot)', tuple(foot), tuple(along), tuple(up), half,
                               low.min[2], side=-1))
            out.append(Opening('stair top', label + ' (top)', tuple(top), tuple(along), tuple(up), half,
                               high.max[2], side=+1))
        return out

    def tread_on(self, f):
        if not hasattr(self, 'floor_boxes'):
            self.floor_boxes = np.array([[g.min[0], g.min[1], g.max[0], g.max[1]] for g in self.floors])
        top = [p for p in f.points if p[2] >= f.max[2] - 1]
        if not top:
            return False
        mx, my = float(np.mean([p[0] for p in top])), float(np.mean([p[1] for p in top]))
        n = np.array([f.normal[0], f.normal[1]])
        n /= np.linalg.norm(n) or 1.0
        for side in (1, -1):
            x, y = mx - n[0] * 12 * side, my - n[1] * 12 * side
            b = self.floor_boxes
            near = np.nonzero((b[:, 0] <= x) & (b[:, 2] >= x) & (b[:, 1] <= y) & (b[:, 3] >= y))[0]
            for k in near:
                g = self.floors[k]
                if inside_polygon(np.array([x]), np.array([y]), g.points)[0] and abs(g.floor_z(x, y) - f.max[2]) <= 4:
                    return True
        return False

    def stepped_all_round(self, fs, n):
        heights = {round(f.min[2]) for f in fs}
        mid = np.mean([[(f.min[0] + f.max[0]) / 2, (f.min[1] + f.max[1]) / 2] for f in fs], axis=0)
        for f in self.risers:
            if round(f.min[2]) not in heights:
                continue
            m = np.array([f.normal[0], f.normal[1]])
            m /= np.linalg.norm(m) or 1.0
            length = math.hypot(f.max[0] - f.min[0], f.max[1] - f.min[1])
            # A step's end against a wall is as long as its tread; a dais's side is a long riser of its own.
            if abs(m @ n) < 0.3 and length >= 160 and \
                    math.dist(mid, ((f.min[0] + f.max[0]) / 2, (f.min[1] + f.max[1]) / 2)) < 1200:
                return True
        return False

    # The floor grid round a place, its fit for a body, its parts.
    def window(self, x, y, reach):
        lo, hi = (x - reach, y - reach), (x + reach, y + reach)
        xs, ys, zs, cells, keys = [], [], [], [], {}
        for f in self.floors:
            if f.max[0] < lo[0] or f.min[0] > hi[0] or f.max[1] < lo[1] or f.min[1] > hi[1]:
                continue
            i0 = math.ceil(max(f.min[0], lo[0]) / SPACING)
            i1 = math.floor(min(f.max[0], hi[0]) / SPACING)
            j0 = math.ceil(max(f.min[1], lo[1]) / SPACING)
            j1 = math.floor(min(f.max[1], hi[1]) / SPACING)
            if i1 < i0 or j1 < j0:
                continue
            gi, gj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing='ij')
            gi, gj = gi.ravel(), gj.ravel()
            px, py = gi * SPACING, gj * SPACING
            keep = inside_polygon(px.astype(float), py.astype(float), f.points)
            for i, j, qx, qy in zip(gi[keep], gj[keep], px[keep], py[keep]):
                z = float(f.floor_z(qx, qy))
                k = (int(i), int(j), round(z / 8))
                if k in keys:
                    continue
                keys[k] = len(xs)
                xs.append(float(qx))
                ys.append(float(qy))
                zs.append(z)
                cells.append((int(i), int(j)))
        w = {'x': np.array(xs), 'y': np.array(ys), 'z': np.array(zs), 'lo': lo, 'hi': hi}
        by_cell = defaultdict(list)
        for k, c in enumerate(cells):
            by_cell[c].append(k)
        a, b = [], []
        for k, (i, j) in enumerate(cells):
            for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
                for m in by_cell.get((i + di, j + dj), ()):
                    if abs(zs[m] - zs[k]) <= STEP:
                        a.append(k)
                        b.append(m)
        w['a'], w['b'] = np.array(a, dtype=int), np.array(b, dtype=int)
        lo_box = np.array([lo[0], lo[1]])
        hi_box = np.array([hi[0], hi[1]])
        w['blockers'] = [f for f in self.blockers if not (f.max[0] < lo_box[0] - 300 or f.min[0] > hi_box[0] + 300
                                                          or f.max[1] < lo_box[1] - 300 or f.min[1] > hi_box[1] + 300)]
        w['base'], w['light_hits'] = {}, {}
        w['lights'] = [r for r in self.lights if r['solid'] and lo[0] - 400 <= r['x'] <= hi[0] + 400
                       and lo[1] - 400 <= r['y'] <= hi[1] + 400]
        return w

    def hits(self, w, faces, cylinders, radius, height):
        x, y, z = w['x'], w['y'], w['z']
        hit = np.zeros(len(x), dtype=bool)
        low = radius
        high = max(low, height - radius)
        count = max(1, math.ceil((high - low) / (radius * 0.5))) + 1
        offsets = np.linspace(low, high, count)
        for f in faces:
            near = (x >= f.min[0] - radius) & (x <= f.max[0] + radius) & (y >= f.min[1] - radius) \
                & (y <= f.max[1] + radius) & (f.max[2] > z + MAXIMUM_RISE) & (f.min[2] < z + height) & ~hit
            k = np.nonzero(near)[0]
            if not len(k):
                continue
            h = np.zeros(len(k), dtype=bool)
            for offset in offsets:
                q = np.stack([x[k], y[k], z[k] + offset], axis=1)
                h |= face_distance(f, q) < radius - TOLERANCE
            hit[k[h]] = True
        for cx, cy, cz, cr, ch, _ in cylinders:
            reach = radius + cr - TOLERANCE
            hit |= ((x - cx) ** 2 + (y - cy) ** 2 < reach * reach) & (cz < z + height) & (cz + ch > z + MAXIMUM_RISE)
        return hit

    def parts(self, w, ok):
        n = len(w['x'])
        a, b = w['a'], w['b']
        keep = ok[a] & ok[b]
        graph = coo_matrix((np.ones(int(keep.sum())), (a[keep], b[keep])), shape=(n, n))
        _, labels = connected_components(graph, directed=False)
        labels = np.where(ok, labels, -1)
        return labels

    def fits(self, w, rec, body):
        """(free, ok) on the window's points for this body: free without this light decoration's solid (every other
        solid in place), ok with it."""
        if body not in w['base']:
            light_faces = self.light_faces
            faces = [f for f in w['blockers'] if id(f) not in light_faces]
            cyl = [c for c in self.cylinders if c[5] not in self.light_cylinders and
                   w['lo'][0] - 600 <= c[0] <= w['hi'][0] + 600 and w['lo'][1] - 600 <= c[1] <= w['hi'][1] + 600]
            w['base'][body] = ~self.hits(w, faces, cyl, *body)
        free = w['base'][body].copy()
        own = None
        for other in w['lights']:
            if other['index'] == rec['index']:
                continue
            key = (other['index'], body)
            if key not in w['light_hits']:
                cyl = [c for c in self.cylinders if c[5] == other['index']]
                w['light_hits'][key] = self.hits(w, other['faces'], cyl, *body)
            free &= ~w['light_hits'][key]
        key = (rec['index'], body, rec['x'], rec['y'])
        if key not in w['light_hits']:
            if rec['solid'] == 'cylinder':
                cyl = [(rec['x'], rec['y'], rec['z'], rec['radius'], rec['height'], rec['index'])]
            else:
                cyl = []
            w['light_hits'][key] = self.hits(w, rec['faces'], cyl, *body)
        own = w['light_hits'][key]
        return free, free & ~own

    def splits(self, w, rec, body, near_xy, significant=MIN_PART):
        """Does the decoration's collision cut the floor (for this body) into parts that join without it? Only the
        parts touching the ring round it count, each of `significant` points or more or reaching the window's edge
        (a passage goes on; a pocket behind a pillar or a platform's top does not)."""
        free, ok = self.fits(w, rec, body)
        without = self.parts(w, free)
        with_ = self.parts(w, ok)
        x, y = w['x'], w['y']
        radius = body[0]
        ring = ((x - near_xy[0]) ** 2 + (y - near_xy[1]) ** 2 <= (near_xy[2] + radius + 3 * SPACING) ** 2) & ok
        edge = ok & ((x <= w['lo'][0] + 2 * SPACING) | (x >= w['hi'][0] - 2 * SPACING) |
                     (y <= w['lo'][1] + 2 * SPACING) | (y >= w['hi'][1] - 2 * SPACING))
        sizes = defaultdict(int)
        for label in with_[ok]:
            sizes[label] += 1
        reaching = set(np.unique(with_[edge]).tolist())
        touching = {int(label) for label in np.unique(with_[ring])
                    if sizes[label] >= significant or label in reaching}
        joined = defaultdict(set)
        for label in touching:
            members = np.nonzero(with_ == label)[0]
            joined[int(without[members[0]])].add(label)
        return any(len(v) >= 2 for v in joined.values())

    def ceiling(self, x, y, z):
        """The height of the lowest ceiling over a place (its room's, a beam's, a lintel's) above the floor."""
        best = RAY_CAP
        q = np.array([[x, y, z]], dtype=float)
        for f in self.ceilings:
            if f.min[0] <= x <= f.max[0] and f.min[1] <= y <= f.max[1] and f.max[2] > z + 8:
                if inside_polygon(np.array([float(x)]), np.array([float(y)]), f.points)[0]:
                    cz = (f.offset - f.normal[0] * x - f.normal[1] * y) / f.normal[2]
                    if cz > z + 8:
                        best = min(best, cz - z)
        return best

    def segments(self, r, z0):
        """Wall lines at knee and chest height round a light (not its own solid), as an array of x0 y0 x1 y1."""
        own = set(id(f) for f in self.lights_by_index[r['index']]['faces'])
        segments = []
        for f in self.blockers:
            if id(f) in own or f.max[2] < z0 + 40 or f.min[2] > z0 + 160:
                continue
            if f.max[0] < r['x'] - RAY_CAP or f.min[0] > r['x'] + RAY_CAP or f.max[1] < r['y'] - RAY_CAP \
                    or f.min[1] > r['y'] + RAY_CAP:
                continue
            if abs(f.normal[2]) >= FLOOR_NORMAL_Z:
                continue
            for h in (64.0, 150.0):
                cut = plane_cut([tuple(p) for p in f.points], z0 + h)
                if cut is not None:
                    segments.append(cut)
        for cx, cy, cz, cr, ch, index in self.cylinders:
            if index == r['index'] or cz > z0 + 150 or cz + ch < z0 + 64:
                continue
            ring = circle(cx, cy, cr, 12)
            segments += [(ring[k], ring[(k + 1) % 12]) for k in range(12)]
        return np.array([[a[0], a[1], b[0], b[1]] for a, b in segments]) if segments else np.zeros((0, 4))

    def passage(self, r):
        """Rays from the decoration at knee and chest height: (W, length across W, gap small, gap big, axis angle)."""
        z0 = r['z']
        key = (r['index'], z0)
        if key not in self.segment_cache:
            self.segment_cache[key] = self.segments(r, z0)
        seg = self.segment_cache[key]
        cx, cy = r['x'], r['y']
        fp = np.array(r['footprint']) - np.array([cx, cy])
        angles = np.arange(RAYS) * 2 * math.pi / RAYS
        dist = np.full(RAYS, RAY_CAP)
        ext = np.zeros(RAYS)
        for k, t in enumerate(angles):
            d = np.array([math.cos(t), math.sin(t)])
            ext[k] = max(0.0, float((fp @ d).max())) if len(fp) else 0.0
            if not len(seg):
                continue
            ax, ay = seg[:, 0] - cx, seg[:, 1] - cy
            ex, ey = seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1]
            den = d[0] * ey - d[1] * ex
            with np.errstate(divide='ignore', invalid='ignore'):
                tt = (ax * ey - ay * ex) / den
                ss = (ax * d[1] - ay * d[0]) / den
            good = (np.abs(den) > 1e-9) & (tt > 0) & (ss >= 0) & (ss <= 1)
            if good.any():
                dist[k] = min(RAY_CAP, float(tt[good].min()))
        r['rays'] = (dist, ext)
        half = RAYS // 2
        widths = dist[:half] + dist[half:]
        k = int(np.argmin(widths))
        across = dist[(k + half // 2) % RAYS] + dist[(k + half // 2 + half) % RAYS]
        gaps = (dist[k] - ext[k], dist[k + half] - ext[k + half])
        return float(widths[k]), float(across), float(min(gaps)), float(max(gaps)), float(angles[k]), \
            float(min(dist - ext))


def in_strip(o, footprint, z, sector, extra=JAMB_MARGIN):
    """Where the footprint lies against an opening: 'doorway' (within DOORWAY_DEPTH of its plane, inside its jambs),
    'front' (within its depth), or None."""
    if o.side:
        if abs(o.z - z) > 24 or (o.home is not None and o.home != sector):
            return None
    elif not (o.z - 48 <= z <= o.z + 48):
        return None
    best = None
    pts = boundary_samples(footprint) + [tuple(p) for p in footprint]
    for x, y in pts:
        u, n = o.frame(x, y)
        if o.side and n * o.side < -8:
            continue
        if abs(u) <= o.half + extra and abs(n) <= o.depth:
            if abs(u) <= o.half and abs(n) <= DOORWAY_DEPTH and o.kind == 'doorway':
                return 'doorway'
            best = 'front'
    if best is None:
        # A footprint wider than the strip: the strip's middle line inside it.
        for t in np.linspace(-o.depth, o.depth, 33):
            if o.side and t * o.side < 0:
                continue
            px = o.centre[0] + o.normal[0] * t
            py = o.centre[1] + o.normal[1] * t
            if point_in(footprint, px, py):
                return 'front'
    return best


def on_stair(d, footprint, z):
    for foot, top, up, along, half, z0, z1, label in d.stairs:
        if not (z0 - 8 <= z <= z1 + 8):
            continue
        length = float((top - foot) @ up)
        for x, y in boundary_samples(footprint) + [tuple(p) for p in footprint]:
            v = np.array([x, y]) - foot
            if 0 < v @ up < length and abs(v @ along) <= half:
                return label
    return None


def seg_distance(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    length = ab[0] ** 2 + ab[1] ** 2
    t = 0.0 if length <= 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / length))
    return math.hypot(p[0] - a[0] - ab[0] * t, p[1] - a[1] - ab[1] * t)


def travel_line(d, r):
    """The doorways and event faces of the decoration's room (and the party start in it): is it on the straight line
    between two of them?"""
    nodes = []
    for o in d.openings:
        if o.kind in ('doorway', 'event') and abs(o.z - r['z']) <= 64 and r['sector'] in o.rooms:
            nodes.append((o.inside[r['sector']], o.label))
    sx, sy, sz = d.start
    if d.start_room == r['sector']:
        nodes.append(((sx, sy), 'party start'))
    pts = boundary_samples(r['footprint'])
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            a, b = nodes[i][0], nodes[j][0]
            if math.dist(a, b) < 128:
                continue
            if min(seg_distance(p, a, b) for p in pts) < PARTY[0]:
                return f'{nodes[i][1]} to {nodes[j][1]}'
    return None


def route_bodies(d, root, monsters):
    """The moving monster bodies of the map (placed and spawned), at most half the map's median doorway wide."""
    bodies = set()
    for actor in d.scene['initial_state'].get('actors') or []:
        row = monsters.get(int(actor['monster_info_id']))
        if row is None or row[4] or actor.get('immobile') or row[3]:
            continue
        bodies.add((float(actor.get('radius') or row[1]), float(actor.get('height') or row[2])))
    families = spawn_families(root, d.stem)
    for spawn in d.blv['spawns'] if isinstance(d.blv['spawns'], list) else []:
        family = families.get(spawn['spawn_index'])
        if not family:
            continue
        for r in monsters.values():
            if r[5].startswith(family + ' ') and r[5][len(family) + 1:] in ('A', 'B', 'C') and not r[4] and not r[3]:
                bodies.add((float(r[1]), float(r[2])))
    widths = sorted(o.half * 2 for o in d.openings if o.kind == 'doorway')
    median = widths[len(widths) // 2] if widths else 256.0
    grouped = {}
    for radius, height in bodies:
        # A body wider than half the doorways or taller than the tallest keeps to its own hall (a boss's arena).
        if 2 * radius > median or radius <= PARTY[0] or height > (d.doorway_height or 1e9):
            continue
        key = math.ceil(radius / 8) * 8.0
        grouped[key] = max(grouped.get(key, 0.0), height)
    return sorted(grouped.items()), median


def evaluate(d, r, bodies, windows, stem, full=True):
    """The record of one light decoration placement (r: a light of d, or a moved copy of one)."""
    rec = {'map': stem, 'name': r['name'], 'decoration': r['decoration'], 'at': [r['x'], r['y'], r['z']],
           'room': r['room'], 'solid': r['solid'], 'reasons': [], 'notes': []}
    fp = r['footprint']
    xs, ys = [p[0] for p in fp], [p[1] for p in fp]
    rec['footprint'] = [round(max(xs) - min(xs)), round(max(ys) - min(ys))]
    rec['outline'] = [[round(p[0]), round(p[1])] for p in fp]
    verdict = 'fine'

    def worse(v, why):
        nonlocal verdict
        order = {'fine': 0, 'crowds': 1, 'blocks': 2}
        if order[v] > order[verdict]:
            verdict = v
        if f'{v}: {why}' not in rec['reasons']:
            rec['reasons'].append(f'{v}: {why}')
    # In front of openings.
    near_open = []
    samples = boundary_samples(fp)
    for o in d.openings:
        where = in_strip(o, fp, r['z'], r['sector'])
        if where == 'doorway' and r['solid']:
            worse('blocks', f'stands in the {o.label}')
        elif where:
            worse('crowds', f"in front of the {o.label}")
        dist = min(math.dist(p, o.centre) for p in samples)
        if dist <= 256 and abs(o.z - r['z']) <= 64:
            near_open.append(f'{o.label} {dist:.0f}')
    rec['near'] = near_open
    if r['solid'] is None:
        rec['verdict'] = verdict
        rec['notes'].append('no collision indoors (walk-through)')
        return rec
    stair = on_stair(d, fp, r['z'])
    if stair:
        worse('crowds', f'stands on a {stair}')
    W, across, g_small, g_big, axis, min_gap = d.passage(r)
    rec.update(W=round(W), gap_small=round(g_small), gap_big=round(g_big), min_gap=round(min_gap))
    headroom = d.ceiling(r['x'], r['y'], r['z'])
    rec['headroom'] = round(min(headroom, 9999))
    under = [b[0] for b in bodies if b[1] <= headroom]
    widest = max(under, default=PARTY[0])
    corridor = d.corridor(r) if d.portal_count[r['sector']] >= 2 else None  # a dead end is no passage
    line = travel_line(d, r)
    rec['travel'] = line
    rec['corridor'] = None
    if corridor:
        dist, ext = r['rays']
        k = round(math.degrees(math.atan2(corridor[2][0], -corridor[2][1])) / (360 / RAYS)) % RAYS
        if dist[k] + dist[(k + RAYS // 2) % RAYS] >= HALL:
            corridor = None  # a long room whose middle opens wide here (a stair's landing, a hall's bay)
    if corridor:
        kind, room_width, u = corridor
        dist, ext = r['rays']
        k = round(math.degrees(math.atan2(u[0], -u[1])) / (360 / RAYS)) % RAYS
        gaps = sorted((dist[k] - ext[k], dist[(k + RAYS // 2) % RAYS] - ext[(k + RAYS // 2) % RAYS]))
        local = dist[k] + dist[(k + RAYS // 2) % RAYS]
        rec['corridor'] = f'{kind} {room_width:.0f}'
        rec.update(W=round(local), gap_small=round(gaps[0]), gap_big=round(gaps[1]))
        if gaps[0] >= MIDDLE:
            worse('crowds', f'stands in the middle of a {kind} {local:.0f} wide (gaps {gaps[0]:.0f} and '
                            f'{gaps[1]:.0f})')
        elif gaps[1] < 2 * widest + 32:
            worse('crowds', f'leaves {gaps[1]:.0f} of a {kind} {local:.0f} wide (the widest route body is '
                            f'{2 * widest:.0f} across)')
    elif line:
        rec['notes'].append(f'on the line from {line} (a wide room: walked round)')
    if not full and verdict != 'fine':
        rec['verdict'] = verdict
        return rec
    # Split test where a body can be pinched against a wall or another solid.
    tested = [PARTY] + [b for b in bodies if b[1] <= headroom]
    if min_gap < 2 * max(b[0] for b in tested) + 32:
        reach = max(math.dist((r['x'], r['y']), p) for p in fp)
        w = d.window(r['x'], r['y'], WINDOW)
        wide = None
        for body in tested:
            if min_gap >= 2 * body[0] + 32:
                continue
            if d.splits(w, r, body, (r['x'], r['y'], reach)):
                if wide is None:
                    wide = d.window(r['x'], r['y'], WIDE_WINDOW)
                who = 'the party' if body == PARTY else f'a {body[0]:.0f}x{body[1]:.0f} monster body'
                if d.splits(wide, r, body, (r['x'], r['y'], reach), BIG_PART):
                    worse('blocks', f'cuts the floor for {who} (no way round within {WIDE_WINDOW:.0f})')
                else:
                    rec['notes'].append(f'closes a gap for {who}; a way round is close by')
                break
    # Interactives: the party's stand room.
    for ix, iy, iz, ir, label in d.interactives:
        if abs(iz - r['z']) > 64 or math.hypot(ix - r['x'], iy - r['y']) > STAND_REACH + ir + 200:
            continue
        key = ('i', label)
        w = windows.get(key)
        if w is None:
            w = windows[key] = d.window(ix, iy, STAND_REACH + ir + 64)
        free, ok = d.fits(w, r, PARTY)
        stand = (w['x'] - ix) ** 2 + (w['y'] - iy) ** 2 <= (STAND_REACH + ir) ** 2
        before, after = int((free & stand).sum()), int((ok & stand).sum())
        if before and after == 0:
            worse('blocks', f'leaves {label} no place to stand')
        elif before and after < 0.5 * before:
            worse('crowds', f'takes {100 - 100 * after // before}% of the stand room before {label}')
    rec['verdict'] = verdict
    return rec


def moved(d, r, dx, dy):
    """A copy of light r shifted by (dx, dy), its solid with it."""
    from body_fit import Face as BodyFace
    m = dict(r)
    m['x'], m['y'] = r['x'] + dx, r['y'] + dy
    m['footprint'] = [(p[0] + dx, p[1] + dy) for p in r['footprint']]
    faces = []
    for f in r['faces']:
        g = BodyFace([(p[0] + dx, p[1] + dy, p[2]) for p in f.points])
        g.index = -1
        faces.append(g)
    m['faces'] = faces
    return m


def placeable(d, m, actors):
    """Does a moved light stand on its own floor (same room, same height, every footprint point), clear of walls,
    other solids, monsters, chests and casks?"""
    pts = boundary_samples(m['footprint'], 24) + [(m['x'], m['y'])]
    for x, y in pts:
        best, best_z = None, -1e9
        if not hasattr(d, 'floor_boxes'):
            d.floor_boxes = np.array([[g.min[0], g.min[1], g.max[0], g.max[1]] for g in d.floors])
        b = d.floor_boxes
        for k in np.nonzero((b[:, 0] <= x) & (b[:, 2] >= x) & (b[:, 1] <= y) & (b[:, 3] >= y))[0]:
            f = d.floors[k]
            if inside_polygon(np.array([float(x)]), np.array([float(y)]), f.points)[0]:
                fz = f.floor_z(x, y)
                if best_z < fz <= m['z'] + 16:
                    best, best_z = f, fz
        if best is None or abs(best_z - m['z']) > 4 or best.room != m['sector']:
            return False
    W, across, g_small, g_big, axis, min_gap = d.passage(m)
    if min_gap < 0:
        return False
    for ax, ay, ar in actors:
        if min(math.dist((ax, ay), p) for p in pts) < ar + 24:
            return False
    return True


def suggest(d, r, bodies, windows, stem, actors, reach=720, step=32):
    """The nearest place, preferring one against a wall, where the light passes every rule."""
    tried = []
    for ring in range(1, reach // step + 1):
        count = max(8, round(2 * math.pi * ring * step / step))
        for k in range(count):
            a = 2 * math.pi * k / count
            dx, dy = round(ring * step * math.cos(a) / 8) * 8, round(ring * step * math.sin(a) / 8) * 8
            m = moved(d, r, dx, dy)
            if not placeable(d, m, actors):
                continue
            quick = evaluate(d, m, bodies, windows, stem, full=False)
            if quick['verdict'] != 'fine':
                continue
            # Against a wall reads as placed, and keeps the floor open.
            tried.append((math.hypot(dx, dy) + (0 if quick['min_gap'] <= 64 else 160), dx, dy))
        if len(tried) >= 12:
            break
    for score, dx, dy in sorted(tried):
        m = moved(d, r, dx, dy)
        rec = evaluate(d, m, bodies, windows, stem)
        if rec['verdict'] == 'fine':
            return dx, dy, rec
    return None


def placeable_all(d, actors, moves):
    good = True
    for r in d.lights:
        if r['name'] in moves and not placeable(d, r, actors):
            print(f"{d.stem}: {r['name']} at {moves[r['name']]}: not on its own floor, or in a wall, a monster or "
                  "a chest", flush=True)
            good = False
    return good


def audit(root, stem, monsters, want_suggestions=False):
    d = Dungeon(root, stem)
    bodies, median = route_bodies(d, root, monsters)
    records = []
    windows = {}
    actors = [(a['position']['x'], a['position']['y'], float(a.get('radius') or 48))
              for a in d.scene['initial_state'].get('actors') or []]
    actors += [(x, y, ir) for x, y, z, ir, label in d.interactives]
    actors += [(s['position']['x'], s['position']['y'], 64.0)
               for s in (d.blv['spawns'] if isinstance(d.blv['spawns'], list) else [])]
    moves = (want_suggestions or {}).get(stem, {}) if isinstance(want_suggestions, dict) else {}
    if moves:
        # Try the placements a map source is about to get: shift the lights first (all of them, so two moved
        # neighbours see each other), then judge each.
        shifted = []
        for r in d.lights:
            if r['name'] in moves:
                x, y = moves[r['name']][:2]
                m = moved(d, r, x - r['x'], y - r['y'])
                if len(moves[r['name']]) > 2:
                    # Another room or floor: the solid rises or falls with it.
                    dz = moves[r['name']][2] - r['z']
                    m['z'] = moves[r['name']][2]
                    for f in m['faces']:
                        f.points[:, 2] += dz
                        f.min[2] += dz
                        f.max[2] += dz
                        f.offset = float(f.normal @ f.points[0])
                    m['sector'] = d.room_at(x, y, m['z'] + 16)
                    m['room'] = d.rooms.get(m['sector'], m['room'])
                old_ids = {id(f) for f in r['faces']}
                d.blockers = [f for f in d.blockers if id(f) not in old_ids] + m['faces']
                d.light_faces = (d.light_faces - old_ids) | {id(f) for f in m['faces']}
                d.lights_by_index[r['index']] = m
                if r['solid'] == 'cylinder':
                    d.cylinders = [c if c[5] != r['index'] else (x, y, c[2], c[3], c[4], c[5]) for c in d.cylinders]
                shifted.append(m)
            else:
                shifted.append(r)
        d.lights = shifted
        d.segment_cache = {}
        placeable_all(d, actors, moves)
    for r in d.lights:
        rec = evaluate(d, r, bodies, windows, stem)
        if r['name'] in moves:
            rec['moved'] = True
        if want_suggestions is True and rec['verdict'] != 'fine':
            found = suggest(d, r, bodies, windows, stem, actors)
            rec['suggest'] = None if found is None else [found[0], found[1]]
        records.append(rec)
    return records, {'bodies': bodies, 'median_doorway': median, 'stairs': len(d.stairs)}, d


COLOURS = {'fine': (90, 200, 90), 'crowds': (255, 150, 40), 'blocks': (255, 50, 50)}


def render(d, records, box, scale, zband=None, footer='', focus=None):
    """A top-down drawing of the built map in `box` (x0, y0, x1, y1): floors shaded by height (only those in zband),
    walls at knee height, doorways (yellow), event faces (blue), stair ends (green), the light decorations by
    verdict."""
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = box
    width, height = int((x1 - x0) * scale), int((y1 - y0) * scale) + (40 if footer else 0)
    image = Image.new('RGB', (width, height), (18, 16, 20))
    draw = ImageDraw.Draw(image)

    def at(x, y):
        return ((x - x0) * scale, (y1 - y) * scale)

    def shown(lo, hi):
        return zband is None or (hi >= zband[0] and lo <= zband[1])
    zs = [f.min[2] for f in d.floors]
    zlo, zhi = min(zs), max(zs)
    for f in sorted(d.floors + d.liquids, key=lambda f: f.min[2]):
        if f.max[0] < x0 or f.min[0] > x1 or f.max[1] < y0 or f.min[1] > y1 or not shown(f.min[2], f.max[2]):
            continue
        t = 0.0 if zhi == zlo else (f.min[2] - zlo) / (zhi - zlo)
        colour = (int(40 + 90 * t), int(44 + 60 * t), int(60 + 30 * (1 - t)))
        if f in d.liquids:
            colour = (110, 40, 20)
        draw.polygon([at(p[0], p[1]) for p in f.points], fill=colour)
    for f in d.blockers:
        if f.max[2] - f.min[2] < 40 or f.index in d.face_owner or not shown(f.min[2], f.max[2]):
            continue
        if f.max[0] < x0 or f.min[0] > x1 or f.max[1] < y0 or f.min[1] > y1:
            continue
        z = (zband[0] + zband[1]) / 2 if zband else f.min[2] + 100
        z = min(max(z, f.min[2] + 1), f.max[2] - 1)
        cut = plane_cut([tuple(p) for p in f.points], z)
        if cut:
            draw.line([at(*cut[0]), at(*cut[1])], fill=(170, 160, 150), width=1)
    for o in d.openings:
        if not shown(o.z - 8, o.z + 8):
            continue
        a = (o.centre[0] - o.along[0] * o.half, o.centre[1] - o.along[1] * o.half)
        b = (o.centre[0] + o.along[0] * o.half, o.centre[1] + o.along[1] * o.half)
        colour = {'doorway': (255, 210, 80), 'event': (120, 200, 255)}.get(o.kind, (120, 230, 140))
        draw.line([at(*a), at(*b)], fill=colour, width=3)
    font = ImageFont.load_default()
    for rec in records:
        if not shown(rec['at'][2], rec['at'][2] + 100):
            continue
        c = COLOURS[rec['verdict']]
        outline = [at(p[0], p[1]) for p in rec['outline']]
        fill = c if rec['verdict'] != 'fine' else None
        draw.polygon(outline, fill=fill, outline=c)
        if rec['verdict'] != 'fine' or rec['name'] == focus:
            x, y = at(rec['at'][0], rec['at'][1])
            draw.ellipse([x - 14, y - 14, x + 14, y + 14], outline=c, width=2)
            draw.text((x + 16, y - 6), rec['name'], fill=c, font=font)
    sx, sy = at(d.start[0], d.start[1])
    if shown(d.start[2], d.start[2]):
        draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 255, 255))
    if footer:
        draw.text((8, height - 34), footer, fill=(230, 230, 230), font=font)
    return image


def draw_plan(d, records, path, crops=None):
    pts = [(p[0], p[1]) for f in d.floors for p in f.points]
    box = (min(p[0] for p in pts) - 256, min(p[1] for p in pts) - 256, max(p[0] for p in pts) + 256,
           max(p[1] for p in pts) + 256)
    scale = min(1800 / (box[2] - box[0]), 1800 / (box[3] - box[1]))
    counts = defaultdict(int)
    for rec in records:
        counts[rec['verdict']] += 1
    footer = (f"{d.stem}: light decorations fine {counts['fine']}, crowds {counts['crowds']}, blocks "
              f"{counts['blocks']}. Yellow: doorways, blue: event faces, green: stair ends, white dot: party start. "
              "North up.")
    render(d, records, box, scale, footer=footer).save(path)
    if crops is None:
        return
    crops.mkdir(parents=True, exist_ok=True)
    for rec in records:
        if rec['verdict'] == 'fine' and not rec.get('moved'):
            continue
        x, y, z = rec['at']
        image = render(d, records, (x - 768, y - 768, x + 768, y + 768), 0.4, (z - 160, z + 200),
                       footer=f"{rec['name']}: {rec['verdict']}", focus=rec['name'])
        image.save(crops / f"{d.stem}_{rec['name']}.png")


def markdown(records):
    lines = ['| Map | Light | Decoration | At | Room | Footprint | Free width | Gaps | Travel line | Verdict | Why |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in records:
        gaps = f"{r.get('gap_small', '-')} / {r.get('gap_big', '-')}" if 'W' in r else '-'
        width = f"{r['W']}{' (' + r['corridor'] + ')' if r.get('corridor') else ''}" if 'W' in r else '-'
        why = '; '.join(r['reasons']) or ('; '.join(r['notes']) or 'clear of openings and routes')
        if r.get('near') and r['verdict'] == 'fine':
            why += '; near: ' + ', '.join(r['near'][:2])
        lines.append(f"| {r['map'].removeprefix('hh_')} | {r['name']} | {r['decoration'].removeprefix('hh_')} | "
                     f"{r['at'][0]}, {r['at'][1]}, {r['at'][2]} | {r['room'].removeprefix('room:')} | "
                     f"{r['footprint'][0]}x{r['footprint'][1]} | {width} | {gaps} | {r.get('travel') or ''} | "
                     f"**{r['verdict']}** | {why} |")
    return '\n'.join(lines) + '\n'


def run_map(job):
    root, stem, plans, crops, want = job
    records, info, d = audit(root, stem, monster_rows(root), want)
    if plans:
        plans.mkdir(parents=True, exist_ok=True)
        draw_plan(d, records, plans / f'{stem}.png', plans / 'crops' if crops else None)
    return stem, records, info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--maps', nargs='*', default=None)
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--markdown', type=Path)
    parser.add_argument('--plans', type=Path)
    parser.add_argument('--json', type=Path)
    parser.add_argument('--crops', action='store_true', help='with --plans: a close plan of each failing placement')
    parser.add_argument('--jobs', type=int, default=4, help='maps checked at once (one process each)')
    parser.add_argument('--try-moves', type=Path,
                        help='a JSON {map: {light: [x, y]}}: judge those lights at the new places (on the built map)')
    parser.add_argument('--suggest', action='store_true',
                        help='for each failing placement, the nearest shift (dx, dy) that passes every rule')
    args = parser.parse_args()
    root = args.root.resolve()
    maps = root / 'worlds/hesper/maps'
    # Hesper's dungeons only (hh_d01-hh_d14); no other world's maps.
    stems = args.maps or sorted(p.stem for p in maps.glob('hh_d*.blv'))
    want = json.loads(args.try_moves.read_text()) if args.try_moves else args.suggest
    jobs = [(root, stem, args.plans, args.crops, want) for stem in stems]
    if args.jobs > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(args.jobs, len(jobs))) as pool:
            results = pool.map(run_map, jobs)
    else:
        results = [run_map(job) for job in jobs]
    everything, failures = [], 0
    for stem, records, info in results:
        counts = defaultdict(int)
        for rec in records:
            counts[rec['verdict']] += 1
            accepted = ACCEPTED.get((stem, rec['name']))
            if rec['verdict'] != 'fine' and accepted:
                rec['notes'].append(f'accepted: {accepted}')
            failing = rec['verdict'] != 'fine' and not accepted
            failures += failing
            if failing or args.all:
                print(f"{stem}: {rec['name']} ({rec['decoration']}) at {rec['at']} in {rec['room']}: "
                      f"{rec['verdict']}" + (': ' + '; '.join(rec['reasons']) if rec['reasons'] else '') +
                      (f"; suggest move by {rec['suggest']}" if 'suggest' in rec else ''), flush=True)
        print(f"{stem}: {len(records)} light decorations: fine {counts['fine']}, crowds {counts['crowds']}, blocks "
              f"{counts['blocks']}; route bodies {[f'{b[0]:.0f}x{b[1]:.0f}' for b in info['bodies']]}, median "
              f"doorway {info['median_doorway']:.0f}, {info['stairs']} stairs", flush=True)
        everything += records
    if args.markdown:
        args.markdown.write_text(markdown(everything), encoding='utf-8')
    if args.json:
        args.json.write_text(json.dumps(everything, indent=1), encoding='utf-8')
    print(f'{len(stems)} maps, {len(everything)} light decorations: {failures} crowd or block')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
