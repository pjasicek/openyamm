"""Round 6 checks of a trimmed candidate against v7:
1. identity: nodes, skin, clips, materials, images, LOD0, LOD1 and the far heads byte for byte (decoded accessors);
   each kept far body / cloak vertex has v7's bytes for every attribute; the far shadows' head part is v7's;
2. deviation: bind-pose distance between v7's and the candidate's far body / cloak surfaces (both ways, mm);
3. UV charts: every candidate triangle's UV samples lie on its own island of v7's far chart raster (texture size,
   one texel of dilation); the same test on v7's own triangles is the false-positive floor.
Usage: trim_verify.py <v7.glb> <candidate.glb> [--json out.json]"""
import hashlib
import io
import json
import sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

from trim_common import BODY, CLOTH, HEAD, glb_pose, level_mesh, primitive_data

NAMES = {BODY: 'body', HEAD: 'head', CLOTH: 'cloak'}


def raw_rows(glb, index):
    a = glb.json['accessors'][index]
    view = glb.json['bufferViews'][a['bufferView']]
    width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    size = {5121: 1, 5123: 2, 5125: 4, 5126: 4, 5120: 1, 5122: 2}[a['componentType']] * width
    stride = view.get('byteStride', size)
    start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    data = np.frombuffer(bytes(glb.bin), np.uint8)
    return np.stack([data[start + i * stride:start + i * stride + size] for i in range(a['count'])])


def digest(glb, index):
    a = glb.json['accessors'][index]
    meta = (a['componentType'], a['type'], a['count'], a.get('normalized', False))
    return hashlib.sha256(repr(meta).encode() + raw_rows(glb, index).tobytes()).hexdigest()


def image_bytes(glb, image):
    view = glb.json['bufferViews'][glb.json['images'][image]['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start + view['byteLength']])


def primitive_key(glb, p):
    return (json.dumps({k: v for k, v in p.items() if k not in ('attributes', 'indices')}, sort_keys=True),
            {k: digest(glb, i) for k, i in sorted(p['attributes'].items())}, digest(glb, p['indices']))


def identity(old, new, report):
    problems = []
    for key in ('nodes', 'skins', 'materials', 'textures', 'samplers', 'scenes', 'extensionsUsed', 'asset'):
        if json.dumps(old.json.get(key), sort_keys=True) != json.dumps(new.json.get(key), sort_keys=True):
            problems.append(f'json {key} differs')
    for key in ('extensions',):
        if json.dumps(old.json.get(key), sort_keys=True) != json.dumps(new.json.get(key), sort_keys=True):
            problems.append(f'json {key} differs')
    if len(old.json['images']) != len(new.json['images']) or any(
            image_bytes(old, i) != image_bytes(new, i) for i in range(len(old.json['images']))):
        problems.append('images differ')
    for a, b in zip(old.json['animations'], new.json['animations']):
        if a['name'] != b['name'] or a['channels'] != b['channels'] or any(
                digest(old, s['input']) != digest(new, t['input']) or digest(old, s['output']) != digest(new, t['output'])
                or s.get('interpolation') != t.get('interpolation') for s, t in zip(a['samplers'], b['samplers'])):
            problems.append(f'clip {a["name"]} differs')
    if digest(old, old.json['skins'][0]['inverseBindMatrices']) != digest(new, new.json['skins'][0]['inverseBindMatrices']):
        problems.append('inverse bind matrices differ')
    changed = []
    for i, (a, b) in enumerate(zip(old.json['meshes'], new.json['meshes'])):
        if a.get('name') != b.get('name') or a.get('extras') != b.get('extras'):
            problems.append(f'mesh {i} header differs')
        for k, (p, q) in enumerate(zip(a['primitives'], b['primitives'])):
            if primitive_key(old, p) != primitive_key(new, q):
                changed.append((a['name'], k))
    allowed = {(f'Druidess_LOD{l}', k) for l in (2, 3) for k in (BODY, CLOTH)} | \
              {(f'Druidess_LOD{l}_Shadow', 0) for l in (2, 3)}
    for item in changed:
        if item not in allowed:
            problems.append(f'unexpected change: {item}')
    report['changed_primitives'] = [f'{m} #{k}' for m, k in changed]
    # Kept vertices keep every attribute byte; the far shadows keep v7's head part.
    for level in (2, 3):
        mo, mn = old.json['meshes'][level_mesh(old, level)], new.json['meshes'][level_mesh(new, level)]
        for k in (BODY, CLOTH):
            po, pn = mo['primitives'][k], mn['primitives'][k]
            opos, npos = old.accessor(po['attributes']['POSITION']), new.accessor(pn['attributes']['POSITION'])
            orows = {key: raw_rows(old, i) for key, i in po['attributes'].items()}
            nrows = {key: raw_rows(new, i) for key, i in pn['attributes'].items()}
            signature_old = np.hstack([orows[key] for key in sorted(orows)])
            signature_new = np.hstack([nrows[key] for key in sorted(nrows)])
            known = {row.tobytes() for row in signature_old}
            missing = sum(row.tobytes() not in known for row in signature_new)
            if missing:
                problems.append(f'LOD{level} {NAMES[k]}: {missing} vertices not in v7')
        so = primitive_data(old, old.json['meshes'][level_mesh(old, level, True)]['primitives'][0])
        sn = primitive_data(new, new.json['meshes'][level_mesh(new, level, True)]['primitives'][0])
        head = len(primitive_data(old, mo['primitives'][HEAD])['tri'])
        ho, hn = so['tri'][-head:], sn['tri'][-head:]
        for key in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0'):
            if not np.array_equal(so[key][ho], sn[key][hn]):
                problems.append(f'LOD{level} shadow head part {key} differs')
    report['identity_problems'] = problems


def surface_samples(p, t, count, rng):
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    pick = rng.choice(len(t), count, p=area / area.sum())
    r1, r2 = rng.random(count), rng.random(count)
    s = np.sqrt(r1)
    return a[pick] * (1 - s)[:, None] + b[pick] * (s * (1 - r2))[:, None] + c[pick] * (s * r2)[:, None]


def point_triangle_distance(points, a, b, c):
    """Distance from each point to its paired triangle (vectorised, Ericson's closest point)."""
    ab, ac, ap = b - a, c - a, points - a
    d1, d2 = np.einsum('ij,ij->i', ab, ap), np.einsum('ij,ij->i', ac, ap)
    bp = points - b
    d3, d4 = np.einsum('ij,ij->i', ab, bp), np.einsum('ij,ij->i', ac, bp)
    cp = points - c
    d5, d6 = np.einsum('ij,ij->i', ab, cp), np.einsum('ij,ij->i', ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    denom = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v, w = vb / denom, vc / denom
    closest = a + ab * v[:, None] + ac * w[:, None]
    # Region tests, in order of precedence.
    regions = [
        ((d1 <= 0) & (d2 <= 0), a),
        ((d3 >= 0) & (d4 <= d3), b),
        ((d6 >= 0) & (d5 <= d6), c),
    ]
    with np.errstate(divide='ignore', invalid='ignore'):
        t_ab = np.clip(d1 / (d1 - d3), 0, 1)
        t_ac = np.clip(d2 / (d2 - d6), 0, 1)
        t_bc = np.clip((d4 - d3) / ((d4 - d3) + (d5 - d6)), 0, 1)
    edge_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    edge_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    edge_bc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    closest = np.where(edge_bc[:, None], b + (c - b) * np.nan_to_num(t_bc)[:, None], closest)
    closest = np.where(edge_ac[:, None], a + ac * np.nan_to_num(t_ac)[:, None], closest)
    closest = np.where(edge_ab[:, None], a + ab * np.nan_to_num(t_ab)[:, None], closest)
    for mask, corner in reversed(regions):
        closest = np.where(mask[:, None], corner, closest)
    return np.linalg.norm(points - closest, axis=1)


def surface_distance(points, p, t, candidates=96):
    centroids = p[t].mean(1)
    _, near = cKDTree(centroids).query(points, k=min(candidates, len(t)))
    best = np.full(len(points), np.inf)
    for j in range(near.shape[1]):
        tri = t[near[:, j]]
        best = np.minimum(best, point_triangle_distance(points, p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]))
    return best


def deviation(old, new, report):
    rng = np.random.default_rng(6)
    out = {}
    for level in (2, 3):
        po = [primitive_data(old, p) for p in old.json['meshes'][level_mesh(old, level)]['primitives']]
        pn = [primitive_data(new, p) for p in new.json['meshes'][level_mesh(new, level)]['primitives']]
        for k in (BODY, CLOTH):
            a, b = po[k], pn[k]
            pa, pb = a['POSITION'].astype(np.float64), b['POSITION'].astype(np.float64)
            samples_a = surface_samples(pa, a['tri'], 30000, rng)
            forward = surface_distance(samples_a, pb, b['tri']) * 1000
            backward = surface_distance(surface_samples(pb, b['tri'], 30000, rng), pa, a['tri']) * 1000
            # Where v7's surface is furthest from the candidate: bind-pose point (mm) and dominant joint name.
            joints = old.json['skins'][0]['joints']
            near_vertex = cKDTree(pa).query(samples_a[forward > 15])[1]
            dominant = a['JOINTS_0'][near_vertex, np.argmax(a['WEIGHTS_0'][near_vertex], axis=1)]
            names = [old.json['nodes'][joints[j]].get('name') for j in dominant]
            from collections import Counter
            out[f'LOD{level} {NAMES[k]}'] = {
                'v7_to_new_mm': [round(float(np.percentile(forward, q)), 2) for q in (50, 95, 99, 100)],
                'new_to_v7_mm': [round(float(np.percentile(backward, q)), 2) for q in (50, 95, 99, 100)],
                'v7_area_over_15mm_percent': round(float((forward > 15).mean() * 100), 2),
                'over_15mm_joints': Counter(names).most_common(6),
                'worst_point_mm': (samples_a[np.argmax(forward)] * 1000).round(0).tolist()}
    report['deviation_p50_p95_p99_max'] = out


def texture_size(glb, material_index):
    material = glb.json['materials'][material_index]
    texture = material['pbrMetallicRoughness']['baseColorTexture']['index']
    image = glb.json['textures'][texture]['source']
    return Image.open(io.BytesIO(image_bytes(glb, image))).size


def own_island_escape(texels, tested, reference, reference_island, vertex_island, samples=37, tolerance=1.0):
    """Share of each tested triangle's UV samples further than `tolerance` texels from every reference UV triangle of
    its own island (mirrored islands overlap in UV space, so each triangle sees only its own island)."""
    rng = np.random.default_rng(1)
    bary = np.vstack([rng.dirichlet((1, 1, 1), samples), np.eye(3) * 0.97 + 0.01])
    own = vertex_island[tested[:, 0]]
    mixed = (vertex_island[tested] != own[:, None]).any(1)
    off = np.zeros(len(tested))
    flat = np.c_[texels, np.zeros(len(texels))]
    for island in np.unique(own):
        rows = np.flatnonzero(own == island)
        points = np.einsum('sk,tkd->tsd', bary, flat[tested[rows]]).reshape(-1, 3)
        ref = reference[reference_island == island]
        best = np.full(len(points), np.inf)
        for t in ref:
            a, b, c = (np.broadcast_to(flat[t[i]], points.shape) for i in range(3))
            best = np.minimum(best, point_triangle_distance(points, a, b, c))
        off[rows] = (best.reshape(len(rows), -1) > tolerance).mean(1)
    return off, mixed


def uv_space_islands(p, uv, tri):
    """UV islands as (vertex island, triangle island): triangles joined through corners of the same position and UV
    (vertices split only by their normal are one corner), so every vertex lies on exactly one island."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    key = np.c_[np.asarray(p, np.float32).view(np.uint32), np.asarray(uv, np.float32).view(np.uint32)]
    _, corner = np.unique(key, axis=0, return_inverse=True)
    corner = corner.reshape(-1)
    c = corner[tri]
    rows, cols = np.concatenate([c[:, 0], c[:, 1], c[:, 2]]), np.concatenate([c[:, 1], c[:, 2], c[:, 0]])
    count = corner.max() + 1
    _, label = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(count, count)),
                                    directed=False)
    vertex_island = label[corner]
    return vertex_island, vertex_island[tri[:, 0]]


def charts(old, new, report):
    out = {}
    for level in (2, 3):
        mo, mn = old.json['meshes'][level_mesh(old, level)], new.json['meshes'][level_mesh(new, level)]
        for k in (BODY, CLOTH):
            a = primitive_data(old, mo['primitives'][k])
            b = primitive_data(new, mn['primitives'][k])
            size = texture_size(old, mo['primitives'][k]['material'])
            vertex_island, tri_island = uv_space_islands(a['POSITION'], a['TEXCOORD_0'], a['tri'])
            # Map candidate vertices back to v7 vertices by all their attribute bytes.
            def rows(glb, prim):
                return np.hstack([raw_rows(glb, prim['attributes'][key]) for key in sorted(prim['attributes'])])
            key_old = {row.tobytes(): i for i, row in enumerate(rows(old, mo['primitives'][k]))}
            back = np.array([key_old[row.tobytes()] for row in rows(new, mn['primitives'][k])])
            texels = a['TEXCOORD_0'].astype(np.float64) * size
            base_off, base_mixed = own_island_escape(texels, a['tri'], a['tri'], tri_island, vertex_island)
            new_off, new_mixed = own_island_escape(texels, back[b['tri']], a['tri'], tri_island, vertex_island)
            out[f'LOD{level} {NAMES[k]}'] = {
                'texture': list(size),
                'v7_triangles_off_chart': int((base_off > 0.02).sum()),
                'new_triangles_off_chart': int((new_off > 0.02).sum()),
                'new_worst_off_fraction': round(float(new_off.max()), 3),
                'new_triangles_spanning_islands': int(new_mixed.sum())}
    report['uv_charts'] = out


def main():
    old, new = glb_pose.Glb(sys.argv[1]), glb_pose.Glb(sys.argv[2])
    report = {'v7': sys.argv[1], 'candidate': sys.argv[2], 'triangles': {}}
    for glb, label in ((old, 'v7'), (new, 'candidate')):
        report['triangles'][label] = {m['name']: sum(glb.json['accessors'][p['indices']]['count'] // 3
                                                     for p in m['primitives']) for m in glb.json['meshes']}
    identity(old, new, report)
    deviation(old, new, report)
    charts(old, new, report)
    text = json.dumps(report, indent=1)
    print(text)
    if '--json' in sys.argv:
        with open(sys.argv[sys.argv.index('--json') + 1], 'w') as handle:
            handle.write(text)
    if report['identity_problems']:
        sys.exit(1)


if __name__ == '__main__':
    main()
