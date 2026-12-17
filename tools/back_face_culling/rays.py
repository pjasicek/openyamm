"""Blender half of the back-face culling survey (run by survey.py, not by hand).

blender --background --factory-startup --python-exit-code 1 --python tools/back_face_culling/rays.py -- \
    <report.json> <export.json>...

For every face the game would cull under `original` (the export's culled_original) and whose texture has no
see-through texels, it asks where its back can be seen from: sample points on the face, each nudged half a unit behind
it, cast rays over the back hemisphere into the map's drawn faces and terrain (mathutils BVH). A ray "opens" when it
meets the front of a face or of the terrain at least MIN_FREE units away (a room or the open land lies there), or
leaves outdoors toward the sky; it is closed when it meets a back side (the inside of a closed building or the void
behind a BLV wall), leaves indoors or under the ground, or stops within MIN_FREE units. A point's openness is its share
of open rays, and it is seen from open space at MIN_OPENNESS or more; the parts of a face its coplanar opposite twin
covers do not count (their back is the twin). The visible area is the area of the samples seen from open space, so a
fence in the open scores its whole area, a house wall nothing.
"""
import json
import math
import sys
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

MIN_FREE = 48.0
# A point counts as seen from open space when at least this share of its rays open: inside a closed building the
# rays down meet the ground's front, but those up and sideways meet backs.
MIN_OPENNESS = 0.9
OFFSET = 0.5
# A ray opens only toward a place the party can stand: a point this far along it (or short of what it meets) must have
# a floor's front below it within STAND_DROP units and nothing's back above it. That leaves out the inside of solids
# open at the bottom (pillars, raised plazas) and everything under the ground.
STAND_DISTANCE = 256.0
STAND_DROP = 2048.0
DIRECTION_COUNT = 64
TRIANGLE_SAMPLES = ((1 / 3, 1 / 3, 1 / 3), (2 / 3, 1 / 6, 1 / 6), (1 / 6, 2 / 3, 1 / 6), (1 / 6, 1 / 6, 2 / 3))


def fibonacci_directions(count):
    golden = math.pi * (3 - math.sqrt(5))
    result = []
    for index in range(count):
        z = 1 - 2 * (index + 0.5) / count
        radius = math.sqrt(1 - z * z)
        angle = golden * index
        result.append(Vector((radius * math.cos(angle), radius * math.sin(angle), z)))
    return result


DIRECTIONS = fibonacci_directions(DIRECTION_COUNT)


def newell(points):
    n = Vector((0.0, 0.0, 0.0))
    for index, current in enumerate(points):
        following = points[(index + 1) % len(points)]
        n.x += (current.y - following.y) * (current.z + following.z)
        n.y += (current.z - following.z) * (current.x + following.x)
        n.z += (current.x - following.x) * (current.y + following.y)
    return n


def drawn(face, kind):
    """Whether the face is drawn, so it hides what lies behind it."""
    if len(face['points']) < 3:
        return False
    if kind == 'indoor' and face.get('portal') and not face.get('translucent'):
        return False
    return not face.get('translucent')


def standable(tree, normals, point, kind):
    location, _, index, _ = tree.ray_cast(point, Vector((0.0, 0.0, -1.0)), STAND_DROP)
    if location is None or normals[index].z < 0.5:
        return False
    location, _, index, _ = tree.ray_cast(point, Vector((0.0, 0.0, 1.0)), 65536.0)
    if location is None:
        return kind == 'outdoor'
    return normals[index].z < 0.0


def plane_basis(normal):
    reference = Vector((0, 0, 1)) if abs(normal.z) < 0.9 else Vector((1, 0, 0))
    u = reference.cross(normal).normalized()
    return u, normal.cross(u)


def inside(polygon, x, y):
    result = False
    for index, (x1, y1) in enumerate(polygon):
        x2, y2 = polygon[index - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            result = not result
    return result


def survey(export):
    kind = export['kind']
    faces = export['faces']
    vertices, polygons, owners = [], [], []
    normals = []
    for face in faces:
        points = [Vector(p) for p in face['points']]
        n = newell(points) if len(points) >= 3 else Vector((0, 0, 0))
        face['_points'] = points
        face['_area'] = n.length / 2
        face['_normal'] = n.normalized() if n.length > 0 else n
        if not drawn(face, kind) or n.length < 1e-6:
            continue
        base = len(vertices)
        vertices.extend(points)
        for corner in range(1, len(points) - 1):
            polygons.append((base, base + corner, base + corner + 1))
            owners.append(face['id'])
            normals.append(face['_normal'])
    if kind == 'outdoor' and not export.get('no_terrain'):
        side = export['terrain_side']
        half = side // 2
        heights = export['heights']
        base = len(vertices)
        for gy in range(side):
            for gx in range(side):
                vertices.append(Vector(((gx - half) * 512.0, (half - gy) * 512.0, heights[gy * side + gx] * 32.0)))
        for gy in range(side - 1):
            for gx in range(side - 1):
                corner = [base + gy * side + gx, base + (gy + 1) * side + gx, base + gy * side + gx + 1,
                          base + (gy + 1) * side + gx + 1]
                for triangle in ((0, 3, 2), (0, 1, 3)):
                    indices = tuple(corner[i] for i in triangle)
                    a, b, c = (vertices[i] for i in indices)
                    polygons.append(indices)
                    owners.append(-1)
                    normals.append((b - a).cross(c - a).normalized())
    tree = BVHTree.FromPolygons(vertices, polygons, all_triangles=True)

    # Coplanar opposite twins, for the samples they cover.
    planes = {}
    for face in faces:
        if face['_area'] > 0.5 and drawn(face, kind):
            n = face['_normal']
            d = n.dot(face['_points'][0])
            key = round(-d if (n.x, n.y, n.z) < (0, 0, 0) else d)
            planes.setdefault(key, []).append(face)

    def twins_of(face):
        n = face['_normal']
        d = n.dot(face['_points'][0])
        key = round(-d if (n.x, n.y, n.z) < (0, 0, 0) else d)
        result = []
        for k in (key - 1, key, key + 1):
            for other in planes.get(k, []):
                if other is not face and n.dot(other['_normal']) < -0.9998 and all(
                        abs(n.dot(p) - d) <= 1.0 for p in other['_points']):
                    result.append(other)
        return result

    flagged = []
    winding = []
    candidates = 0
    total_area = 0.0
    for face in faces:
        stored = face.get('plane_normal')
        if face['eligible'] and face['_area'] > 1 and stored and any(stored):
            if face['_normal'].dot(Vector(stored)) < 0:
                winding.append({'id': face['id'], 'texture': face['texture'], 'area': round(face['_area']),
                                'model': face.get('model_name'), 'face': face.get('face'),
                                'center': [round(v) for v in sum(face['_points'], Vector()) / len(face['_points'])]})
        if (not face['culled_original'] or face.get('see_through') or face.get('terrain') or face.get('liquid')
                or face['_area'] < 1):
            continue
        candidates += 1
        n = face['_normal']
        back = -n
        twins = twins_of(face) if face['twin'] else []
        twin_shapes = []
        for twin in twins:
            u, v = plane_basis(n)
            twin_shapes.append([(p.dot(u), p.dot(v)) for p in twin['_points']])
        u, v = plane_basis(n)
        points = face['_points']
        visible = 0.0
        best = None
        for corner in range(1, len(points) - 1):
            a, b, c = points[0], points[corner], points[corner + 1]
            area = (b - a).cross(c - a).length / 2
            if area < 1e-3:
                continue
            for weights in TRIANGLE_SAMPLES:
                p = a * weights[0] + b * weights[1] + c * weights[2]
                if any(inside(shape, p.dot(u), p.dot(v)) for shape in twin_shapes):
                    continue
                origin = p + back * OFFSET
                open_rays = 0
                rays = 0
                for direction in DIRECTIONS:
                    if direction.dot(back) < 0.1:
                        continue
                    rays += 1
                    location, _, index, distance = tree.ray_cast(origin, direction, 65536.0)
                    if location is None:
                        opened = kind == 'outdoor' and direction.z > -0.05
                        free = 65536.0 if opened else 0.0
                    else:
                        opened = normals[index].dot(direction) < 0 and distance >= MIN_FREE
                        free = distance
                    if opened and not standable(tree, normals, origin + direction * min(STAND_DISTANCE, free - 32.0),
                                                kind):
                        opened = False
                    if opened:
                        open_rays += 1
                        score = direction.dot(back) * min(free, 1024.0)
                        if best is None or score > best[0]:
                            best = (score, origin, direction, min(free, 1024.0))
                openness = open_rays / rays if rays else 0.0
                if openness >= MIN_OPENNESS:
                    visible += area / len(TRIANGLE_SAMPLES)
        total_area += face['_area']
        if visible >= 1.0:
            center = sum(points, Vector()) / len(points)
            entry = {'id': face['id'], 'texture': face['texture'], 'area': round(face['_area']),
                     'visible': round(visible), 'share': round(visible / face['_area'], 3),
                     'normal': [round(x, 3) for x in n], 'center': [round(x) for x in center]}
            for key in ('model', 'model_name', 'face', 'sector', 'back_sector'):
                if key in face:
                    entry[key] = face[key]
            if best is not None:
                _, origin, direction, free = best
                eye = origin + direction * max(min(free - 32.0, 600.0), 64.0)
                look = (center - eye).normalized()
                entry['camera'] = {'eye': [round(x) for x in eye], 'yaw': round(math.atan2(look.y, look.x), 4),
                                   'pitch': round(math.asin(max(-1.0, min(1.0, look.z))), 4)}
            flagged.append(entry)
    flagged.sort(key=lambda entry: -entry['visible'])
    return {'map': export['map'], 'world': export['world'], 'kind': kind, 'faces': len(faces),
            'candidates': candidates, 'candidate_area': round(total_area),
            'twins': sum(1 for face in faces if face['twin']),
            'see_through_twins': sum(1 for face in faces if face['twin'] and face.get('see_through')),
            'flagged_count': len(flagged), 'flagged_visible': round(sum(entry['visible'] for entry in flagged)),
            'flagged': flagged, 'winding_mismatch': sorted(winding, key=lambda entry: -entry['area'])}


def main():
    arguments = sys.argv[sys.argv.index('--') + 1:]
    report_path = Path(arguments[0])
    results = []
    for path in arguments[1:]:
        export = json.loads(Path(path).read_text())
        result = survey(export)
        print('SURVEY', result['world'], result['map'], 'candidates', result['candidates'], 'flagged',
              result['flagged_count'], 'visible', result['flagged_visible'], 'winding', len(result['winding_mismatch']),
              flush=True)
        results.append(result)
    report_path.write_text(json.dumps(results, indent=1) + '\n')


main()
