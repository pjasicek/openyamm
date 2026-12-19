"""Round 6 (lead, 2026-12-19): trim the far body and cloak (LOD2, LOD3) of the installed v7 and rebuild their shadow
part. LOD0, LOD1, the far heads, materials, images, skin and clips stay byte for byte.

Collapse: meshoptimizer's simplifier removes vertices only (no new positions), keeps UV seams (its position remap)
and the vertices shared with the head (neck ring), so every kept vertex keeps its position, normal, UV and weights
and the far maps stay valid. Its error also counts the normals and the skinned positions in nine clip poses, so it
removes what does not show in motion either.
Shadow: body and cloak part = the trimmed colour body and cloak, welded and tucked inside LOD0 as in the LOD playbook
(splice_lods.tuck_shadow, 4 / 7 mm); the neck ring keeps v7's shadow positions, where the head part (kept exactly from
round 5e) joins it.

Usage: trim_build.py [--lock contacts.json]... <installed v7.glb> <out.glb> [LOD2 body,cloak LOD3 body,cloak]"""
import copy
from pathlib import Path
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

from trim_common import BODY, CLOTH, HEAD, PROJECT, ROOT, glb_pose, level_mesh, primitive_data, shared_with_others
from trim_meshopt import simplify
from trim_verify import own_island_escape, point_triangle_distance, surface_distance, texture_size, uv_space_islands

sys.path.insert(0, str(PROJECT.parent / 'lod_repair_claude' / 'scripts'))
from splice_lods import compact, tuck_shadow  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools'))
from build_actor_lods import accessor_bytes, append_accessor, read_glb, write_glb  # noqa: E402

TARGETS = {2: {BODY: 1000, CLOTH: 480}, 3: {BODY: 560, CLOTH: 330}}
# About one pixel where the level comes in: LOD2 below 180 px, LOD3 below 72 px of a ~1.9 m bounds diameter.
DRIFT_LIMIT = {2: 0.012, 3: 0.018}
CONTACT_LOCKS = {}
# Barycentric points on each trimmed triangle checked against the original surface: centre, edge midpoints, corners'
# thirds.
BACK_SAMPLES = np.array([[1 / 3, 1 / 3, 1 / 3], [0.5, 0.5, 0], [0, 0.5, 0.5], [0.5, 0, 0.5],
                         [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]])
NORMAL_WEIGHT = 0.25
POSE_WEIGHT = 0.35
# Clip poses whose skinned positions join the error: gait extremes, the two impacts, hit, fidget, the fall's end.
POSES = [('Walking', 0.25), ('Walking', 0.75), ('Jog', 0.25), ('Jog', 0.75), ('Attack', 0.700), ('Cast', 0.833),
         ('Hit', 0.5), ('Fidget', 0.5), ('Death', 1.0)]


def pose_palettes(model):
    palettes = []
    for clip, at in POSES:
        times = model.clip_times(clip)
        # Fractions of the clip length, except the two impacts, which are absolute seconds from the binding.
        time = at if clip in ('Attack', 'Cast') else times[0] + at * (times[-1] - times[0])
        world = model.world(model.sample(clip, time))
        palettes.append(world[model.joints] @ model.inverse_binds)
    return palettes


def skin(positions, joints, weights, palette):
    weights = weights / np.maximum(weights.sum(1, keepdims=True), 1e-12)
    homogeneous = np.c_[positions, np.ones(len(positions))]
    blended = np.einsum('vk,vkij->vij', weights, palette[joints])
    return np.einsum('vij,vj->vi', blended, homogeneous)[:, :3]


def rows_of(doc, binary, index):
    """Raw bytes of an accessor as one row per element."""
    accessor = doc['accessors'][index]
    data = np.frombuffer(accessor_bytes(doc, binary, index), np.uint8)
    return data.reshape(accessor['count'], -1)


def append_rows(doc, binary, source_index, rows, positions=None):
    accessor = copy.deepcopy(doc['accessors'][source_index])
    accessor['count'] = len(rows)
    accessor.pop('min', None)
    accessor.pop('max', None)
    if positions is not None:
        accessor['min'], accessor['max'] = positions.min(0).tolist(), positions.max(0).tolist()
    return append_accessor(doc, binary, accessor, np.ascontiguousarray(rows).tobytes())


def append_indices(doc, binary, source_index, triangles):
    accessor = copy.deepcopy(doc['accessors'][source_index])
    kind = 5125 if triangles.max() > 65535 else accessor['componentType']
    dtype = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[kind]
    accessor.update(componentType=kind, count=int(triangles.size))
    accessor.pop('min', None)
    accessor.pop('max', None)
    return append_accessor(doc, binary, accessor, triangles.astype(dtype).tobytes())


def one_ring(tri, positions, count):
    """Neighbours of each vertex in the original mesh; vertices at one position (seam and normal splits) share them."""
    point = np.unique(np.asarray(positions, np.float32), axis=0, return_inverse=True)[1].reshape(-1)
    by_point = {}
    for v, q in enumerate(point):
        by_point.setdefault(q, []).append(v)
    ring = [set() for _ in range(count)]
    for t in tri:
        for v in t:
            ring[v].update(t.tolist())
    merged = [set() for _ in range(count)]
    for v in range(count):
        for twin in by_point[point[v]]:
            merged[v] |= ring[twin]
        for w in list(merged[v]):
            merged[v].update(by_point[point[w]])
    return merged


def trim_level(doc, binary, glb, model, palettes, level, targets, report):
    mesh = doc['meshes'][level_mesh(glb, level)]
    prims = [primitive_data(glb, p) for p in mesh['primitives']]
    trimmed = {}
    for k in (BODY, CLOTH):
        p = prims[k]
        positions = p['POSITION'].astype(np.float64)
        extent = float((positions.max(0) - positions.min(0)).max())
        normals = p['NORMAL'] / np.linalg.norm(p['NORMAL'], axis=1, keepdims=True)
        posed = [skin(positions, p['JOINTS_0'], p['WEIGHTS_0'].astype(np.float64), pal) / extent for pal in palettes]
        attributes = np.hstack([normals] + posed).astype(np.float32)
        weights = np.r_[np.full(3, NORMAL_WEIGHT), np.full(3 * len(posed), POSE_WEIGHT)].astype(np.float32)
        shared = shared_with_others(prims, k)
        lock = shared.copy()
        # Contact lock: the original vertices under trimmed triangles that touched a limb or leg where v7 does not
        # (trim_contacts.py) are kept, so the trimmed surface there is v7's again.
        contact = np.zeros(len(positions), bool)
        for t in CONTACT_LOCKS.get(level, []):
            corners = [np.broadcast_to(t[i], positions.shape) for i in range(3)]
            contact |= point_triangle_distance(positions, *corners) <= DRIFT_LIMIT[level]
        lock |= contact
        # Drift lock: an original vertex or triangle centre further than about one pixel at the switch distance from
        # the trimmed surface locks its vertices; a point of the trimmed surface that far from the original locks the
        # removed vertices nearest to it. Then the collapse runs again.
        probes = np.r_[positions, positions[p['tri']].mean(1)]
        owners = [np.array([i]) for i in range(len(positions))] + list(p['tri'])
        # Chart lock: a trimmed triangle whose UV reaches off its own island (a concave notch of the chart) locks the
        # removed vertices of that island under its UV footprint, so the notch stays.
        size = texture_size(glb, mesh['primitives'][k]['material'])
        texels = p['TEXCOORD_0'].astype(np.float64) * size
        vertex_island, tri_island = uv_space_islands(p['POSITION'], p['TEXCOORD_0'], p['tri'])
        flat = np.c_[texels, np.zeros(len(texels))]
        neighbours = one_ring(p['tri'], p['POSITION'], len(positions))
        rounds, reach = 0, 1
        for rounds in range(1, 25):
            tri, error = simplify(positions, p['tri'], targets[k], attributes, weights, lock)
            drift = surface_distance(probes, positions, tri)
            bad = np.flatnonzero(drift > DRIFT_LIMIT[level])
            outward = (positions[tri][:, None] * BACK_SAMPLES[None, :, :, None]).sum(2).reshape(-1, 3)
            bulge = outward[surface_distance(outward, positions, p['tri']) > DRIFT_LIMIT[level]]
            off, _ = own_island_escape(texels, tri, p['tri'], tri_island, vertex_island)
            escaping = np.flatnonzero(off > 0.02)
            drift = np.r_[drift, surface_distance(outward, positions, p['tri'])]
            if not len(bad) and not len(bulge) and not len(escaping):
                break
            before = lock.sum()
            if len(bad):
                lock[np.unique(np.concatenate([owners[i] for i in bad]))] = True
            kept = np.zeros(len(positions), bool)
            kept[np.unique(tri)] = True
            if len(bulge):
                removed = np.flatnonzero(~kept & ~lock)
                if len(removed):
                    _, nearest = cKDTree(positions[removed]).query(bulge, k=min(3, len(removed)))
                    lock[removed[np.unique(nearest)]] = True
            for e in escaping:
                island = np.flatnonzero((vertex_island == vertex_island[tri[e, 0]]) & ~kept)
                corners = [np.broadcast_to(flat[tri[e, i]], (len(island), 3)) for i in range(3)]
                lock[island[point_triangle_distance(flat[island], *corners) <= 1.0]] = True
                # The removed vertices around its corners in the original mesh, `reach` rings out.
                ring = set(tri[e].tolist())
                for _ in range(reach):
                    ring |= set().union(*(neighbours[v] for v in ring))
                ring = np.array(sorted(ring))
                lock[ring[~kept[ring]]] = True
            reach = reach + 1 if lock.sum() == before else 1
        else:
            raise RuntimeError(f'LOD{level} part {k}: drift or chart escapes left after 24 rounds')
        drift_mm = float(drift.max() * 1000)
        used = np.unique(tri)
        remap = np.full(len(positions), -1)
        remap[used] = np.arange(len(used))
        primitive = mesh['primitives'][k]
        for key, index in list(primitive['attributes'].items()):
            rows = rows_of(doc, binary, index)[used]
            primitive['attributes'][key] = append_rows(doc, binary, index, rows,
                                                       positions[used] if key == 'POSITION' else None)
        new_tri = remap[tri]
        primitive['indices'] = append_indices(doc, binary, primitive['indices'], new_tri)
        trimmed[k] = dict(used=used, tri=new_tri, lock=shared[used])
        report[f'LOD{level}'][['body', 'head', 'cloak'][k]] = dict(
            triangles=[len(p['tri']), len(new_tri)], vertices=[len(positions), len(used)],
            relative_error=round(error, 5), shared_locked=int(shared.sum()), contact_locked=int((contact & ~shared).sum()),
            extra_locked=int((lock & ~shared & ~contact).sum()),
            lock_rounds=rounds, drift_max_mm=round(drift_mm, 2))
    return prims, trimmed


def rebuild_shadow(doc, binary, glb, level, prims, trimmed, report):
    shadow_mesh = doc['meshes'][level_mesh(glb, level, True)]
    old = shadow_mesh['primitives'][0]
    old_data = primitive_data(glb, old)
    head_tris = len(prims[HEAD]['tri'])
    head_part = old_data['tri'][-head_tris:]
    head_start = int(head_part.min())
    old_body_vertices = int(old_data['tri'][:-head_tris].max()) + 1
    assert head_start == old_body_vertices and len(old_data['POSITION']) - head_start == len(prims[HEAD]['POSITION'])
    colour = doc['meshes'][level_mesh(glb, level)]['primitives']
    # Body and cloak part: the trimmed colour vertices (shadow attribute set), welded on everything but the UV.
    keys = list(old['attributes'].keys())
    for k in (BODY, CLOTH):
        for key in keys:
            a, b = doc['accessors'][old['attributes'][key]], doc['accessors'][colour[k]['attributes'][key]]
            assert (a['componentType'], a['type'], a.get('normalized')) == \
                (b['componentType'], b['type'], b.get('normalized')), key
    parts, triangles, offset = [], [], 0
    for k in (BODY, CLOTH):
        parts.append({key: rows_of(doc, binary, colour[k]['attributes'][key]) for key in keys})
        triangles.append(trimmed[k]['tri'] + offset)
        offset += len(trimmed[k]['used'])
    rows = {key: np.concatenate([part[key] for part in parts]) for key in keys}
    signature = np.hstack([rows[key] for key in keys if key != 'TEXCOORD_0'])
    _, first, inverse = np.unique(signature, axis=0, return_index=True, return_inverse=True)
    order = np.sort(first)
    position_of = np.full(len(signature), -1)
    position_of[order] = np.arange(len(order))
    welded = position_of[first[inverse.reshape(-1)]]
    body_tri = welded[np.concatenate(triangles)]
    body_rows = {key: rows[key][order] for key in keys}
    # Tuck the welded body part inside LOD0 with the playbook's tuck.
    temp = {'attributes': {key: append_rows(doc, binary, old['attributes'][key], body_rows[key]) for key in keys},
            'indices': append_indices(doc, binary, old['indices'], body_tri)}
    tuck_shadow(doc, binary, {'primitives': [temp]}, doc['meshes'][0], level)
    tucked = np.frombuffer(accessor_bytes(doc, binary, temp['attributes']['POSITION']), np.float32).reshape(-1, 3).copy()
    untucked = body_rows['POSITION'].view(np.float32).reshape(-1, 3)
    # Neck ring: the head part joins v7's shadow positions there; give the body the same points.
    head_colour = prims[HEAD]['POSITION']
    lock = np.concatenate([trimmed[k]['lock'] for k in (BODY, CLOTH)])[order]
    pinned = 0
    for i in np.flatnonzero(lock):
        h = np.flatnonzero(np.all(np.abs(head_colour - untucked[i]) <= 1e-6, axis=1))
        if len(h):
            tucked[i] = old_data['POSITION'][head_start + h[0]]
            pinned += 1
    body_rows['POSITION'] = tucked.view(np.uint8).reshape(len(tucked), -1)
    # Merge with the head part of v7's shadow, kept byte for byte.
    head_rows = {key: rows_of(doc, binary, old['attributes'][key])[head_start:] for key in keys}
    merged = {key: np.concatenate([body_rows[key], head_rows[key]]) for key in keys}
    merged_tri = np.concatenate([body_tri, head_part - head_start + len(tucked)])
    all_positions = merged['POSITION'].view(np.float32).reshape(-1, 3)
    new = copy.deepcopy(old)
    new['attributes'] = {key: append_rows(doc, binary, old['attributes'][key], merged[key],
                                          all_positions if key == 'POSITION' else None) for key in keys}
    new['indices'] = append_indices(doc, binary, old['indices'], merged_tri)
    shadow_mesh['primitives'] = [new]
    shift = np.linalg.norm(tucked - untucked, axis=1)
    report[f'LOD{level}']['shadow'] = dict(triangles=[len(old_data['tri']), len(merged_tri)],
                                           vertices=[len(old_data['POSITION']), len(all_positions)],
                                           neck_ring_pinned=pinned, tuck_mm_median=round(float(np.median(shift)) * 1000, 2),
                                           tuck_mm_max=round(float(shift.max()) * 1000, 2))


def contact_locks(paths):
    """Bind-pose triangles per level from trim_contacts.py outputs (new limb and leg contacts), all files merged."""
    locks = {2: [], 3: []}
    for path in paths:
        data = json.loads(Path(path).read_text())['lock_triangles']
        for level in (2, 3):
            locks[level].extend(data.get(f'LOD{level}', []))
    return {level: np.array(points, np.float64).reshape(-1, 3, 3) for level, points in locks.items()}


def main():
    args = sys.argv[1:]
    lock_files = []
    while '--lock' in args:
        i = args.index('--lock')
        lock_files.append(args[i + 1])
        del args[i:i + 2]
    source, out = Path(args[0]), Path(args[1])
    for level, spec in zip((2, 3), args[2:4]):
        body, cloth = (int(x) for x in spec.split(','))
        TARGETS[level] = {BODY: body, CLOTH: cloth}
    CONTACT_LOCKS.update(contact_locks(lock_files))
    doc, binary = read_glb(source)
    binary = bytearray(binary)
    glb = glb_pose.Glb(source)
    model = glb_pose.Model(glb)
    palettes = pose_palettes(model)
    report = {'source': str(source), 'targets': {f'LOD{l}': {['body', 'head', 'cloak'][k]: v for k, v in t.items()}
                                            for l, t in TARGETS.items()},
              'normal_weight': NORMAL_WEIGHT, 'pose_weight': POSE_WEIGHT, 'poses': POSES,
              'contact_lock_files': lock_files}
    for level in (2, 3):
        report[f'LOD{level}'] = {}
        prims, trimmed = trim_level(doc, binary, glb, model, palettes, level, TARGETS[level], report)
        rebuild_shadow(doc, binary, glb, level, prims, trimmed, report)
    packed = compact(doc, binary)
    doc['buffers'][0]['byteLength'] = len(packed)
    write_glb(out, doc, bytes(packed))
    totals = {}
    for level in (2, 3):
        mesh = doc['meshes'][level_mesh(glb, level)]
        totals[f'LOD{level}'] = sum(doc['accessors'][p['indices']]['count'] // 3 for p in mesh['primitives'])
    report['totals'] = totals
    text = json.dumps(report, indent=1)
    print(text)
    out.with_suffix('.json').write_text(text)


if __name__ == '__main__':
    main()
