#!/usr/bin/env python3
"""(Copied from rob_horned_demon_claude; bear: primitives without a LOD0 material of their own are skipped.)
LOD1-3 UVs re-projected onto LOD0's painted charts (reduction_uv_audit.py found 124-169 escaping faces per LOD:
build_actor_lods.py welds the UV seams before decimating, so collapses slide seam vertices and interpolate their UVs
off the charts, into the gutter or another island).

For every LOD primitive, against the LOD0 primitive of the same material (bind-pose positions, same space):
- LOD0 charts = faces connected through shared UV coordinates (vertices split at normal seams still join);
- each LOD face takes the chart of the LOD0 face nearest its centroid;
- each corner takes the UV of the closest point on that chart's LOD0 surface (barycentric), so every corner lies on
  its face's chart; a vertex used by faces of different charts is split, one copy per chart.
Other vertex attributes are copied unchanged. Shadow meshes have no UVs and are left alone.
Args: <in glb> <out glb> <mesh node name>"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
from pygltflib import GLTF2, BufferView, Accessor

IN, OUT, NODE = sys.argv[1:4]
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())
DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]; n = NC[a.type]; dt = np.dtype(DT[a.componentType])
    off = (bv.byteOffset or 0) + (a.byteOffset or 0); stride = bv.byteStride or n * dt.itemsize
    if stride == n * dt.itemsize:
        return np.frombuffer(bytes(blob[off:off + a.count * stride]), dt).reshape(a.count, n).copy()
    raw = np.frombuffer(bytes(blob[off:off + a.count * stride]), np.uint8).reshape(a.count, stride)[:, :n * dt.itemsize]
    return raw.copy().view(dt).reshape(a.count, n)


def write(arr, like, target=None):
    while len(blob) % 4: blob.append(0)
    data = np.ascontiguousarray(arr.astype(DT[like.componentType]))
    g.bufferViews.append(BufferView(buffer=0, byteOffset=len(blob), byteLength=data.nbytes, target=target))
    blob.extend(data.tobytes())
    a = Accessor(bufferView=len(g.bufferViews) - 1, componentType=like.componentType, count=len(arr), type=like.type,
                 normalized=like.normalized)
    if like.max is not None:
        a.max = arr.max(0).astype(float).tolist(); a.min = arr.min(0).astype(float).tolist()
    g.accessors.append(a)
    return len(g.accessors) - 1


def closest_on_tris(p, a, b, c):
    """closest points on triangles (a, b, c) to points p (all (n, 3)), returned as barycentric (n, 3)"""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b; d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c; d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-20, 1e-20, va + vb + vc)
    v, w = vb / den, vc / den
    out = np.stack([1 - v - w, v, w], 1)
    sd = lambda x, y: np.where(np.abs(y) < 1e-20, 0.0, x / np.where(np.abs(y) < 1e-20, 1, y))
    # region tests (Ericson), applied in reverse priority so the vertex cases win
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = sd(d1, d1 - d3); out[m] = np.stack([1 - t, t, 0 * t], 1)[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = sd(d2, d2 - d6); out[m] = np.stack([1 - t, 0 * t, t], 1)[m]
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0); t = sd(d4 - d3, (d4 - d3) + (d5 - d6))
    out[m] = np.stack([0 * t, 1 - t, t], 1)[m]
    out[(d1 <= 0) & (d2 <= 0)] = [1, 0, 0]
    out[(d3 >= 0) & (d4 <= d3)] = [0, 1, 0]
    out[(d6 >= 0) & (d5 <= d6)] = [0, 0, 1]
    return out


def nearest(points, P, F, faces, k=24):
    """for each point, (face, barycentric) of the closest point on the faces (indices into F) of mesh P/F"""
    cen = P[F[faces]].mean(1); kd = cKDTree(cen)
    _, cand = kd.query(points, k=min(k, len(faces)))
    cand = cand.reshape(len(points), -1)
    best_d = np.full(len(points), np.inf); best_f = np.zeros(len(points), int); best_b = np.zeros((len(points), 3))
    for j in range(cand.shape[1]):
        f = faces[cand[:, j]]; tri = P[F[f]]
        bc = closest_on_tris(points, tri[:, 0], tri[:, 1], tri[:, 2])
        q = (bc[:, :, None] * tri).sum(1); d = np.linalg.norm(q - points, axis=1)
        m = d < best_d; best_d[m] = d[m]; best_f[m] = f[m]; best_b[m] = bc[m]
    return best_f, best_b, best_d


node = next(n for n in g.nodes if n.name == NODE)
lod0 = g.meshes[node.mesh]
lods = (lod0.extras or {}).get('openyamm_lods', [])
src = {}
for p in lod0.primitives:
    P = read(p.attributes.POSITION).astype(float); U = read(p.attributes.TEXCOORD_0).astype(float)
    F = read(p.indices).reshape(-1, 3).astype(int)
    key = {}; uid = np.array([key.setdefault((round(u, 6), round(v, 6)), len(key)) for u, v in U])
    parent = np.arange(len(key))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for f in uid[F]:
        a = find(f[0])
        for x in f[1:]:
            b = find(x)
            if a != b: parent[b] = a
    chart = np.array([find(uid[f[0]]) for f in F])
    src[p.material] = dict(P=P, U=U, F=F, chart=chart, by={c: np.nonzero(chart == c)[0] for c in np.unique(chart)})
from PIL import Image, ImageDraw
RES = 1024
SAMPLES = np.array([[a, b, 1 - a - b] for a in np.linspace(0.04, 0.92, 6) for b in np.linspace(0.04, 0.92, 6)
                    if a + b <= 0.96])
for s in src.values():       # chart id raster (+1; 0 = empty) of LOD0, edges included
    im = Image.new('I', (RES, RES)); d = ImageDraw.Draw(im)
    for f, c in zip(s['F'], s['chart']):
        d.polygon([(float(u * RES), float((1 - v) * RES)) for u, v in s['U'][f]], fill=int(c) + 1, outline=int(c) + 1)
    s['ras'] = np.asarray(im).astype(np.int64)


def chart_at(s, uv):
    x = np.clip((uv[..., 0] * RES).astype(int), 0, RES - 1); y = np.clip(((1 - uv[..., 1]) * RES).astype(int), 0, RES - 1)
    return s['ras'][y, x] - 1


rep = {}
for li, mi in enumerate(lods, 1):
    for p in g.meshes[mi].primitives:
        if p.material not in src:      # bear: LOD2/LOD3 have their own maps (lod_repair), nothing to re-project
            continue
        s = src[p.material]
        P = read(p.attributes.POSITION).astype(float); F = read(p.indices).reshape(-1, 3).astype(int)
        U0 = read(p.attributes.TEXCOORD_0).astype(float)
        cf, _, _ = nearest(P[F].mean(1), s['P'], s['F'], np.arange(len(s['F'])))
        fc = s['chart'][cf]
        # only faces whose UV triangle leaves its chart are touched, and only their corners that are off it
        inside = chart_at(s, np.einsum('sk,fkc->fsc', SAMPLES, U0[F])) == fc[:, None]
        bad = ~inside.all(1)
        corner_ok = chart_at(s, U0[F]) == fc[:, None]
        pairs = {}
        for f, c, b, ok in zip(F, fc, bad, corner_ok):
            for v, o in zip(f, ok):
                pairs.setdefault((int(v), int(c)) if (b and not o) else (int(v), -1), len(pairs))
        old = np.array([v for v, _ in pairs]); chs = np.array([c for _, c in pairs])
        uv = U0[old].copy()
        for c in np.unique(chs[chs >= 0]):
            m = chs == c
            ff, bc, _ = nearest(P[old[m]], s['P'], s['F'], s['by'][c])
            uv[m] = (bc[:, :, None] * s['U'][s['F'][ff]]).sum(1)
        NF = np.array([[pairs[(int(v), int(c)) if (b and not o) else (int(v), -1)] for v, o in zip(f, ok)]
                       for f, c, b, ok in zip(F, fc, bad, corner_ok)])
        attrs = p.attributes
        for name in [k for k, v in vars(attrs).items() if v is not None]:
            ai = getattr(attrs, name)
            data = uv if name == 'TEXCOORD_0' else read(ai)[old]
            setattr(attrs, name, write(data, g.accessors[ai], 34962))
        p.indices = write(NF.reshape(-1, 1), g.accessors[p.indices], 34963)
        rep[f'LOD{li}/m{p.material}'] = dict(faces=len(F), verts_before=int(len(P)), verts_after=len(pairs),
                                            escaping_before=int(bad.sum()),
                                            corners_moved=int((chs >= 0).sum()))
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('LODUV ' + json.dumps(rep))
