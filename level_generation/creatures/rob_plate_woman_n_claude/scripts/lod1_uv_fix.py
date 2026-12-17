"""LOD1 faces still off their LOD0 chart after the seam loop (v8, 2026-12-11; v7 kept A 5, B 6, C 2 through nine
rounds): their corners are protected LOD0 positions, but the collapse gave a corner the UV copy of the neighbouring
chart (a UV seam welds several copies at one position), so the face samples the wrong chart (colour error up to 118).
Here each such face gets its own three corner vertices (every attribute copied) whose UVs come from the LOD0 triangle
under the face's centroid: the corner's barycentric coordinates on that triangle's plane, applied to its UVs (exact
when the LOD1 face is that LOD0 face). Only the faces the audit lists change.
Args: <lods glb> <lod0 glb (the audit's source)> <audit json (reduction_uv_audit.py on these two)> <out glb>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

LODS, SRC, AUD, OUT = sys.argv[1:5]
g = Glb(LODS); J = g.json; s = Glb(SRC); SJ = s.json
audit = json.load(open(AUD))
levels = list(audit['nodes'].values())[0]
mats = [m['name'] for m in J['materials']]; smats = [m['name'] for m in SJ['materials']]
mesh0 = next(i for i, n in enumerate(J['nodes']) if 'mesh' in n and n.get('skin') is not None
             and not any(k in J['meshes'][n['mesh']].get('name', '') for k in ('LOD', 'Shadow')))
lod1 = J['meshes'][J['nodes'][mesh0]['mesh']]['extras']['openyamm_lods'][0]
src_mesh = next(n['mesh'] for n in SJ['nodes'] if 'mesh' in n and n.get('skin') is not None)


def append_raw(values, ctype, kind):
    dt = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[ctype]
    values = np.ascontiguousarray(values, dtype=dt)
    g.bin += b'\0' * (-len(g.bin) % 4)
    J['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': values.nbytes})
    g.bin += values.tobytes()
    acc = {'bufferView': len(J['bufferViews']) - 1, 'componentType': ctype, 'count': len(values), 'type': kind}
    if kind == 'VEC3' and ctype == 5126:
        acc['min'] = values.min(0).tolist(); acc['max'] = values.max(0).tolist()
    J['accessors'].append(acc); J['buffers'][0]['byteLength'] = len(g.bin)
    return len(J['accessors']) - 1


fixed = 0
for rec in levels[1]:
    faces = [f['face'] for f in rec['faces_list']]
    if not faces: continue
    pr = J['meshes'][lod1]['primitives'][rec['primitive']]
    sp = next(p for p in SJ['meshes'][src_mesh]['primitives'] if smats[p['material']] == mats[pr['material']])
    P0 = s.accessor(sp['attributes']['POSITION']).astype(float); U0 = s.accessor(sp['attributes']['TEXCOORD_0']).astype(float)
    T0 = s.accessor(sp['indices']).astype(np.int64).reshape(-1, 3)
    tree = cKDTree(P0[T0].mean(1))
    attrs = {k: g.accessor(v) for k, v in pr['attributes'].items()}
    ctypes = {k: J['accessors'][v]['componentType'] for k, v in pr['attributes'].items()}
    kinds = {k: J['accessors'][v]['type'] for k, v in pr['attributes'].items()}
    T = g.accessor(pr['indices']).astype(np.int64).reshape(-1, 3)
    P = attrs['POSITION'].astype(float)
    new = {k: [v] for k, v in attrs.items()}; n = len(P)
    for f in faces:
        C = P[T[f]]; c = C.mean(0)
        _, cand = tree.query(c, k=min(24, len(T0)))
        best, bt = np.inf, -1
        for t in np.atleast_1d(cand):          # the LOD0 triangle nearest the centroid (point-to-plane + outside)
            a, b, cc = P0[T0[t]]
            nrm = np.cross(b - a, cc - a); ln = np.linalg.norm(nrm)
            if ln < 1e-12: continue
            nrm /= ln; q = c - np.dot(c - a, nrm) * nrm
            M = np.c_[b - a, cc - a]; w = np.linalg.lstsq(M, q - a, rcond=None)[0]
            bary = np.array([1 - w.sum(), w[0], w[1]])
            d = abs(np.dot(c - a, nrm)) + np.linalg.norm(np.minimum(bary, 0)) * ln ** 0.5
            if d < best: best, bt = d, t
        a, b, cc = P0[T0[bt]]; M = np.c_[b - a, cc - a]
        uv = []
        for p in C:
            w = np.linalg.lstsq(M, p - a, rcond=None)[0]
            uv.append((1 - w.sum()) * U0[T0[bt, 0]] + w[0] * U0[T0[bt, 1]] + w[1] * U0[T0[bt, 2]])
        for k in new:
            rows = attrs[k][T[f]].copy()
            if k == 'TEXCOORD_0': rows = np.array(uv, np.float32)
            new[k].append(rows)
        T[f] = [n, n + 1, n + 2]; n += 3; fixed += 1
    for k in new:
        pr['attributes'][k] = append_raw(np.concatenate(new[k]), ctypes[k], kinds[k])
    pr['indices'] = append_raw(T.ravel(), 5125 if n > 65535 else 5123, 'SCALAR')
g.write(OUT)
print('LOD1UVFIX', fixed, 'faces given the UVs of the LOD0 chart under them ->', OUT)
