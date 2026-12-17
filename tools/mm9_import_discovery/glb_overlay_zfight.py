#!/usr/bin/env python3
"""Coplanar overlay triangles inside a GLB (z-fighting within one model): measure and fix.

Two triangles of one mesh fight in the depth buffer when they lie in the same plane, overlap, and are drawn from the
same side: both face the same way, or they face opposite ways and either is double-sided. MM9's ABC props carry many
such pairs: bands, straps and planks laid flat on the body, and thin walls modelled as two back-to-back sheets in a
double-sided material (the buckets). Review: output/pins_fb/p11_20261217/mm9_geometry_findings.md F4 cause (a);
ruling Q18 (decider_1..3).

Two blended triangles (alphaMode BLEND, such as the flame cards of braziers and torches) never fight: blended
materials test depth but do not write it (engine/render/ModelRenderer.cpp BlendState).

Each mesh is measured and fixed on its own: the LODs of a chain (`extras.openyamm_lods`) are never drawn together.

The fix, deterministic and idempotent (a fixed model has no pair left, so a second run changes nothing):
  1. Exact duplicates (same three corners, same facing): the later triangle is deleted.
  2. Back-to-back sheets (opposite facing, at least one double-sided, each triangle covered by the other sheet):
     those triangles move to the single-sided twin of their material (`<name>` for `<name>_2s`, made if missing).
     Each side then draws only its own face.
  3. Every other pair: the overlay (the triangle of the smaller connected piece) moves out along its own normal until
     it stands `gap` engine units off its partner's plane. Vertices are moved per position, so welded corners and the
     overlay's neighbours move together and no crack opens. Where that would leave the mesh's box, the partner moves
     in instead: the box never changes (bindings scale MM9 props by height; bases stay on the floor). A push that
     would turn a triangle over (a thin closed part pushed through itself) is dropped.
  4. A pair with room on neither side: a single-sided triangle wholly covered by opaque same-facing triangles in front
     of it is deleted; otherwise the pair is left and reported.
A mesh whose fighting overlap the fix does not lower (pushes landing in other planes) is left as it was (`left`
-1 in the report).

The default gap, 0.5 engine units, is above the D24 depth step of the indoor view (near 1, far 50000) out to about
2900 units (step about d^2 / 16.7M: 0.24 at 2000, 0.95 at 4000). Engine units come from the model's binding scale
(height / model height; MM9's props are built at 81.7 units per metre).

Module use: `measure(document, binary, units_per_metre)` and `fix(document, binary, units_per_metre)`; the
command line fixes GLBs (`fix_glb_overlay_zfight.py`) or gates them (`check_glb_overlay_zfight.py`).
"""
import json
import math
import struct
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

UNITS_PER_METRE = 81.7  # MM9 props (level_generation/props/mm9_isleofashes_claude/scripts/blib.py)
FIX_GAP_UNITS = 0.5  # the overlay's final distance from its partner's plane
DETECT_GAP_UNITS = 0.3  # pairs closer than this count as coplanar (the gate's tolerance)
NORMAL_COS = math.cos(math.radians(2.6))  # the review's |cos| > 0.999
COVERED = 0.98  # a back-to-back triangle this much covered by the other sheet is turned single-sided
GATE_SHARE = 0.01  # the review's threshold: fighting overlap / mesh area

COMPONENTS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
DTYPES = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}


def read_glb(path):
    raw = Path(path).read_bytes()
    magic, version, length = struct.unpack_from('<III', raw)
    if magic != 0x46546c67 or version != 2 or length != len(raw):
        raise ValueError(f'{path}: not a complete GLB 2 file')
    size, kind = struct.unpack_from('<II', raw, 12)
    if kind != 0x4e4f534a:
        raise ValueError(f'{path}: expected a JSON chunk first')
    document = json.loads(raw[20:20 + size])
    offset = 20 + size
    binary = bytearray()
    if offset < len(raw):
        length, kind = struct.unpack_from('<II', raw, offset)
        binary = bytearray(raw[offset + 8:offset + 8 + length])
    return document, binary


def write_glb(path, document, binary):
    binary = bytes(binary) + b'\0' * (-len(binary) % 4)
    document['buffers'][0]['byteLength'] = len(binary)
    encoded = json.dumps(document, separators=(',', ':')).encode()
    encoded += b' ' * (-len(encoded) % 4)
    Path(path).write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(encoded) + len(binary))
                           + struct.pack('<II', len(encoded), 0x4e4f534a) + encoded
                           + struct.pack('<II', len(binary), 0x004e4942) + binary)


def read_accessor(document, binary, index):
    accessor = document['accessors'][index]
    view = document['bufferViews'][accessor['bufferView']]
    width = COMPONENTS[accessor['type']]
    dtype = np.dtype(DTYPES[accessor['componentType']])
    count = accessor['count']
    offset = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    stride = view.get('byteStride') or width * dtype.itemsize
    rows = np.frombuffer(binary, np.uint8, count=stride * (count - 1) + width * dtype.itemsize, offset=offset)
    rows = np.lib.stride_tricks.as_strided(rows, (count, width * dtype.itemsize), (stride, 1))
    return rows.copy().view(dtype).reshape(count, width)


def append_view(document, binary, data, target):
    """Append data as a new bufferView (4-byte aligned) and return its index."""
    binary.extend(b'\0' * (-len(binary) % 4))
    document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data), 'target': target})
    binary.extend(data)
    return len(document['bufferViews']) - 1


def compact(document, binary):
    """Drop bufferViews no accessor or image uses any more and repack the binary in their order."""
    used = sorted({a['bufferView'] for a in document['accessors'] if 'bufferView' in a}
                  | {i['bufferView'] for i in document.get('images', []) if 'bufferView' in i})
    remap = {}
    out = bytearray()
    views = []
    for old in used:
        view = dict(document['bufferViews'][old])
        start = view.get('byteOffset', 0)
        out.extend(b'\0' * (-len(out) % 8))
        chunk = binary[start:start + view['byteLength']]
        view['byteOffset'] = len(out)
        out.extend(chunk)
        remap[old] = len(views)
        views.append(view)
    for accessor in document['accessors']:
        if 'bufferView' in accessor:
            accessor['bufferView'] = remap[accessor['bufferView']]
    for image in document.get('images', []):
        if 'bufferView' in image:
            image['bufferView'] = remap[image['bufferView']]
    document['bufferViews'] = views
    return out


def node_scales(document):
    """Largest world scale of each mesh's nodes (a node's local mesh units times this give model units)."""
    scales = {}

    def walk(index, parent):
        node = document['nodes'][index]
        if 'matrix' in node:
            local = np.array(node['matrix'], float).reshape(4, 4).T
        else:
            x, y, z, w = node.get('rotation', [0, 0, 0, 1])
            rotation = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                 [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                 [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            local = np.eye(4)
            local[:3, :3] = rotation * np.array(node.get('scale', [1, 1, 1]), float)
            local[:3, 3] = node.get('translation', [0, 0, 0])
        world = parent @ local
        if 'mesh' in node:
            scale = float(np.linalg.norm(world[:3, :3], axis=0).max())
            scales[node['mesh']] = max(scales.get(node['mesh'], 0.0), scale)
        for child in node.get('children', []):
            walk(child, world)

    children = {c for n in document['nodes'] for c in n.get('children', [])}
    for index in range(len(document['nodes'])):
        if index not in children:
            walk(index, np.eye(4))
    # LOD meshes hang off the base mesh's extras, not off a node: they share its node's scale
    for index, mesh in enumerate(document['meshes']):
        for lod in mesh.get('extras', {}).get('openyamm_lods', []):
            scales.setdefault(lod, scales.get(index, 1.0))
    return scales


class MeshTriangles:
    """The triangles of one mesh, all primitives together."""

    def __init__(self, document, binary, mesh_index):
        self.primitives = []
        corners, sides, blends, cutouts, owners = [], [], [], [], []
        for p, primitive in enumerate(document['meshes'][mesh_index]['primitives']):
            if primitive.get('mode', 4) != 4:
                continue
            positions = read_accessor(document, binary, primitive['attributes']['POSITION']).astype(np.float64)
            if 'indices' in primitive:
                indices = read_accessor(document, binary, primitive['indices']).astype(np.int64).reshape(-1, 3)
            else:
                indices = np.arange(len(positions)).reshape(-1, 3)
            material = document['materials'][primitive['material']] if 'material' in primitive else {}
            self.primitives.append((p, positions, indices))
            corners.append(positions[indices])
            sides.append(np.full(len(indices), bool(material.get('doubleSided', False))))
            blends.append(np.full(len(indices), material.get('alphaMode') == 'BLEND'))
            cutouts.append(np.full(len(indices), material.get('alphaMode') == 'MASK'))
            owners.append(np.stack([np.full(len(indices), len(self.primitives) - 1), np.arange(len(indices))], 1))
        if corners:
            self.corners = np.concatenate(corners)
            self.double = np.concatenate(sides)
            self.blend = np.concatenate(blends)
            self.cutout = np.concatenate(cutouts)
            self.owner = np.concatenate(owners)
        else:
            self.corners = np.zeros((0, 3, 3))
            self.double = np.zeros(0, bool)
            self.blend = np.zeros(0, bool)
            self.cutout = np.zeros(0, bool)
            self.owner = np.zeros((0, 2), np.int64)
        cross = np.cross(self.corners[:, 1] - self.corners[:, 0], self.corners[:, 2] - self.corners[:, 0])
        self.area = np.linalg.norm(cross, axis=1) / 2
        self.normal = cross / np.maximum(2 * self.area, 1e-30)[:, None]
        points = self.corners.reshape(-1, 3)
        self.size = float((points.max(0) - points.min(0)).max()) if len(points) else 0.0


def clip_area(subject, clipper):
    """Area of the overlap of two convex 2D polygons (Sutherland-Hodgman); clipper counter-clockwise."""
    polygon = list(subject)
    count = len(clipper)
    for k in range(count):
        ax, ay = clipper[k]
        bx, by = clipper[(k + 1) % count]
        ex, ey = bx - ax, by - ay
        inside = [ex * (py - ay) - ey * (px - ax) >= 0 for px, py in polygon]
        result = []
        for m in range(len(polygon)):
            p, q = polygon[m], polygon[(m + 1) % len(polygon)]
            pin, qin = inside[m], inside[(m + 1) % len(polygon)]
            if pin:
                result.append(p)
            if pin != qin:
                dx, dy = q[0] - p[0], q[1] - p[1]
                den = ex * dy - ey * dx
                if den != 0:
                    t = (ey * (p[0] - ax) - ex * (p[1] - ay)) / den
                    result.append((p[0] + t * dx, p[1] + t * dy))
        polygon = result
        if len(polygon) < 3:
            return 0.0
    return 0.5 * abs(sum(polygon[m][0] * polygon[(m + 1) % len(polygon)][1]
                         - polygon[(m + 1) % len(polygon)][0] * polygon[m][1] for m in range(len(polygon))))


SAMPLES = np.array([(a, b) for a in np.linspace(0.02, 0.96, 12) for b in np.linspace(0.02, 0.96, 12) if a + b <= 0.98])


def hidden(mesh, t, others):
    """Triangle t is single-sided and opaque same-facing triangles in front of it (or in its plane) cover all of it."""
    if mesh.double[t] or mesh.blend[t]:
        return False
    n = mesh.normal[t]
    front = [o for o in others if not mesh.blend[o] and not mesh.cutout[o] and mesh.normal[o] @ n > 0
             and float(((mesh.corners[o] - mesh.corners[t, 0]) @ n).min()) >= -1e-6 * mesh.size]
    if not front:
        return False
    corners = mesh.corners[t]
    points = corners[0] + SAMPLES[:, :1] * (corners[1] - corners[0]) + SAMPLES[:, 1:] * (corners[2] - corners[0])
    covered = np.zeros(len(points), bool)
    for o in front:
        a, b, c = mesh.corners[o]
        flat = points - n * ((points - a) @ n)[:, None]  # onto o's plane, along t's normal (the planes are parallel)
        v0, v1, v2 = c - a, b - a, flat - a
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-30:
            continue
        d20, d21 = v2 @ v0, v2 @ v1
        u = (d11 * d20 - d01 * d21) / den
        v = (d00 * d21 - d01 * d20) / den
        covered |= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    return bool(covered.all())


def overlap(mesh, i, j):
    """Area of triangle j projected onto triangle i's plane, inside triangle i."""
    n = mesh.normal[i]
    u = np.cross(n, [1.0, 0.0, 0.0] if abs(n[0]) < 0.9 else [0.0, 1.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    origin = mesh.corners[i, 0]
    a = [((c - origin) @ u, (c - origin) @ v) for c in mesh.corners[i]]
    b = [((c - origin) @ u, (c - origin) @ v) for c in mesh.corners[j]]
    return clip_area(b, a)  # triangle i is counter-clockwise in its own (u, v) frame


def box_pairs(lo, hi, slack):
    """Index pairs (i < j) whose boxes overlap (grown by slack): a grid search for ordinary triangles, a direct test
    for the few large ones."""
    half = (hi - lo) / 2 + slack
    centre = (hi + lo) / 2
    extent = half.max(1)
    limit = 4 * float(np.median(extent)) + 1e-30
    small = np.flatnonzero(extent <= limit)
    large = np.flatnonzero(extent > limit)
    found = []
    if len(small) > 1:
        tree = cKDTree(centre[small])
        near = tree.query_pairs(2 * limit, p=np.inf, output_type='ndarray')
        if len(near):
            found.append(np.stack([small[near[:, 0]], small[near[:, 1]]], 1))
    for i in large:
        touch = np.all(np.abs(centre - centre[i]) <= half + half[i], 1)
        touch[i] = False
        others = np.flatnonzero(touch)
        # a large-large pair is found from both ends: keep it once
        others = others[(extent[others] <= limit) | (others > i)]
        found.append(np.stack([np.full(len(others), i), others], 1))
    if not found:
        return np.zeros((0, 2), np.int64)
    pairs = np.concatenate(found)
    pairs = np.sort(pairs, 1)
    keep = np.all(np.abs(centre[pairs[:, 0]] - centre[pairs[:, 1]]) <= half[pairs[:, 0]] + half[pairs[:, 1]], 1)
    return np.unique(pairs[keep], axis=0)


def find_pairs(mesh, tolerance):
    """Fighting pairs (i, j, overlap area, same facing) of one mesh; tolerance in mesh units."""
    if len(mesh.area) < 2 or mesh.size == 0:
        return []
    good = np.flatnonzero(mesh.area > 1e-10 * mesh.size * mesh.size)
    if len(good) < 2:
        return []
    found = box_pairs(mesh.corners[good].min(1), mesh.corners[good].max(1), tolerance)
    if not len(found):
        return []
    i = good[found[:, 0]]
    j = good[found[:, 1]]
    cosine = np.einsum('ij,ij->i', mesh.normal[i], mesh.normal[j])
    facing = cosine > 0
    # blended materials write no depth (ModelRenderer BlendState): two of them never fight, a blended one over an
    # opaque one does
    drawn = facing | mesh.double[i] | mesh.double[j]
    keep = (np.abs(cosine) >= NORMAL_COS) & drawn & ~(mesh.blend[i] & mesh.blend[j])
    i, j, facing = i[keep], j[keep], facing[keep]
    # every corner of each triangle within the tolerance of the other's plane
    dj = np.abs(np.einsum('kj,kcj->kc', mesh.normal[i], mesh.corners[j] - mesh.corners[i, :1])).max(1)
    di = np.abs(np.einsum('kj,kcj->kc', mesh.normal[j], mesh.corners[i] - mesh.corners[j, :1])).max(1)
    keep = (dj <= tolerance) & (di <= tolerance)
    pairs = []
    for a, b, f in zip(i[keep], j[keep], facing[keep]):
        area = overlap(mesh, a, b)
        if area > 1e-3 * min(mesh.area[a], mesh.area[b]) and area > 1e-12 * mesh.size * mesh.size:
            pairs.append((int(a), int(b), area, bool(f)))
    pairs.sort()
    return pairs


def units_scale(units_per_metre, node_scale):
    """Mesh units per engine unit."""
    return 1.0 / (units_per_metre * node_scale)


def measure(document, binary, units_per_metre=UNITS_PER_METRE, gap_units=DETECT_GAP_UNITS):
    """Per mesh: index, name, triangles, fighting pairs, overlap share of the mesh area."""
    scales = node_scales(document)
    results = []
    for index, mesh_json in enumerate(document['meshes']):
        mesh = MeshTriangles(document, binary, index)
        tolerance = gap_units * units_scale(units_per_metre, scales.get(index, 1.0))
        pairs = find_pairs(mesh, tolerance)
        total = float(mesh.area.sum())
        share = sum(p[2] for p in pairs) / total if total > 0 else 0.0
        results.append({'mesh': index, 'name': mesh_json.get('name', ''), 'triangles': len(mesh.area),
                        'pairs': len(pairs), 'share': share})
    return results


def pieces(mesh):
    """Connected pieces (corners joined by position) and each piece's area."""
    keys = {}
    corner_ids = np.zeros(mesh.corners.shape[:2], np.int64)
    rounded = np.round(mesh.corners / max(mesh.size, 1e-30) * 1e6).astype(np.int64)
    for t in range(len(rounded)):
        for c in range(3):
            corner_ids[t, c] = keys.setdefault(tuple(rounded[t, c]), len(keys))
    parent = list(range(len(keys)))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for t in range(len(rounded)):
        a = root(corner_ids[t, 0])
        for c in (1, 2):
            b = root(corner_ids[t, c])
            if a != b:
                parent[max(a, b)] = min(a, b)
                a = min(a, b)
    piece = np.array([root(corner_ids[t, 0]) for t in range(len(rounded))], np.int64)
    area = {}
    for t, p in enumerate(piece):
        area[p] = area.get(p, 0.0) + mesh.area[t]
    return piece, np.array([area[p] for p in piece]), corner_ids


def single_sided_material(document, index):
    """The single-sided twin of a double-sided material (an existing one or a new copy)."""
    material = document['materials'][index]
    name = material.get('name', '')
    base = name[:-3] if name.endswith('_2s') else name + '_1s'
    probe = {k: v for k, v in material.items() if k not in ('name', 'doubleSided')}
    for k, other in enumerate(document['materials']):
        if other.get('name') == base and not other.get('doubleSided', False) and \
                {x: y for x, y in other.items() if x not in ('name', 'doubleSided')} == probe:
            return k
    twin = json.loads(json.dumps(material))
    twin['name'] = base
    twin['doubleSided'] = False
    document['materials'].append(twin)
    return len(document['materials']) - 1


def solve_pushes(pushes, corner_ids, lo, hi):
    """Corner key -> displacement: every push through a corner gets at least its distance along its direction."""
    moves = {}
    for t, direction, amount, _ in pushes:
        for c in range(3):
            key = corner_ids[t, c]
            total, length, units = moves.get(key, (np.zeros(3), 0.0, []))
            moves[key] = (total + direction, max(length, amount), units + [direction])
    moved_positions = {}
    for key, (total, length, units) in moves.items():
        norm = np.linalg.norm(total)
        if norm < 1e-6:
            continue  # directions that cancel (a fold): leave the corner, the gate reports what remains
        unit = total / norm
        lowest = min(float(unit @ d) for d in units)
        moved_positions[key] = np.clip(unit * length / max(lowest, 0.5), lo - hi, hi - lo)
    return moved_positions


def fix_mesh(document, binary, mesh_index, tolerance, gap, bounds):
    """One round on one mesh, inside bounds (the mesh's box before the fix); returns (deleted, single-sided, pushed
    triangles, pairs left)."""
    mesh = MeshTriangles(document, binary, mesh_index)
    pairs = find_pairs(mesh, tolerance)
    if not pairs:
        return 0, 0, 0, 0
    piece, piece_area, corner_ids = pieces(mesh)
    deleted = set()
    coverage = np.zeros(len(mesh.area))
    back = []
    rest = []
    for i, j, area, facing in pairs:
        if i in deleted or j in deleted:
            continue
        if facing and set(corner_ids[i].tolist()) == set(corner_ids[j].tolist()):
            deleted.add(j)
            continue
        if not facing:
            coverage[i] += area
            coverage[j] += area
            back.append((i, j, area))
        else:
            rest.append((i, j))
    coverage /= np.maximum(mesh.area, 1e-30)
    single = set()
    for i, j, area in back:
        if coverage[i] >= COVERED and coverage[j] >= COVERED:
            single.update(t for t in (i, j) if mesh.double[t])
        else:
            rest.append((i, j))
    # Each remaining pair needs `gap` between its planes. The overlay (the triangle of the smaller piece, then the
    # smaller triangle, then the later one) moves out along its normal; where that would leave the model's box (a band
    # on the outermost face, a plank on top), its partner moves in instead, so the box, and with it the binding's
    # height scale, stays as it was. A pair with room on neither side (a flat stack thinner than the gap) is left.
    lo, hi = bounds
    slack = 1e-6 * mesh.size
    pushes = []  # (triangle, unit direction, distance, pair)
    stuck = []
    left = 0
    coverers = {}
    for i, j in rest:
        coverers.setdefault(i, []).append(j)
        coverers.setdefault(j, []).append(i)
    for i, j in rest:
        if (piece_area[i], mesh.area[i], -i) < (piece_area[j], mesh.area[j], -j):
            mover, partner = i, j
        else:
            mover, partner = j, i
        n = mesh.normal[mover]
        amount = gap - float(((mesh.corners[mover] - mesh.corners[partner, 0]) @ n).min())
        if amount <= 0:
            continue
        for t, direction in ((mover, n), (partner, -n)):
            moved = mesh.corners[t] + direction * amount * 1.01
            if np.all(moved >= lo - slack) and np.all(moved <= hi + slack):
                pushes.append((t, direction, amount, (mover, partner)))
                break
        else:
            stuck.append((mover, partner))
    # A push must not turn a triangle over (a thin closed part pushed in past its own thickness): pushes through the
    # corners of a turned triangle are dropped and their pairs count as stuck.
    for _ in range(4):
        moved_positions = solve_pushes(pushes, corner_ids, lo, hi)
        turned = set()
        for t in range(len(mesh.area)):
            if not any(corner_ids[t, c] in moved_positions for c in range(3)):
                continue
            new = np.clip(np.array([mesh.corners[t, c] + moved_positions.get(corner_ids[t, c], 0.0)
                                    for c in range(3)]), lo, hi)
            cross = np.cross(new[1] - new[0], new[2] - new[0])
            length = np.linalg.norm(cross)
            flat = length < 1e-30 or cross @ mesh.normal[t] < 0.5 * length
            if mesh.area[t] > 1e-10 * mesh.size * mesh.size and flat:
                turned.update(corner_ids[t].tolist())
        if not turned:
            break
        keep = []
        for push in pushes:
            if turned & set(corner_ids[push[0]].tolist()):
                stuck.append(push[3])
            else:
                keep.append(push)
        pushes = keep
    else:
        stuck.extend(push[3] for push in pushes)
        pushes = []
        moved_positions = {}
    # no room on either side: a single-sided triangle that opaque same-facing triangles in front of it cover completely
    # is hidden, and goes
    for pair in stuck:
        gone = False
        for t in pair:
            if t in deleted:
                gone = True
            elif hidden(mesh, t, [o for o in coverers.get(t, []) if o not in deleted]):
                deleted.add(t)
                gone = True
        if not gone:
            left += 1
    # write back: positions per primitive (every vertex at a moved position), deletions and single-sided moves
    primitives = document['meshes'][mesh_index]['primitives']
    position_change = {}
    for local, (p, positions, indices) in enumerate(mesh.primitives):
        rows = np.flatnonzero(mesh.owner[:, 0] == local)
        updated = positions.copy()
        touched = False
        for t in rows:
            for c in range(3):
                key = corner_ids[t, c]
                if key in moved_positions:
                    vertex = indices[mesh.owner[t, 1], c]
                    updated[vertex] = np.clip(mesh.corners[t, c] + moved_positions[key], lo, hi)
                    touched = True
        if touched:
            position_change[p] = updated
    for p, updated in position_change.items():
        accessor_index = primitives[p]['attributes']['POSITION']
        new = dict(document['accessors'][accessor_index])
        data = updated.astype(np.float32)
        new.pop('byteOffset', None)
        new['bufferView'] = append_view(document, binary, data.tobytes(), 34962)
        new['min'] = data.min(0).tolist()
        new['max'] = data.max(0).tolist()
        document['accessors'].append(new)
        primitives[p]['attributes']['POSITION'] = len(document['accessors']) - 1
    if deleted or single:
        rebuilt = []
        moved_out = {}
        for local, (p, positions, indices) in enumerate(mesh.primitives):
            rows = np.flatnonzero(mesh.owner[:, 0] == local)
            keep = [mesh.owner[t, 1] for t in rows if t not in deleted and t not in single]
            out = [mesh.owner[t, 1] for t in rows if t in single]
            if out:
                material = single_sided_material(document, primitives[p]['material'])
                moved_out.setdefault((p, material), []).extend(out)
            rebuilt.append((p, indices[keep]))
        for p, kept in rebuilt:
            set_indices(document, binary, primitives[p], kept)
        for (p, material), out in sorted(moved_out.items()):
            indices = mesh.primitives[[q for q, _, _ in mesh.primitives].index(p)][2][out]
            twin = next((q for q in primitives if q.get('material') == material
                         and q['attributes'] == primitives[p]['attributes']), None)
            if twin is None:
                twin = json.loads(json.dumps({k: v for k, v in primitives[p].items() if k != 'indices'}))
                twin['material'] = material
                primitives.append(twin)
                set_indices(document, binary, twin, indices)
            else:
                current = read_accessor(document, binary, twin['indices']).astype(np.int64).reshape(-1, 3)
                set_indices(document, binary, twin, np.concatenate([current, indices]))
        document['meshes'][mesh_index]['primitives'] = [q for q in primitives if 'indices' not in q
                                                        or document['accessors'][q['indices']]['count'] > 0]
    return len(deleted), len(single), len({push[0] for push in pushes}), left


def set_indices(document, binary, primitive, triangles):
    flat = np.asarray(triangles, np.int64).reshape(-1)
    top = int(flat.max()) if len(flat) else 0
    kind, dtype = (5123, np.uint16) if top < 65535 else (5125, np.uint32)
    data = flat.astype(dtype)
    accessor = {'bufferView': append_view(document, binary, data.tobytes(), 34963), 'componentType': kind,
                'count': int(len(data)), 'type': 'SCALAR'}
    if len(data):
        accessor['min'] = [int(data.min())]
        accessor['max'] = [int(data.max())]
    document['accessors'].append(accessor)
    primitive['indices'] = len(document['accessors']) - 1


def drop_unused_accessors(document):
    used = set()
    for mesh in document['meshes']:
        for primitive in mesh['primitives']:
            used.update(primitive['attributes'].values())
            if 'indices' in primitive:
                used.add(primitive['indices'])
            for target in primitive.get('targets', []):
                used.update(target.values())
    for skin in document.get('skins', []):
        if 'inverseBindMatrices' in skin:
            used.add(skin['inverseBindMatrices'])
    for animation in document.get('animations', []):
        for sampler in animation['samplers']:
            used.update((sampler['input'], sampler['output']))
    order = sorted(used)
    remap = {old: new for new, old in enumerate(order)}
    document['accessors'] = [document['accessors'][old] for old in order]
    for mesh in document['meshes']:
        for primitive in mesh['primitives']:
            primitive['attributes'] = {k: remap[v] for k, v in primitive['attributes'].items()}
            if 'indices' in primitive:
                primitive['indices'] = remap[primitive['indices']]
            if 'targets' in primitive:
                primitive['targets'] = [{k: remap[v] for k, v in t.items()} for t in primitive['targets']]
    for skin in document.get('skins', []):
        if 'inverseBindMatrices' in skin:
            skin['inverseBindMatrices'] = remap[skin['inverseBindMatrices']]
    for animation in document.get('animations', []):
        for sampler in animation['samplers']:
            sampler['input'] = remap[sampler['input']]
            sampler['output'] = remap[sampler['output']]


def overlap_sum(document, binary, mesh_index, tolerance):
    return sum(pair[2] for pair in find_pairs(MeshTriangles(document, binary, mesh_index), tolerance))


def fix(document, binary, units_per_metre=UNITS_PER_METRE, gap_units=FIX_GAP_UNITS,
        detect_units=DETECT_GAP_UNITS, rounds=4):
    """Fix every mesh in place, keeping each mesh's box; returns (document, binary, changed, report per mesh)."""
    scales = node_scales(document)
    report = []
    changed = False
    for index in range(len(document['meshes'])):
        per_unit = units_scale(units_per_metre, scales.get(index, 1.0))
        corners = MeshTriangles(document, binary, index).corners.reshape(-1, 3)
        if not len(corners):
            continue
        bounds = (corners.min(0), corners.max(0))
        totals = [0, 0, 0]
        left = 0
        # detect a little wider than the gate so a fixed overlay is never left right at its edge
        tolerance = max(detect_units, 0.9 * gap_units) * per_unit
        gate = detect_units * per_unit
        before = (overlap_sum(document, binary, index, tolerance), overlap_sum(document, binary, index, gate))
        saved = (json.dumps(document), bytes(binary))
        mesh_changed = False
        for _ in range(rounds):
            *counts, left = fix_mesh(document, binary, index, tolerance, gap_units * per_unit, bounds)
            if not any(counts):
                break
            totals = [a + b for a, b in zip(totals, counts)]
            mesh_changed = True
        if mesh_changed:
            after = (overlap_sum(document, binary, index, tolerance), overlap_sum(document, binary, index, gate))
            if after[0] >= before[0] or after[1] > before[1]:
                # pushes that land in other planes and leave more overlap than before: the mesh stays as it was
                restored, data = saved
                document.clear()
                document.update(json.loads(restored))
                binary[:] = data
                totals = [0, 0, 0]
                left = -1
            else:
                changed = True
        report.append({'mesh': index, 'deleted': totals[0], 'single_sided': totals[1], 'moved': totals[2],
                       'left': left})
    if changed:
        drop_unused_accessors(document)
        binary = compact(document, binary)
    return document, binary, changed, report


def model_height(document, binary):
    """Height (glTF y extent, metres) of the meshes the nodes draw."""
    scales = node_scales(document)
    lowest, highest = math.inf, -math.inf
    for node in document['nodes']:
        if 'mesh' not in node:
            continue
        for primitive in document['meshes'][node['mesh']]['primitives']:
            accessor = document['accessors'][primitive['attributes']['POSITION']]
            scale = scales.get(node['mesh'], 1.0)
            lowest = min(lowest, accessor['min'][1] * scale)
            highest = max(highest, accessor['max'][1] * scale)
    return highest - lowest if highest > lowest else 0.0


def binding_heights(manifests):
    """Installed model path (worlds/...glb) -> the binding heights (engine units) of the given manifests."""
    import yaml
    heights = {}

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get('model'), str) and isinstance(node.get('height'), (int, float)):
                heights.setdefault(node['model'], []).append(float(node['height']))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for manifest in manifests:
        if Path(manifest).exists():
            walk(yaml.safe_load(Path(manifest).read_text()))
    return heights


def units_per_metre_for(document, binary, heights):
    """The smallest binding scale (engine units per model metre), MM9's 81.7 without a binding: the smallest scale
    needs the largest offset in model units."""
    height = model_height(document, binary)
    scales = [h / height for h in heights if height > 0 and h > 0]
    return min(scales) if scales else UNITS_PER_METRE
