#!/usr/bin/env python3
"""Big monsters that cannot walk out of their part of a Hesper dungeon (lane PF, 2026-11-28).

The user: "crown pit fiend - too big collision body, can't get through some doors, gets stuck". The game moves an
indoor walker as two spheres of its collision radius, at its feet plus the radius and at its height less the radius
(IndoorMovementController), so a body wider than a passage or taller than a doorway stops at it. This reads each built
dungeon (`<map>.blv`, `.scene.yml`), lays a grid of points (--spacing) over its floors and keeps the points where a
body fits: no upright face or ceiling within its radius of its axis from a step's height (MaximumRise 50) to its top
(doors count as open; faces at most a step high are risers it climbs; the scene's decoration solids and the
decorations' cylinders count), and joins neighbours up a
step of at most 40 and down a drop of at most 100 (a flyer: any). Each placed monster that moves (not stationary nor
immobile) and each spawn point's families (tiers A-C), at their own size, must reach the party's start; one that
cannot, while the party's body (radius 37, height 192) can, is a finding: its body does not fit some passage between
them. A flyer is tested as a body standing on the floor (it passes a doorway only at the doorway's sill).

  python3 tests/body_fit.py [--root <asset root>] [--maps hh_d14 ...] [--body <radius>x<height> ...] [--table-sizes]
                            [--explain]

--body checks only the given bodies (say 85x324) from every placed actor and spawn point, whatever their rows;
--table-sizes takes a placed actor's size from monster_descriptors.txt instead of its map's frozen one (a row's new
size before the map is rebuilt); --explain lists, for each body that reaches less floor than the party, the doorway
or gap where it stops. A report, not a gate: the 2026-11-28 run still lists the bosses in their arenas, the Bulwarks
and the big flyers (lanes/PF.md); D12's pit beasts, lords and Nobles pass since lane DZ's ramps and bowls (H-109). Engine check of the method: tests/pf_pit_fiend_doors.yml.
"""
import argparse
from collections import defaultdict
import math
from pathlib import Path
import sys

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from actor_prop_overlap import ROOT, decoration_cylinders, read_rows, tables  # noqa: E402
from map_export import parse_blv_file  # noqa: E402

PORTAL = 0x1
UNTOUCHABLE = 0x20000000
FLOOR_NORMAL_Z = 0.70
MAXIMUM_RISE = 50.0
STEP = 40.0
DROP = 100.0
PARTY = (37.0, 192.0)
BUCKET = 256.0
# Contact this deep is a touch the movement slides along, not a block.
TOLERANCE = 2.0
# Smaller regions cut off (a niche behind a pillar, a corner) are not listed by --explain (in grid points).
MIN_REGION = 60
EXEMPT = {'hh_cinder': 'retired test field, H-45/MAP2_PLAN'}


class Face:
    def __init__(self, points):
        self.points = np.array(points, dtype=float)
        normal = np.zeros(3)
        for i in range(1, len(points) - 1):
            normal += np.cross(self.points[i] - self.points[0], self.points[i + 1] - self.points[0])
        length = np.linalg.norm(normal) or 1.0
        self.normal = normal / length
        self.offset = float(self.normal @ self.points[0])
        self.min = self.points.min(axis=0)
        self.max = self.points.max(axis=0)

    def distance(self, q):
        """Distance from each row of q (m x 3) to the face's polygon."""
        signed = q @ self.normal - self.offset
        projected = q - signed[:, None] * self.normal
        count = len(self.points)
        sides = np.empty((len(q), count))
        nearest = np.full(len(q), np.inf)
        for i in range(count):
            a, b = self.points[i], self.points[(i + 1) % count]
            edge = b - a
            sides[:, i] = np.cross(edge, projected - a) @ self.normal
            length = edge @ edge
            t = np.clip(((q - a) @ edge) / length, 0.0, 1.0) if length > 0 else np.zeros(len(q))
            d = q - (a + t[:, None] * edge)
            nearest = np.minimum(nearest, np.sqrt((d * d).sum(axis=1)))
        inside = np.all(sides >= -1e-6, axis=1) | np.all(sides <= 1e-6, axis=1)
        return np.where(inside, np.abs(signed), nearest)

    def floor_z(self, x, y):
        n = self.normal
        return (self.offset - n[0] * x - n[1] * y) / n[2]


def inside_polygon(x, y, points):
    inside = np.zeros(len(x), dtype=bool)
    count = len(points)
    for i in range(count):
        xi, yi = points[i][0], points[i][1]
        xj, yj = points[i - 1][0], points[i - 1][1]
        cross = (yi > y) != (yj > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            at = (xj - xi) * (y - yi) / (yj - yi) + xi
        inside ^= cross & (x < at)
    return inside


class Level:
    def __init__(self, root, stem, spacing):
        maps = root / 'worlds/hesper/maps'
        self.stem, self.spacing = stem, spacing
        self.scene = yaml.load((maps / f'{stem}.scene.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
        blv = parse_blv_file(maps / f'{stem}.blv')['payload']
        self.blv = blv
        door_faces = set()
        for door in self.scene['initial_state'].get('doors') or []:
            door_faces.update(door.get('face_ids') or [])
        vertices = [(v['x'], v['y'], v['z']) for v in blv['vertices']]
        floors, self.blockers = [], []
        for face in blv['faces']:
            if face['is_portal'] or face['attributes'] & (PORTAL | UNTOUCHABLE) or face['index'] in door_faces:
                continue
            points = [vertices[i] for i in face['vertex_indices'][:face['vertex_per_face_count']]]
            if len(points) < 3:
                continue
            f = Face(points)
            if f.normal[2] >= FLOOR_NORMAL_Z:
                floors.append(f)
            elif f.normal[2] > -FLOOR_NORMAL_Z and f.max[2] - f.min[2] <= MAXIMUM_RISE:
                # A stair's riser or a kerb: a step the body climbs, also when a tread shorter than its radius puts
                # the next riser within it (the path planner's isSteppableRiser).
                continue
            else:
                self.blockers.append(f)
        cylinder_rows = decoration_cylinders(root)
        self.cylinders = []
        for entity in blv['entities']:
            row = cylinder_rows.get(int(entity.get('decoration_list_id', -2)) + 1)
            if row is not None:
                p = entity['position']
                self.cylinders.append((p['x'], p['y'], p['z'], row[0], row[1]))
        # Grid points on the floors: (i, j) cell and the floor's height there; stacked floors give several.
        keys = {}
        xs, ys, zs, cells = [], [], [], []
        for f in floors:
            i0, i1 = math.ceil(f.min[0] / spacing), math.floor(f.max[0] / spacing)
            j0, j1 = math.ceil(f.min[1] / spacing), math.floor(f.max[1] / spacing)
            if i1 < i0 or j1 < j0:
                continue
            gi, gj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing='ij')
            gi, gj = gi.ravel(), gj.ravel()
            px, py = gi * spacing, gj * spacing
            keep = inside_polygon(px.astype(float), py.astype(float), f.points)
            for i, j, x, y in zip(gi[keep], gj[keep], px[keep], py[keep]):
                z = float(f.floor_z(x, y))
                key = (int(i), int(j), round(z / 8))
                if key in keys:
                    continue
                keys[key] = len(xs)
                xs.append(float(x))
                ys.append(float(y))
                zs.append(z)
                cells.append((int(i), int(j)))
        self.x, self.y, self.z = np.array(xs), np.array(ys), np.array(zs)
        self.cells = cells
        self.by_cell = defaultdict(list)
        for k, cell in enumerate(cells):
            self.by_cell[cell].append(k)
        self.buckets = defaultdict(list)
        for k in range(len(xs)):
            self.buckets[(math.floor(xs[k] / BUCKET), math.floor(ys[k] / BUCKET))].append(k)
        self.buckets = {key: np.array(value) for key, value in self.buckets.items()}
        self.fits = {}

    def candidates(self, lo, hi):
        out = []
        for bx in range(math.floor(lo[0] / BUCKET), math.floor(hi[0] / BUCKET) + 1):
            for by in range(math.floor(lo[1] / BUCKET), math.floor(hi[1] / BUCKET) + 1):
                if (bx, by) in self.buckets:
                    out.append(self.buckets[(bx, by)])
        return np.concatenate(out) if out else np.zeros(0, dtype=int)

    def fit(self, radius, height):
        """For each grid point, does a body of this radius and height stand there?"""
        key = (radius, height)
        if key in self.fits:
            return self.fits[key]
        ok = np.ones(len(self.x), dtype=bool)
        low = radius
        high = max(low, height - radius)
        count = max(1, math.ceil((high - low) / (radius * 0.5))) + 1
        offsets = np.linspace(low, high, count)
        for f in self.blockers:
            k = self.candidates(f.min - radius, f.max + radius)
            if not len(k):
                continue
            x, y, z = self.x[k], self.y[k], self.z[k]
            near = (x >= f.min[0] - radius) & (x <= f.max[0] + radius) & (y >= f.min[1] - radius) \
                & (y <= f.max[1] + radius) & (f.max[2] > z + MAXIMUM_RISE) & (f.min[2] < z + height) & ok[k]
            k = k[near]
            if not len(k):
                continue
            hit = np.zeros(len(k), dtype=bool)
            for offset in offsets:
                q = np.stack([self.x[k], self.y[k], self.z[k] + offset], axis=1)
                hit |= f.distance(q) < radius - TOLERANCE
            ok[k[hit]] = False
        for cx, cy, cz, cradius, cheight in self.cylinders:
            reach = radius + cradius - TOLERANCE
            k = self.candidates((cx - reach, cy - reach), (cx + reach, cy + reach))
            if not len(k):
                continue
            hit = ((self.x[k] - cx) ** 2 + (self.y[k] - cy) ** 2 < reach * reach) & (cz < self.z[k] + height) \
                & (cz + cheight > self.z[k] + MAXIMUM_RISE)
            ok[k[hit]] = False
        self.fits[key] = ok
        return ok

    def reaching(self, ok, target, flies=False):
        """The fitting points from which the body walks (or flies: any rise or drop) to `target` (point indices)."""
        step, drop = (1e9, 1e9) if flies else (STEP, DROP)
        seen = set(k for k in target if ok[k])
        stack = list(seen)
        while stack:
            b = stack.pop()
            bi, bj = self.cells[b]
            bz = self.z[b]
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    for a in self.by_cell.get((bi + di, bj + dj), ()):
                        if a in seen or not ok[a]:
                            continue
                        # a walks to b: up at most a step, down at most a drop.
                        rise = bz - self.z[a]
                        if rise <= step and -rise <= drop:
                            seen.add(a)
                            stack.append(a)
        return seen

    def points_near(self, x, y, z, ok, reach=48.0, flies=False):
        """Fitting grid points around a position on its floor (the body standing there, or nudged a little); for a
        flyer, on the highest floor under it."""
        d2 = (self.x - x) ** 2 + (self.y - y) ** 2
        if flies:
            under = (d2 <= reach * reach) & (self.z <= z + 24.0)
            if not under.any():
                return set()
            z = float(self.z[under].max())
        near = (d2 <= reach * reach) & (np.abs(self.z - z) <= 24.0) & ok
        return set(np.nonzero(near)[0].tolist())


def openings(stem):
    """Each wall opening of the map's source (maps/<key>/rooms.yml): (id, x, y, width, height)."""
    source = HERE.parent / 'maps' / stem.removeprefix('hh_') / 'rooms.yml'
    if not source.exists():
        return []
    sys.path.insert(0, str(source.parents[1]))
    from kit import door_spans  # noqa: E402
    data = yaml.load(source.read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
    rooms = {r['id']: r for r in data['rooms'] if 'outline' in r and 'ceiling' in r}
    result = []
    for o in data.get('openings') or []:
        if o.get('in') == 'floor' or o['from'] not in rooms or o['to'] not in rooms:
            continue
        spans = door_spans(list(rooms.values()), [o])[o['from']]
        if not spans:
            continue
        edge, lo, hi, bottom, top = spans[0]
        outline = rooms[o['from']]['outline']
        p0, p1 = outline[edge], outline[(edge + 1) % len(outline)]
        length = math.dist(p0, p1)
        mid = (lo + hi) / 2 / length
        result.append((o['id'], p0[0] + (p1[0] - p0[0]) * mid, p0[1] + (p1[1] - p0[1]) * mid, hi - lo, top - bottom))
    return result


def chokes(level, body, party_ok, party_reach, seen):
    """Where the body stops: for each part of the party's floor the body fits but never reaches, the place on the
    party's shortest way from the body's reach into it where the body does not fit (a doorway, a stair, a gap)."""
    ok = level.fit(*body)
    beyond = {k for k in party_reach if ok[k] and k not in seen}
    parent = {k: None for k in seen if k in party_reach}
    frontier = list(parent)
    found = []
    while frontier and beyond:
        following = []
        for b in frontier:
            bi, bj = level.cells[b]
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for a in level.by_cell.get((bi + di, bj + dj), ()):
                        if a in parent or a not in party_reach or abs(level.z[a] - level.z[b]) > DROP:
                            continue
                        parent[a] = b
                        if a in beyond:
                            # The not-fitting stretch walked through to get here.
                            path, k = [], b
                            while k is not None and not ok[k]:
                                path.append(k)
                                k = parent[k]
                            # The whole region behind it counts as found.
                            region = level.reaching(ok, {a})
                            found.append((path or [a], len(region)))
                            for c in region:
                                beyond.discard(c)
                                parent.setdefault(c, a)
                        else:
                            following.append(a)
        frontier = following
    return found


def monster_rows(root):
    data = read_rows(tables(root, 'monster_data.txt'), 26)
    sizes = read_rows(tables(root, 'monster_descriptors.txt'), 4)
    rows = {}
    for monster_id, f in data.items():
        if monster_id not in sizes:
            continue
        flies = f[9].strip().upper().startswith('Y')
        stationary = f[10].strip().lower() == 'stationary'
        rows[monster_id] = (f[1], int(sizes[monster_id][3]), int(sizes[monster_id][2]), flies, stationary,
                            sizes[monster_id][1])
    return rows


def spawn_families(root, stem):
    """Spawn slot (1-3) -> the descriptor family name map_stats.txt gives the map (M1, M2, M3)."""
    for line in tables(root, 'map_stats.txt')[0].read_text(encoding='utf-8').splitlines():
        f = line.split('\t')
        if len(f) > 25 and f[2] == f'{stem}.blv':
            return {1: f[16], 2: f[20], 3: f[24]}
    return {}


def audit(root, stem, spacing, monsters, bodies, explain=False, table_sizes=False):
    level = Level(root, stem, spacing)
    party_ok = level.fit(*PARTY)
    start = level.scene['party_start_points'][0]['position']
    target = level.points_near(start[0], start[1], start[2], party_ok, 96.0)
    if not target:
        return [f'{stem}: no fitting floor at the party start {start}'], []
    party_reach = level.reaching(party_ok, target)
    checks = []
    for actor in level.scene['initial_state'].get('actors') or []:
        row = monsters.get(int(actor['monster_info_id']))
        if row is None:
            continue
        name, radius, height, flies, stationary, _ = row
        if stationary or actor.get('immobile'):
            continue
        p = actor['position']
        label = f"actor {actor['actor_index']} {actor.get('name') or name} ({actor['monster_info_id']})"
        frozen = (radius, height) if table_sizes else (actor.get('radius') or radius, actor.get('height') or height)
        for body in bodies or [frozen]:
            checks.append((label, p['x'], p['y'], p['z'], (*body[:2], flies)))
    families = spawn_families(root, stem)
    for spawn in level.blv['spawns'] if isinstance(level.blv['spawns'], list) else []:
        p = spawn['position']
        family = families.get(spawn['spawn_index'])
        if not family:
            continue
        tier_bodies = sorted({(r[1], r[2], r[3]) for r in monsters.values()
                              if r[5].startswith(family + ' ') and r[5][len(family) + 1:] in ('A', 'B', 'C')
                              and not r[4]})
        for body in [(*b, False) for b in bodies] or tier_bodies:
            checks.append((f"spawn {spawn['index']} {family}", p['x'], p['y'], p['z'], body))
    lines, info = [], []
    reach = {}
    party_flight = None
    for label, x, y, z, (radius, height, flies) in checks:
        radius, height = float(radius), float(height)
        key = (radius, height, flies)
        if key not in reach:
            reach[key] = level.reaching(level.fit(radius, height), target, flies)
        here_party = level.points_near(x, y, z, party_ok, flies=flies)
        if flies and party_flight is None:
            party_flight = level.reaching(party_ok, target, True)
        if not here_party & (party_flight if flies else party_reach):
            continue  # floor_traps.py's business: nothing leaves this place
        ok = level.fit(radius, height)
        here = level.points_near(x, y, z, ok, max(48.0, radius), flies)
        text = f"{stem}: {label} at {x} {y} {z}, body {radius:.0f}x{height:.0f}{' flying' if flies else ''}"
        if not here:
            lines.append(text + ': does not fit where it stands')
        elif not here & reach[key]:
            lines.append(text + ': cannot reach the party start (a passage on the way is too narrow or too low)')
    doors = openings(stem) if explain else []
    for (radius, height, flies), seen in sorted(reach.items()):
        share = len(seen & party_reach) / max(1, len(party_reach))
        info.append(f"{stem}: body {radius:.0f}x{height:.0f}{' flying' if flies else ''} reaches {share:.0%} of the "
                    f"floor the party reaches")
        if not explain or share > 0.995:
            continue
        for group, behind in chokes(level, (radius, height), party_ok, party_reach, seen):
            if behind < MIN_REGION:
                continue
            gx, gy = float(level.x[group].mean()), float(level.y[group].mean())
            gz = float(level.z[group].min())
            near = min(doors, key=lambda d: math.hypot(d[1] - gx, d[2] - gy), default=None)
            where = ''
            if near is not None and math.hypot(near[1] - gx, near[2] - gy) <= 320:
                where = f', {near[0]} ({near[3]:.0f} wide, {near[4]:.0f} high)'
            info.append(f'{stem}:   stops at ({gx:.0f}, {gy:.0f}, {gz:.0f}){where}: {behind * spacing ** 2 / 1e6:.2f} '
                        f'million square units behind it')
    info.append(f'{stem}: {len(level.x)} floor points, {len(checks)} checks: {len(lines)} findings')
    return lines, info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--maps', nargs='*', default=None)
    parser.add_argument('--spacing', type=float, default=16.0)
    parser.add_argument('--body', nargs='*', default=[], help='<radius>x<height> bodies to check instead of the rows')
    parser.add_argument('--table-sizes', action='store_true',
                        help="placed actors at their row's size in monster_descriptors.txt, not the map's frozen one")
    parser.add_argument('--explain', action='store_true', help='list where each body that falls short stops')
    args = parser.parse_args()
    root = args.root.resolve()
    maps = root / 'worlds/hesper/maps'
    stems = args.maps or sorted(p.stem for p in maps.iterdir() if p.suffix == '.blv' and p.stem not in EXEMPT)
    bodies = [tuple(float(v) for v in b.split('x')) for b in args.body]
    monsters = monster_rows(root)
    total = 0
    for stem in stems:
        lines, info = audit(root, stem, args.spacing, monsters, bodies, args.explain, args.table_sizes)
        for line in lines + info:
            print(line, flush=True)
        total += len(lines)
    print(f'{len(stems)} maps: {total} findings')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
