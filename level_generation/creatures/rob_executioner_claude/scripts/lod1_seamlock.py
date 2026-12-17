#!/usr/bin/env python3
"""LOD1 by a chart-safe reduction (a2; gltf venv). Replaces the LOD1 primitives that build_actor_lods.py made.

Why: Blender's collapse only discourages seam vertices from moving (a vertex-group weight is a cost, not a lock) and
MeshLab's texture-aware collapse only weighs the UVs; both left faces whose UV triangles reach off the painted charts
(Archdevil a1: 34 in LOD1; MeshLab 25-29, some across two charts). Neither checks the result against the charts.

How: half-edge collapses u -> v on each LOD0 primitive (the glTF vertices as they are), cheapest first:
- cost: the quadric error of u's planes at v (area-weighted face planes) plus a skin term, |w_u - w_v|_1 * |uv|^2 *
  WK, so a collapse does not smear weights across a joint;
- locked: every vertex on a border of the glTF topology (UV seams, normal splits and open edges are all borders
  there), so both sides of a seam keep every vertex and no crack can open; v is always an existing vertex (no new
  placement), so positions, normals, skin and UVs are copied exactly;
- refused: a collapse that breaks the link condition (manifold), turns a face's normal by over MAX_TURN, flips or
  collapses a UV triangle, or puts any of 28 barycentric samples of a new UV triangle off the face's own chart in the
  LOD0 chart raster (texture resolution, one-texel tolerance; reduction_uv_audit.py tests 91 samples with 2 texels).
Stops at the LOD1 face count build_actor_lods.py chose (or when nothing more is allowed: reported).
Materials, variants, shadow LODs, LOD2/LOD3 and clips are untouched. Args: <in glb> <out glb>"""
import heapq, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
IN, OUT = sys.argv[1:3]
WK = float(os.environ.get('SEAMLOCK_WK', '0'))   # a2 ladder: the skin term (40) cost LOD1 3 % of outline (2.4 -> 5.4 %)
MAX_TURN = np.radians(float(os.environ.get('SEAMLOCK_TURN', '50')))
KEEP = float(os.environ.get('SEAMLOCK_KEEP', '1.0'))      # LOD1 face target x KEEP

data = open(IN, 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]; doc = json.loads(data[20:20 + jl])
bl = struct.unpack_from('<I', data, 20 + jl)[0]; binary = bytearray(data[28 + jl:28 + jl + bl])
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(ai):
    a = doc['accessors'][ai]; bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    stride = bv.get('byteStride', dt.itemsize * n); base = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    if stride == dt.itemsize * n:
        return np.frombuffer(bytes(binary[base:base + a['count'] * stride]), dt).reshape(a['count'], n).copy()
    return np.stack([np.frombuffer(bytes(binary[base + i * stride:base + i * stride + dt.itemsize * n]), dt)
                     for i in range(a['count'])])


def append(arr, like=None, target=None, minmax=False, ctype=None, typ=None):
    arr = np.ascontiguousarray(arr)
    while len(binary) % 4:
        binary.append(0)
    off = len(binary); binary.extend(arr.tobytes())
    bv = {'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes}
    if target:
        bv['target'] = target
    doc['bufferViews'].append(bv)
    a = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': ctype, 'count': len(arr), 'type': typ}
    if like is not None and like.get('normalized'):
        a['normalized'] = True
    if minmax:
        a['min'] = arr.min(0).astype(float).tolist(); a['max'] = arr.max(0).astype(float).tolist()
    doc['accessors'].append(a)
    return len(doc['accessors']) - 1


def tex_size(prim):
    m = doc['materials'][prim['material']]
    ti = m.get('pbrMetallicRoughness', {}).get('baseColorTexture', {}).get('index')
    if ti is None:
        return 2048
    img = doc['images'][doc['textures'][ti]['source']]
    bv = doc['bufferViews'][img['bufferView']]
    raw = bytes(binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])
    import io
    return Image.open(io.BytesIO(raw)).size[0]


BARY = np.array([(i / 6, j / 6, 1 - i / 6 - j / 6) for i in range(7) for j in range(7 - i)])


def reduce(pos, uv, nrm, wdense, F, target, res):
    V = len(pos)
    # charts: components of the glTF index graph; raster of chart ids (+1) at texture resolution
    r = np.r_[F[:, 0], F[:, 1]]; c = np.r_[F[:, 1], F[:, 2]]
    _, chart = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(V, V)), directed=False)
    img = Image.new('I', (res, res), 0); dr = ImageDraw.Draw(img)
    for f in F:
        dr.polygon([(float(uv[k, 0] * res), float(uv[k, 1] * res)) for k in f], fill=int(chart[f[0]]) + 1,
                   outline=int(chart[f[0]]) + 1)
    lab = np.array(img, np.int32)
    offs = np.array([(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])

    def on_chart(tri_uv, ch):
        p = BARY @ tri_uv * res
        x = np.clip(np.floor(p[:, 0]).astype(int)[:, None] + offs[None, :, 1], 0, res - 1)
        y = np.clip(np.floor(p[:, 1]).astype(int)[:, None] + offs[None, :, 0], 0, res - 1)
        return bool((lab[y, x] == ch + 1).any(1).all())

    # borders of the glTF topology: edges used by one face
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1)
    ue, cnt = np.unique(E, axis=0, return_counts=True)
    locked = np.zeros(V, bool); locked[ue[cnt != 2].ravel()] = True
    # quadrics
    Q = np.zeros((V, 4, 4))
    a, b, cc = pos[F[:, 0]], pos[F[:, 1]], pos[F[:, 2]]
    n = np.cross(b - a, cc - a); area = np.linalg.norm(n, axis=1) / 2
    nn = n / np.maximum(2 * area[:, None], 1e-15)
    pl = np.c_[nn, -(nn * a).sum(1)]
    Kf = np.einsum('fi,fj->fij', pl, pl) * area[:, None, None]
    for k in range(3):
        np.add.at(Q, F[:, k], Kf)
    faces = [list(f) for f in F]; alive = np.ones(len(F), bool)
    vf = [set() for _ in range(V)]
    for i, f in enumerate(faces):
        for k in f:
            vf[k].add(i)
    gone = np.zeros(V, bool); ver = np.zeros(V, np.int64)

    def nbrs(u):
        s = set()
        for fi in vf[u]:
            s.update(faces[fi])
        s.discard(u); return s

    def fnormal(p3):
        x = np.cross(p3[1] - p3[0], p3[2] - p3[0]); return x / max(np.linalg.norm(x), 1e-15)

    def uv_area(t):
        return (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])

    def evaluate(u, v):
        """Cost of collapsing u into v, or None if refused."""
        if locked[u] or gone[u] or gone[v] or chart[u] != chart[v]:
            return None
        shared = [fi for fi in vf[u] if v in faces[fi]]
        if len(shared) != 2:
            return None
        opp = set()
        for fi in shared:
            opp.update(faces[fi])
        opp -= {u, v}
        if (nbrs(u) & nbrs(v)) != opp:
            return None
        for fi in vf[u]:
            if fi in shared:
                continue
            f = faces[fi]; g = [v if k == u else k for k in f]
            if fnormal(pos[g]) @ fnormal(pos[f]) < np.cos(MAX_TURN):
                return None
            a0, a1 = uv_area(uv[f]), uv_area(uv[g])
            if a1 * a0 <= 0 or abs(a1) < 1e-12:
                return None
            if not on_chart(uv[g], chart[u]):
                return None
        p = np.r_[pos[v], 1.0]
        d2 = float(((pos[u] - pos[v]) ** 2).sum())
        return float(p @ Q[u] @ p) + WK * float(np.abs(wdense[u] - wdense[v]).sum()) * d2 * 1e-2 + 1e-9 * d2

    heap = []

    def push_vertex(u):
        if locked[u] or gone[u]:
            return
        ver[u] += 1
        for v in nbrs(u):
            cst = evaluate(u, v)
            if cst is not None:
                heapq.heappush(heap, (cst, u, v, ver[u], ver[v]))

    for u in range(V):
        push_vertex(u)
    nf = len(F); refused_late = 0
    while nf > target and heap:
        cst, u, v, vu, vv = heapq.heappop(heap)
        if gone[u] or gone[v] or vu != ver[u] or vv != ver[v]:
            continue
        if evaluate(u, v) is None:
            refused_late += 1; continue
        for fi in list(vf[u]):
            f = faces[fi]
            if v in f:
                alive[fi] = False; nf -= 1
                for k in f:
                    if k != u:
                        vf[k].discard(fi)
            else:
                faces[fi] = [v if k == u else k for k in f]; vf[v].add(fi)
        vf[u] = set(); gone[u] = True
        Q[v] += Q[u]
        ring = nbrs(v) | {v}
        for k in ring:
            ver[k] += 1
        for k in ring:
            push_vertex(k)
            # edges from locked neighbours are never collapsed, but v's own candidates toward them were refreshed
    out = np.array([faces[i] for i in range(len(F)) if alive[i]], np.int64)
    return out, int(locked.sum()), refused_late, chart


body = next(m for m in doc['meshes'] if 'openyamm_lods' in m.get('extras', {}))
lod1 = doc['meshes'][body['extras']['openyamm_lods'][0]]
for pi, prim in enumerate(lod1['primitives']):
    src = next(p for p in body['primitives'] if p.get('material') == prim.get('material'))
    A = {k: read(v) for k, v in src['attributes'].items()}
    F = read(src['indices']).reshape(-1, 3).astype(np.int64)
    target = int(len(read(prim['indices'])) // 3 * KEEP)
    pos = A['POSITION'].astype(np.float64); uv = A['TEXCOORD_0'].astype(np.float64)
    nrm = A['NORMAL'].astype(np.float64)
    J = A['JOINTS_0'].astype(np.int64); Wt = A['WEIGHTS_0'].astype(np.float64)
    if doc['accessors'][src['attributes']['WEIGHTS_0']].get('normalized'):
        Wt = Wt / np.iinfo(A['WEIGHTS_0'].dtype).max
    wdense = np.zeros((len(pos), int(J.max()) + 1))
    np.add.at(wdense, (np.repeat(np.arange(len(pos)), 4), J.ravel()), Wt.ravel())
    res = tex_size(src)
    out, nlock, late, chart = reduce(pos, uv, nrm, wdense, F, target, res)
    keep, newidx = np.unique(out.ravel(), return_inverse=True)
    for name, ai in src['attributes'].items():
        acc = doc['accessors'][ai]
        prim['attributes'][name] = append(A[name][keep], like=acc, target=34962, minmax=(name == 'POSITION'),
                                          ctype=acc['componentType'], typ=acc['type'])
    it = 5125 if len(keep) > 65535 else 5123
    prim['indices'] = append(newidx.astype(np.uint32 if it == 5125 else np.uint16), target=34963, ctype=it, typ='SCALAR')
    split = int((chart[out].min(1) != chart[out].max(1)).sum())
    print(f'SEAMLOCK primitive {pi} material {prim.get("material")} ({res}px): {len(F)} -> {len(out)} faces '
          f'(target {target}), {len(keep)} vertices, {nlock} locked border vertices, faces over two charts {split}',
          flush=True)
while len(binary) % 4:
    binary.append(0)
doc['buffers'][0]['byteLength'] = len(binary)
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binary)) + struct.pack('<II', len(js), 0x4E4F534A)
                      + js + struct.pack('<II', len(binary), 0x004E4942) + bytes(binary))
print('SEAMLOCK written', OUT)
