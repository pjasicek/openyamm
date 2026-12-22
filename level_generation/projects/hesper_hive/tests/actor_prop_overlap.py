#!/usr/bin/env python3
"""Monsters that start inside a prop's collision on the Hesper maps (lane SP, 2026-11-27; roofs OY-863, 2026-12-22).

A monster placed or spawned inside a decoration's solid (the invisible collision model the map build raises under a
glass spire, a skull or a fire bowl) or cut by a wall stays where it is: on Kreegfall a Pyre-Gog in a glass spire
pursued the party for minutes without moving and shot from inside the spire. This reads every built Hesper map
(`<map>.odm` or `.blv`, its `.scene.yml`) and checks each placed actor and each spawn point's body:

- inside: the body's middle lies inside a decoration solid (outdoors a `collision:` model, indoors the scene's
  `decoration_collision_faces`): a vertical line up from it crosses the solid's faces an odd number of times;
- wall: a blocking, upright face (not a floor or a ceiling, not a portal) cuts into the body deeper than --depth;
- roof: a solid hangs over the body's middle and lower than the body is tall, so its underside cuts into the body
  deeper than --depth (outdoors; indoors the game settles a body as it loads). The great skull's collision is a slab
  100 to 180 over the ground: Vharakesh's whelps and Troopers stood under it with their backs in the bone and never
  got out (OY-863, tried in the game: ten of ten). A solid lower than the middle is climbed over, and a body at a
  solid's flank slides out: neither is reported;
- cylinder: the body overlaps a decoration's collision cylinder (decoration_data.txt radius and height);
- sealed: a walker stands free under a decoration solid but cannot walk out from under it (a cave under a prop whose
  ways out are narrower than a body; flyers rise out and are not checked).

The body is the one the game moves: outdoors radius 40 for a walker and its own for a flyer (OutdoorWorldRuntime's
actorCollisionRadius), indoors its own; from the feet to its height. A spawn point is checked as a walker 120 tall, and
outdoors every place the game can give its monsters (spawn_places) with each tier's own body; a roof there is a note,
to be tried in the game (Kreegfall's under the leviathan's rib and by a glass spire all got out, 2026-12-22). Indoors the game looks
for a clear place itself (resolveIndoorEncounterPlacement): list the live ones with `actor remaining`, --positions.
`--positions <file>` checks the monsters of a debug console `actor remaining` listing instead (a save's live ones,
on the one map given with --maps). Exit 1 on any finding.

  python3 tests/actor_prop_overlap.py [--root <asset root>] [--maps hh_kreegfall ...] [--positions remaining.txt]
"""
import argparse
import math
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/mm_export'))
from map_export import parse_blv_file, parse_odm_file  # noqa: E402

WALKER_RADIUS = 40.0
SPAWN_HEIGHT = 120
SEAL_STEP = 48
SEAL_REACH = 2048
UNTOUCHABLE = 0x20000000
UPRIGHT_NORMAL_Z = 0.70
# Maps left out of the default list, each with its reason.
EXEMPT = {'hh_cinder': 'retired test field, H-45/MAP2_PLAN (no route reaches it; 7 findings left as they are)'}


def read_rows(paths, width):
    rows = {}
    for path in paths:
        if not path.exists():
            continue
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            fields = line.split('\t')
            if len(fields) >= width and fields[0].strip().isdigit():
                rows.setdefault(int(fields[0]), fields)
    return rows


def tables(root, name):
    """The hesper world's table first, then the engine's: the first that lists a row wins."""
    return [root / 'worlds/hesper/data_tables' / name, root / 'engine/data_tables' / name]


def monster_bodies(root):
    """Monster id -> (name, height, own radius, flies, stationary)."""
    data = read_rows(tables(root, 'monster_data.txt'), 11)
    bodies = {}
    for monster_id, fields in read_rows(tables(root, 'monster_descriptors.txt'), 4).items():
        row = data.get(monster_id)
        flies = row is not None and row[9].strip().upper().startswith('Y')
        stationary = row is not None and row[10].strip().lower() == 'stationary'
        bodies[monster_id] = (fields[1], int(fields[2]), int(fields[3]), flies, stationary)
    return bodies


def decoration_cylinders(root):
    """Decoration row number -> (radius, height, name), for those with a collision radius. A map's entity names its
    decoration by the row number less 1 (decoration_list_id)."""
    cylinders = {}
    for row, fields in read_rows(tables(root, 'decoration_data.txt'), 6).items():
        try:
            radius, height = int(fields[4]), int(fields[5])
        except ValueError:
            continue
        if radius > 0:
            cylinders[row] = (radius, height, fields[1])
    return cylinders


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Face:
    __slots__ = ('index', 'points', 'normal', 'offset', 'min', 'max')

    def __init__(self, index, points):
        self.index, self.points = index, points
        normal = (0.0, 0.0, 0.0)
        for i in range(1, len(points) - 1):
            c = cross(sub(points[i], points[0]), sub(points[i + 1], points[0]))
            normal = (normal[0] + c[0], normal[1] + c[1], normal[2] + c[2])
        length = math.sqrt(dot(normal, normal)) or 1.0
        self.normal = (normal[0] / length, normal[1] / length, normal[2] / length)
        self.offset = dot(self.normal, points[0])
        self.min = tuple(min(p[k] for p in points) for k in range(3))
        self.max = tuple(max(p[k] for p in points) for k in range(3))


class Solid:
    """A group of faces: a model outdoors, the decoration solids or the rooms indoors. `shell`: a closed solid the
    inside test applies to (a decoration's collision), not a room or a landmark one may stand under."""

    def __init__(self, name, faces, shell):
        self.name, self.faces, self.shell = name, faces, shell
        self.min = tuple(min(f.min[k] for f in faces) for k in range(3))
        self.max = tuple(max(f.max[k] for f in faces) for k in range(3))


def point_in_polygon_xy(x, y, points):
    inside = False
    j = len(points) - 1
    for i in range(len(points)):
        xi, yi = points[i][0], points[i][1]
        xj, yj = points[j][0], points[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def segment_distance(p, a, b):
    ab = sub(b, a)
    length = dot(ab, ab)
    t = 0.0 if length <= 0 else max(0.0, min(1.0, dot(sub(p, a), ab) / length))
    d = sub(p, (a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t))
    return math.sqrt(dot(d, d))


def face_distance(face, p):
    """Distance from a point to the face's polygon."""
    signed = dot(face.normal, p) - face.offset
    q = (p[0] - face.normal[0] * signed, p[1] - face.normal[1] * signed, p[2] - face.normal[2] * signed)
    count = len(face.points)
    sign = 0
    inside = True
    for i in range(count):
        a, b = face.points[i], face.points[(i + 1) % count]
        side = dot(cross(sub(b, a), sub(q, a)), face.normal)
        if abs(side) < 1e-6:
            continue
        s = 1 if side > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            inside = False
            break
    if inside:
        return abs(signed)
    return min(segment_distance(p, face.points[i], face.points[(i + 1) % count]) for i in range(count))


def outdoor_solids(odm):
    solids = []
    for model in odm['bmodels']:
        vertices = [(v['x'], v['y'], v['z']) for v in model['vertices']]
        faces = []
        for face in model['faces']:
            points = [vertices[i] for i in face['vertex_indices'][:face['vertex_count']]]
            if len(points) >= 3 and not face['attributes'] & UNTOUCHABLE:
                faces.append(Face(face['index'], points))
        if faces:
            solids.append(Solid(f"model {model['index']} {model['name']}", faces,
                                model['name'].startswith('collision:')))
    return solids


def indoor_solids(blv, decoration_faces):
    vertices = [(v['x'], v['y'], v['z']) for v in blv['vertices']]
    shells, rooms = [], []
    for face in blv['faces']:
        if face['is_portal'] or face['attributes'] & UNTOUCHABLE:
            continue
        points = [vertices[i] for i in face['vertex_indices'][:face['vertex_per_face_count']]]
        if len(points) >= 3:
            (shells if face['index'] in decoration_faces else rooms).append(Face(face['index'], points))
    solids = []
    if shells:
        solids.append(Solid('decoration solids', shells, True))
    if rooms:
        solids.append(Solid('rooms', rooms, False))
    return solids


def audit_body(solids, cylinders, x, y, z, radius, height, depth):
    """(kind, what, detail) for each finding of one body."""
    problems = []
    top = z + height
    middle = z + height * 0.5
    low = z + radius + 1.0
    high = max(low, top - radius - 1.0)
    samples = (low, (low + high) * 0.5, high)
    for solid in solids:
        if x + radius < solid.min[0] or x - radius > solid.max[0] or y + radius < solid.min[1] \
                or y - radius > solid.max[1] or top < solid.min[2] or z > solid.max[2]:
            continue
        if solid.shell:
            crossings = 0
            for face in solid.faces:
                if abs(face.normal[2]) < 1e-4 or x < face.min[0] or x > face.max[0] or y < face.min[1] \
                        or y > face.max[1] or face.max[2] <= middle or not point_in_polygon_xy(x, y, face.points):
                    continue
                if (face.offset - face.normal[0] * x - face.normal[1] * y) / face.normal[2] > middle:
                    crossings += 1
            if crossings % 2 == 1:
                problems.append(('inside', solid.name, f'its middle {middle:.0f} is inside it'))
                continue
        worst = None
        for face in solid.faces:
            if abs(face.normal[2]) >= UPRIGHT_NORMAL_Z or face.max[0] < x - radius or face.min[0] > x + radius \
                    or face.max[1] < y - radius or face.min[1] > y + radius or face.max[2] < z or face.min[2] > top:
                continue
            for sample in samples:
                cut = radius - face_distance(face, (x, y, sample))
                if cut > depth and (worst is None or cut > worst[0]):
                    worst = (cut, face.index)
        if worst is not None:
            problems.append(('wall', solid.name, f'face {worst[1]} cuts {worst[0]:.0f} into it'))
    for cx, cy, cz, cradius, cheight, cname in cylinders:
        reach = radius + cradius - depth
        if (cx - x) ** 2 + (cy - y) ** 2 < reach * reach and cz < top and cz + cheight > z:
            cut = radius + cradius - math.hypot(cx - x, cy - y)
            problems.append(('cylinder', f'decoration {cname}', f'radius {cradius} cuts {cut:.0f} into it'))
    return problems


def roofed_in(solids, x, y, z, radius, height, depth):
    """(what, detail) when a solid hangs over the body's middle and its near-level faces cut into the body."""
    low = z + radius + 1.0
    middle = z + height * 0.5
    high = max(low, z + height - radius - 1.0)
    for solid in solids:
        if not (solid.min[0] <= x <= solid.max[0] and solid.min[1] <= y <= solid.max[1]) \
                or solid.max[2] <= middle or solid.min[2] > z + height:
            continue
        level = [f for f in solid.faces if abs(f.normal[2]) > 0.5 and f.max[2] > middle]
        over = sorted(h for h in ((f.offset - f.normal[0] * x - f.normal[1] * y) / f.normal[2] for f in level
                                  if f.min[0] <= x <= f.max[0] and f.min[1] <= y <= f.max[1]
                                  and point_in_polygon_xy(x, y, f.points)) if h > middle)
        if len(over) < 2:
            continue
        cut = max((radius - face_distance(f, (x, y, at)) for f in level for at in (low, middle, high)
                   if f.min[0] <= x + radius and f.max[0] >= x - radius
                   and f.min[1] <= y + radius and f.max[1] >= y - radius), default=0.0)
        if cut > depth:
            return solid.name, f'hangs {over[0] - z:.0f} to {over[-1] - z:.0f} over its feet and cuts {cut:.0f} into it'
    return None


def sealed_under(solids, x, y, z, radius, height, depth):
    """(what, detail) when a walker standing free under a decoration solid cannot walk out from under it.

    The horn spire's first collision held a cave under its trunk, walled in by roots closer together than any body:
    Kreegfall's Ashgate Drudge stood in it, free, and no one could reach it (2026-12-02). A walker's centre moves on a
    48 grid at its own height, from where it stands to past the solid's edge (at most SEAL_REACH away)."""
    middle = z + height * 0.5
    for solid in solids:
        if not solid.shell or not (solid.min[0] < x < solid.max[0] and solid.min[1] < y < solid.max[1]) \
                or solid.max[2] <= middle:
            continue
        roofed = any(abs(f.normal[2]) >= 1e-4 and f.min[0] <= x <= f.max[0] and f.min[1] <= y <= f.max[1]
                     and point_in_polygon_xy(x, y, f.points)
                     and (f.offset - f.normal[0] * x - f.normal[1] * y) / f.normal[2] > middle for f in solid.faces)
        if not roofed:
            continue
        x0, x1 = max(solid.min[0] - 96, x - SEAL_REACH), min(solid.max[0] + 96, x + SEAL_REACH)
        y0, y1 = max(solid.min[1] - 96, y - SEAL_REACH), min(solid.max[1] + 96, y + SEAL_REACH)
        near = [f for f in solid.faces if f.max[0] >= x0 - radius and f.min[0] <= x1 + radius
                and f.max[1] >= y0 - radius and f.min[1] <= y1 + radius]
        local = [Solid(solid.name, near, True)] if near else []
        columns, rows = int((x1 - x0) // SEAL_STEP) + 1, int((y1 - y0) // SEAL_STEP) + 1
        start = (min(max(round((y - y0) / SEAL_STEP), 0), rows - 1), min(max(round((x - x0) / SEAL_STEP), 0), columns - 1))
        seen, stack = {start}, [start]
        while stack:
            row, column = stack.pop()
            if row in (0, rows - 1) or column in (0, columns - 1):
                break
            for step in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cell = (row + step[0], column + step[1])
                if cell not in seen and not audit_body(local, [], x0 + cell[1] * SEAL_STEP, y0 + cell[0] * SEAL_STEP,
                                                       z, radius, height, depth):
                    seen.add(cell)
                    stack.append(cell)
        else:
            return solid.name, f'walled in under it ({len(seen) * SEAL_STEP * SEAL_STEP // 1000}k square units)'
    return None


def encounter_slots(root, map_name):
    """Encounter slot 1..3 -> (monster picture name, most monsters at once), from the world's map_stats.txt."""
    for line in (root / 'worlds/hesper/data_tables/map_stats.txt').read_text(encoding='utf-8').splitlines():
        fields = line.split('\t')
        if len(fields) > 2 and fields[0].isdigit() and fields[2].lower() == map_name:
            names = [i for i, field in enumerate(fields) if field.startswith('HH ')][::2]
            return {slot: (fields[i], int(fields[i + 3].strip().split('-')[-1])) for slot, i in enumerate(names, 1)}
    return {}


def spawn_places(point, radius, index, slots, bodies):
    """(monster id, body, x, y) for every first place of a spawn point's monsters outdoors: tiers A to C, every group
    size (GameplayEncounterSpawn's rings of eight; when a place is taken the game goes on to `later` ones)."""
    if index in slots:
        slot, tiers = index, 'ABC'
    elif 4 <= index <= 12:
        slot, tiers = (index - 4) % 3 + 1, 'ABC'[(index - 4) // 3]
    else:
        return
    if slot not in slots:
        return
    picture, most = slots[slot]
    by_name = {body[0]: (monster, body) for monster, body in bodies.items()}
    for tier in tiers:
        monster, body = by_name.get(f'{picture} {tier}', (None, None))
        if body is None:
            continue
        base = max(radius, 96, max(body[2], 32) * 2 + 16)

        def place(ordinal):
            if ordinal == 0:
                return point['x'], point['y']
            ring, slot_angle = (ordinal - 1) // 8, 2 * math.pi * ((ordinal - 1) % 8) / 8
            reach = base * (1 + 0.75 * ring)
            return point['x'] + reach * math.cos(slot_angle), point['y'] + reach * math.sin(slot_angle)

        for count in range(1, most + 1):
            for ordinal in range(count):
                yield monster, body, [place(ordinal + later * count) for later in range(17)]


def ground_under(solids, terrain, x, y, z):
    """The height the game stands a spawned body on: the terrain or a near-level face up to 128 over the point."""
    best = max(terrain(x, y), z)
    for solid in solids:
        if solid.min[0] <= x <= solid.max[0] and solid.min[1] <= y <= solid.max[1]:
            for face in solid.faces:
                if face.normal[2] > 0.5 and face.min[0] <= x <= face.max[0] and face.min[1] <= y <= face.max[1] \
                        and point_in_polygon_xy(x, y, face.points):
                    height = (face.offset - face.normal[0] * x - face.normal[1] * y) / face.normal[2]
                    if best < height <= z + 128:
                        best = height
    return best


def parse_positions(path):
    result = []
    for line in Path(path).read_text().splitlines():
        match = re.search(r'#(\d+) (.*) \((\d+)\) at (-?\d+) (-?\d+) (-?\d+)', line)
        if match:
            index, name, monster, x, y, z = match.groups()
            result.append((f'#{index} {name}', int(monster), int(x), int(y), int(z)))
    return result


def audit_map(root, stem, bodies, cylinder_rows, positions, depth, suggest=False):
    maps = root / 'worlds/hesper/maps'
    scene = yaml.load((maps / f'{stem}.scene.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
    outdoor = (maps / f'{stem}.odm').exists()
    if outdoor:
        geometry = parse_odm_file(maps / f'{stem}.odm')['payload']
        solids = outdoor_solids(geometry)
        entities = scene.get('entities') or []
        spawns = [(s['spawn_index'], s['position']) for s in scene.get('spawns') or []]
    else:
        geometry = parse_blv_file(maps / f'{stem}.blv')['payload']
        solids = indoor_solids(geometry, set(scene.get('decoration_collision_faces') or []))
        entities = geometry['entities']
        spawns = [(s['index'], s['position']) for s in geometry['spawns']]
    cylinders = []
    for index, entity in enumerate(entities):
        row = cylinder_rows.get(int(entity.get('decoration_list_id', -2)) + 1)
        if row is not None:
            p = entity['position']
            cylinders.append((p['x'], p['y'], p['z'], row[0], row[1], f"{index} {row[2]}"))
    checked = []
    if positions is not None:
        checked = [(label, monster, x, y, z, None) for label, monster, x, y, z in positions]
    else:
        for actor in scene.get('initial_state', {}).get('actors') or []:
            p = actor['position']
            checked.append((f"actor {actor['actor_index']}", int(actor['monster_info_id']), p['x'], p['y'], p['z'],
                            actor.get('radius')))
    lines, notes = [], []
    places = 0

    def nearest_free(x, y, z, radius, height):
        """The nearest place on rings of 48 (out to 1,152) where the body meets nothing, at the same height: a
        suggestion for the map source (indoors the floor there is not checked)."""
        for ring in range(1, 25):
            for slot in range(6 * ring):
                a = 2 * math.pi * slot / (6 * ring)
                px, py = round(x + 48 * ring * math.cos(a)), round(y + 48 * ring * math.sin(a))
                if not audit_body(solids, cylinders, px, py, z, radius, height, depth) \
                        and not (outdoor and roofed_in(solids, px, py, z, radius, height, depth)):
                    return f' (free at [{px}, {py}])'
        return ''

    for label, monster, x, y, z, stored_radius in checked:
        name, height, own_radius, flies, stationary = bodies.get(monster, ('?', 120, 40, False, False))
        if stationary:
            continue
        own = stored_radius if stored_radius else own_radius
        radius = float(own) if not outdoor or (flies and own > 0) else WALKER_RADIUS
        problems = audit_body(solids, cylinders, x, y, z, radius, height, depth)
        if not problems and outdoor:
            roofed = roofed_in(solids, x, y, z, radius, height, depth)
            problems = [('roof', *roofed)] if roofed else []
        if not problems and not flies:
            sealed = sealed_under(solids, x, y, z, radius, height, depth)
            problems = [('sealed', *sealed)] if sealed else []
        for kind, what, detail in problems:
            # Indoors the game settles a monster against its room's walls (and a flyer over a solid) as it loads:
            # those are listed, not failed.
            soft = not outdoor and (what == 'rooms' or flies)
            (notes if soft else lines).append(f'{stem}: {kind}: {label} {name} ({monster}) at {x} {y} {z} (radius {radius:.0f}, height '
                         f'{height}): {what}, {detail}' + (nearest_free(x, y, z, radius, height) if suggest and not soft else ''))
    if positions is None:
        for index, p in spawns:
            problems = audit_body(solids, cylinders, p['x'], p['y'], p['z'], WALKER_RADIUS, SPAWN_HEIGHT, depth)
            if not problems and outdoor:
                roofed = roofed_in(solids, p['x'], p['y'], p['z'], WALKER_RADIUS, SPAWN_HEIGHT, depth)
                problems = [('roof', *roofed)] if roofed else []
            if not problems:
                sealed = sealed_under(solids, p['x'], p['y'], p['z'], WALKER_RADIUS, SPAWN_HEIGHT, depth)
                problems = [('sealed', *sealed)] if sealed else []
            for kind, what, detail in problems:
                # Outdoors a body leaves a cylinder it starts in: tried on Vharakesh's spawn point 6, in a hot scoria.
                soft = what == 'rooms' if not outdoor else kind == 'cylinder'
                (notes if soft else lines).append(
                    f"{stem}: {kind}: spawn point {index} at {p['x']} {p['y']} {p['z']}: {what}, {detail}"
                    + (nearest_free(p['x'], p['y'], p['z'], WALKER_RADIUS, SPAWN_HEIGHT) if suggest and not soft else ''))
        if outdoor:
            side, heights = geometry['terrain_side'], geometry['height_map']

            def terrain(x, y):
                column, row = x / 512 + side / 2, side / 2 - y / 512
                i, j = min(max(int(column), 0), side - 2), min(max(int(row), 0), side - 2)
                fx, fy = column - i, row - j
                north = heights[j * side + i] * (1 - fx) + heights[j * side + i + 1] * fx
                south = heights[(j + 1) * side + i] * (1 - fx) + heights[(j + 1) * side + i + 1] * fx
                return 32 * (north * (1 - fy) + south * fy)

            slots = encounter_slots(root, f'{stem}.odm')
            for spawn in (s for s in scene.get('spawns') or [] if s['type_id'] == 3):
                p = spawn['position']
                near = [s for s in solids if s.min[0] < p['x'] + 1200 and s.max[0] > p['x'] - 1200
                        and s.min[1] < p['y'] + 1200 and s.max[1] > p['y'] - 1200]
                seen = set()
                for monster, body, tries in spawn_places(p, spawn['radius'], spawn['index'], slots, bodies):
                    name, height, own, flies, _ = body
                    radius = float(own) if flies and own > 0 else WALKER_RADIUS
                    key = (monster, tuple(tries))
                    if key in seen:
                        continue
                    seen.add(key)
                    # As the game: the first place no wall cuts into, else the ring's own.
                    stands = [(x, y, ground_under(near, terrain, x, y, p['z'])) for x, y in tries]
                    x, y, z = next((s for s in stands if not audit_body(near, [], *s, radius, height, 4.0)), stands[0])
                    problem = roofed_in(near, x, y, z, radius, height, depth)
                    places += 1
                    line = (f"{stem}: roof: spawn point {spawn['spawn_index']}'s {name} ({monster}) at {x:.0f} {y:.0f} "
                            f'{z:.0f}: {problem[0]}, {problem[1]}') if problem else None
                    if line and line not in notes:
                        notes.append(line)
    summary = (f'{stem}: {len(checked)} actors, {0 if positions is not None else len(spawns)} spawn points '
               f'({places} places), '
               f'{len(cylinders)} decoration cylinders: {len(lines)} findings, {len(notes)} notes')
    return lines, notes, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT / 'assets_dev', help='the asset root (default assets_dev)')
    parser.add_argument('--maps', nargs='*', default=None, help='map stems (default: every built Hesper map)')
    parser.add_argument('--positions', help='an `actor remaining` console listing to check instead of the map')
    parser.add_argument('--suggest', action='store_true', help='name the nearest free place for each finding')
    parser.add_argument('--notes', action='store_true', help='also list the indoor wall contacts that do not fail')
    parser.add_argument('--depth', type=float, default=8.0, help='a wall cut up to this deep is contact, not stuck')
    args = parser.parse_args()
    root = args.root.resolve()
    maps = root / 'worlds/hesper/maps'
    stems = args.maps or sorted(p.stem for p in maps.iterdir() if p.suffix in ('.odm', '.blv') and p.stem not in EXEMPT)
    if not args.maps:
        for stem, reason in EXEMPT.items():
            print(f'{stem}: not checked: {reason}')
    positions = parse_positions(args.positions) if args.positions else None
    if positions is not None and len(stems) != 1:
        parser.error('--positions needs the one map they are on (--maps <stem>)')
    bodies = monster_bodies(root)
    cylinders = decoration_cylinders(root)
    total = 0
    for stem in stems:
        lines, notes, summary = audit_map(root, stem, bodies, cylinders, positions, args.depth, args.suggest)
        for line in lines:
            print(line)
        for line in notes if args.notes else []:
            print('note: ' + line)
        print(summary)
        total += len(lines)
    print(f'{len(stems)} maps: {total} findings')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
