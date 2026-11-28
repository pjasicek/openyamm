#!/usr/bin/env python3
"""Floors a monster can get into but not out of, and monsters placed where they cannot leave (lane FN, 2026-11-28).

On D05 Brood Spawn crossing the Pool Crossing stepped over the Black Ichor Pool's 40-high kerb and fell into the pool
64 below the room floor; its side is a riser no monster climbs, so they stood in it for the rest of the fight. The
egg pits of D04 (lane SP) were the same trap. This reads each built Hesper dungeon (`<map>.blv`, `.scene.yml`) and
joins its floors as the game's indoor monsters move between them:

- up a step of at most --step (40: the path planner's `stepHeight`, under the movement's 50),
- down a drop of at most --drop (100: `IndoorActorMaxDropHeight`),
- not through an upright face (a wall, a riser, a parapet; doors and portals count as open) at knee or chest height,
  nor into a decoration's collision cylinder.

From the party's start it finds the floors a chasing monster can reach, and those from which the start can be reached
again. A floor in the first set and not in the second is a trap: reported (grouped, with its extent and depth below
the floor around it) and failed. Each placed walking monster (not a flyer, not stationary) must stand on a floor that
reaches the start; an `immobile` one on a floor higher than --raised over the floor it would step down to is listed
as a sentry, failed when the monster has no ranged attack (it can do nothing up there).

  python3 tests/floor_traps.py [--root <asset root>] [--maps hh_d05 ...] [--allow <map>:<x>,<y> ...]
"""
import argparse
from collections import defaultdict, deque
import math
from pathlib import Path
import sys

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from actor_prop_overlap import ROOT, Face, decoration_cylinders, point_in_polygon_xy, read_rows, tables  # noqa: E402
from map_export import parse_blv_file  # noqa: E402

PORTAL = 0x1
UNTOUCHABLE = 0x20000000
FLOOR_NORMAL_Z = 0.70
CELL = 256.0
SAMPLE_SPACING = 32.0
REACH = 24.0
# Smaller trap regions (a horn's tip, a post's top) hold no monster's body.
MIN_TRAP_AREA = 2500.0
# Exempt maps, each with its reason.
EXEMPT = {'hh_cinder': 'retired test field, H-45/MAP2_PLAN'}


class Floor:
    __slots__ = ('face', 'room', 'area', 'texture')

    def __init__(self, face, room, texture):
        self.face, self.room, self.texture = face, room, texture
        pts = face.points
        self.area = abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                            for i in range(len(pts)))) * 0.5

    def z_at(self, x, y):
        n = self.face.normal
        return (self.face.offset - n[0] * x - n[1] * y) / n[2]


class Grid:
    def __init__(self):
        self.cells = defaultdict(list)

    def add(self, item, lo, hi):
        for cx in range(math.floor(lo[0] / CELL), math.floor(hi[0] / CELL) + 1):
            for cy in range(math.floor(lo[1] / CELL), math.floor(hi[1] / CELL) + 1):
                self.cells[(cx, cy)].append(item)

    def near(self, x, y):
        return self.cells.get((math.floor(x / CELL), math.floor(y / CELL)), ())

    def along(self, a, b):
        seen = set()
        for x, y in (a, b):
            for item in self.near(x, y):
                if id(item) not in seen:
                    seen.add(id(item))
                    yield item


def crosses(face, a, b, h):
    """Does the horizontal segment a->b at height h pass through the face's polygon?"""
    n = face.normal
    pa = (a[0], a[1], h)
    da = n[0] * pa[0] + n[1] * pa[1] + n[2] * h - face.offset
    db = n[0] * b[0] + n[1] * b[1] + n[2] * h - face.offset
    if (da > 0) == (db > 0) or da == db:
        return False
    t = da / (da - db)
    p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, h)
    if p[2] < face.min[2] or p[2] > face.max[2]:
        return False
    # Point in polygon on the plane, dropping its largest normal axis.
    axis = max(range(3), key=lambda k: abs(n[k]))
    u, v = [k for k in range(3) if k != axis]
    return point_in_polygon_xy(p[u], p[v], [(q[u], q[v]) for q in face.points])


class Level:
    def __init__(self, root, stem, step, drop):
        maps = root / 'worlds/hesper/maps'
        self.stem, self.step, self.drop = stem, step, drop
        self.scene = yaml.load((maps / f'{stem}.scene.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
        blv = parse_blv_file(maps / f'{stem}.blv')['payload']
        door_faces = set()
        for door in self.scene['initial_state'].get('doors') or []:
            door_faces.update(door.get('face_ids') or [])
        vertices = [(v['x'], v['y'], v['z']) for v in blv['vertices']]
        self.floors, self.walls = [], []
        self.floor_grid, self.wall_grid = Grid(), Grid()
        for face in blv['faces']:
            if face['is_portal'] or face['attributes'] & (PORTAL | UNTOUCHABLE) or face['index'] in door_faces:
                continue
            points = [vertices[i] for i in face['vertex_indices'][:face['vertex_per_face_count']]]
            if len(points) < 3:
                continue
            f = Face(face['index'], points)
            if f.normal[2] >= FLOOR_NORMAL_Z:
                floor = Floor(f, face['room_number'], face['texture_name'])
                self.floors.append(floor)
                self.floor_grid.add(floor, f.min, f.max)
            elif f.normal[2] > -FLOOR_NORMAL_Z:
                self.walls.append(f)
                self.wall_grid.add(f, f.min, f.max)
        cylinder_rows = decoration_cylinders(root)
        self.cylinders = []
        for entity in blv['entities']:
            row = cylinder_rows.get(int(entity.get('decoration_list_id', -2)) + 1)
            if row is not None:
                p = entity['position']
                self.cylinders.append((p['x'], p['y'], p['z'], row[0], row[1]))
        self.index = {id(f): k for k, f in enumerate(self.floors)}
        self.edges = [set() for _ in self.floors]
        self.build_edges()

    def floor_below(self, x, y, z, up):
        """The highest floor under (x, y) no higher than z + up."""
        best, best_z = None, None
        for floor in self.floor_grid.near(x, y):
            f = floor.face
            if x < f.min[0] or x > f.max[0] or y < f.min[1] or y > f.max[1]:
                continue
            if not point_in_polygon_xy(x, y, f.points):
                continue
            fz = floor.z_at(x, y)
            if fz <= z + up and (best_z is None or fz > best_z):
                best, best_z = floor, fz
        return best, best_z

    def in_cylinder(self, x, y, z):
        for cx, cy, cz, radius, height in self.cylinders:
            if (cx - x) ** 2 + (cy - y) ** 2 < radius * radius and cz <= z + 60 and cz + height > z:
                return True
        return False

    def build_edges(self):
        for k, floor in enumerate(self.floors):
            pts = floor.face.points
            count = len(pts)
            signed = sum(pts[i][0] * pts[(i + 1) % count][1] - pts[(i + 1) % count][0] * pts[i][1]
                         for i in range(count))
            for i in range(count):
                a, b = pts[i], pts[(i + 1) % count]
                dx, dy = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dy)
                if length < 1.0:
                    continue
                # Outward in XY: to the right of the edge for a counter-clockwise outline.
                ox, oy = (dy / length, -dx / length) if signed > 0 else (-dy / length, dx / length)
                samples = max(1, int(length / SAMPLE_SPACING))
                for s in range(samples):
                    t = (s + 0.5) / samples
                    qx, qy = a[0] + dx * t, a[1] + dy * t
                    z0 = floor.z_at(qx, qy)
                    inner = (qx - ox * 2.0, qy - oy * 2.0)
                    px, py = qx + ox * REACH, qy + oy * REACH
                    land, z1 = self.floor_below(px, py, z0, self.step)
                    if land is None or land is floor:
                        continue
                    # This floor to the one beside it (down at most `drop`), and back (up at most `step`): a floor
                    # inside another's outline (a tread, a platform on it) is joined from its own edges.
                    there = z1 >= z0 - self.drop
                    back = z0 - z1 <= self.step and z1 >= z0 - self.step - self.drop
                    if not there and not back:
                        continue
                    if self.in_cylinder(px, py, z1):
                        continue
                    base = max(z0, z1)
                    blocked = False
                    for wall in self.wall_grid.along(inner, (px, py)):
                        for h in (base + 6.0, base + 60.0):
                            if wall.min[2] <= h <= wall.max[2] and crosses(wall, inner, (px, py), h):
                                blocked = True
                                break
                        if blocked:
                            break
                    if not blocked:
                        if there:
                            self.edges[k].add(self.index[id(land)])
                        if back:
                            self.edges[self.index[id(land)]].add(k)

    def climb_out(self, group):
        """The lowest rise from the group's floors to a floor beside it that is not in the group."""
        best = None
        for k in group:
            pts = self.floors[k].face.points
            count = len(pts)
            signed = sum(pts[i][0] * pts[(i + 1) % count][1] - pts[(i + 1) % count][0] * pts[i][1]
                         for i in range(count))
            for i in range(count):
                a, b = pts[i], pts[(i + 1) % count]
                dx, dy = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dy)
                if length < 1.0:
                    continue
                ox, oy = (dy / length, -dx / length) if signed > 0 else (-dy / length, dx / length)
                for s in range(max(1, int(length / SAMPLE_SPACING))):
                    t = (s + 0.5) / max(1, int(length / SAMPLE_SPACING))
                    qx, qy = a[0] + dx * t, a[1] + dy * t
                    z0 = self.floors[k].z_at(qx, qy)
                    land, z1 = self.floor_below(qx + ox * REACH, qy + oy * REACH, z0, 1000.0)
                    if land is not None and self.index[id(land)] not in group and z1 > z0:
                        best = z1 - z0 if best is None else min(best, z1 - z0)
        return best if best is not None else -1

    def reach(self, start, reverse=False):
        graph = self.edges
        if reverse:
            graph = [set() for _ in self.floors]
            for a, targets in enumerate(self.edges):
                for b in targets:
                    graph[b].add(a)
        seen = {start}
        queue = deque([start])
        while queue:
            a = queue.popleft()
            for b in graph[a]:
                if b not in seen:
                    seen.add(b)
                    queue.append(b)
        return seen

    def floor_of(self, x, y, z):
        floor, _ = self.floor_below(x, y, z, 8.0)
        return None if floor is None else self.index[id(floor)]


def clusters(level, faces):
    """Group trap floors that touch (one walks between them) into regions."""
    faces = set(faces)
    groups = []
    while faces:
        seed = faces.pop()
        group = {seed}
        queue = deque([seed])
        while queue:
            a = queue.popleft()
            for b in list(faces):
                if b in level.edges[a] or a in level.edges[b]:
                    faces.discard(b)
                    group.add(b)
                    queue.append(b)
        groups.append(group)
    return groups


def monster_rows(root):
    data = read_rows(tables(root, 'monster_data.txt'), 26)
    rows = {}
    for monster_id, f in data.items():
        flies = f[9].strip().upper().startswith('Y')
        stationary = f[10].strip().lower() == 'stationary'
        # Attack 1's missile (column Miss) or a spell used some of the time.
        missile = f[19].strip() not in ('', '0')
        spell = f[25].strip() not in ('', '0') and f[24].strip() not in ('', '0')
        rows[monster_id] = (f[1], flies, stationary, missile or spell)
    return rows


def audit(root, stem, step, drop, raised, allow, monsters):
    level = Level(root, stem, step, drop)
    start = level.scene['party_start_points'][0]['position']
    s = level.floor_of(start[0], start[1], start[2] + 4)
    lines, info = [], []
    if s is None:
        return [f'{stem}: no floor under the party start {start}'], []
    out = level.reach(s)
    back = level.reach(s, reverse=True)
    trap = out - back
    for group in clusters(level, trap):
        lo = [min(level.floors[k].face.min[i] for k in group) for i in range(3)]
        hi = [max(level.floors[k].face.max[i] for k in group) for i in range(3)]
        area = sum(level.floors[k].area for k in group)
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        if area < MIN_TRAP_AREA:
            continue
        if any(a[0] == stem and lo[0] - 1 <= a[1] <= hi[0] + 1 and lo[1] - 1 <= a[2] <= hi[1] + 1 for a in allow):
            info.append(f'{stem}: allowed trap at ({cx:.0f}, {cy:.0f})')
            continue
        climb = level.climb_out(group)
        textures = ','.join(sorted({level.floors[k].texture for k in group}))
        lines.append(f'{stem}: trap: {len(group)} floors ({textures}), climb out {climb:.0f}, x {lo[0]:.0f}..{hi[0]:.0f} y {lo[1]:.0f}..{hi[1]:.0f} '
                     f'z {lo[2]:.0f}..{hi[2]:.0f}, area {area:.0f}: monsters get in and cannot get out')
    for actor in level.scene['initial_state'].get('actors') or []:
        name, flies, stationary, ranged = monsters.get(int(actor['monster_info_id']), ('?', False, False, False))
        if flies or stationary:
            continue
        p = actor['position']
        k = level.floor_of(p['x'], p['y'], p['z'] + 4)
        label = f"actor {actor['actor_index']} {actor.get('name') or name} at {p['x']} {p['y']} {p['z']}"
        if k is None:
            lines.append(f'{stem}: no floor: {label}')
            continue
        if actor.get('immobile'):
            fz = level.floors[k].z_at(p['x'], p['y'])
            lows = [level.floors[b].face.min[2] for b in level.edges[k]]
            below = min(lows) if lows else fz
            if fz - below > raised:
                text = f'{stem}: sentry: immobile {label}, {fz - below:.0f} over the floor below'
                (info if ranged else lines).append(text + ('' if ranged else ': no ranged attack, it does nothing'))
            continue
        if k not in back:
            lines.append(f'{stem}: stranded: {label}: its floor does not lead back to the party start')
    summary = (f'{stem}: {len(level.floors)} floors, {len(out)} reached from the start, {len(trap)} trap floors: '
               f'{len(lines)} findings')
    return lines, info + [summary]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--maps', nargs='*', default=None)
    parser.add_argument('--step', type=float, default=40.0)
    parser.add_argument('--drop', type=float, default=100.0)
    parser.add_argument('--raised', type=float, default=48.0)
    parser.add_argument('--allow', nargs='*', default=[], help='<map>:<x>,<y> inside a trap region left on purpose')
    args = parser.parse_args()
    root = args.root.resolve()
    maps = root / 'worlds/hesper/maps'
    stems = args.maps or sorted(p.stem for p in maps.iterdir() if p.suffix == '.blv' and p.stem not in EXEMPT)
    allow = []
    for a in args.allow:
        stem, xy = a.split(':')
        x, y = xy.split(',')
        allow.append((stem, float(x), float(y)))
    monsters = monster_rows(root)
    total = 0
    for stem in stems:
        lines, info = audit(root, stem, args.step, args.drop, args.raised, allow, monsters)
        for line in lines + info:
            print(line)
        total += len(lines)
    print(f'{len(stems)} maps: {total} findings')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
