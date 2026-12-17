#!/usr/bin/env python3
"""LOD1 by UV-preserving reduction (a2; run with lod_repair_claude/venv/bin/python, which has pymeshlab).
Blender's collapse in build_actor_lods.py only discourages seam vertices from moving (a vertex-group weight, not a
lock), so LOD1 kept 34 faces whose UVs reached off the painted charts. Here each LOD1 primitive is rebuilt from its
LOD0 primitive by MeshLab's texture-aware quadric collapse (the mm6_drag_reduce_claude route): glTF vertices welded by
position, UVs as wedges, so a UV seam is a wedge discontinuity MeshLab keeps; open borders preserved; optimal placement
off, so every kept vertex is a source vertex and its normal, skin joints, weights and UV are copied exactly (no weight
transfer). The face count matches the LOD1 that build_actor_lods.py made. Materials, variants, shadow LODs, LOD2/LOD3
and clips are untouched. Args: <in glb> <out glb>"""
import json, os, struct, sys
import numpy as np
import pymeshlab as ml
IN, OUT = sys.argv[1:3]
WORK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'lod1_tex')
os.makedirs(WORK, exist_ok=True)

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


def read_obj(path):
    vs, vts, fs, fts = [], [], [], []
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == 'v':
            vs.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt':
            vts.append([float(x) for x in p[1:3]])
        elif p[0] == 'f':
            q = [s.split('/') for s in p[1:4]]
            fs.append([int(s[0]) - 1 for s in q]); fts.append([int(s[1]) - 1 for s in q])
    return np.array(vs), np.array(fs, np.int64), np.array(vts)[np.array(fts).reshape(-1)].reshape(-1, 3, 2)


import zlib
chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
open(f'{WORK}/tex.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
                                     + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff')) + chunk(b'IEND', b''))
open(f'{WORK}/in.mtl', 'w').write('newmtl m\nmap_Kd tex.png\n')
body = next(m for m in doc['meshes'] if 'openyamm_lods' in m.get('extras', {}))
lod1 = doc['meshes'][body['extras']['openyamm_lods'][0]]
for pi, prim in enumerate(lod1['primitives']):
    src = next(p for p in body['primitives'] if p.get('material') == prim.get('material'))
    A = {k: read(v) for k, v in src['attributes'].items()}
    idx = read(src['indices']).reshape(-1, 3).astype(np.int64)
    target = len(read(prim['indices'])) // 3
    pos = A['POSITION'].astype(np.float64); uv = A['TEXCOORD_0'].astype(np.float64)
    # the glTF vertices as they are: a UV seam (or a normal split) is an open border, and vcg's PreserveBoundary
    # makes border vertices non-writable, so no seam vertex moves or goes on either side and no crack can open
    with open(f'{WORK}/in.obj', 'w') as fo:
        fo.write('mtllib in.mtl\n')
        fo.writelines(f'v {x:.8f} {y:.8f} {z:.8f}\n' for x, y, z in pos)
        fo.writelines(f'vt {u:.8f} {v:.8f}\n' for u, v in uv)
        fo.write('usemtl m\n')
        fo.writelines(f'f {a + 1}/{a + 1} {b + 1}/{b + 1} {c + 1}/{c + 1}\n' for a, b, c in idx)
    ms = ml.MeshSet(); ms.load_new_mesh(f'{WORK}/in.obj')
    nv0 = ms.current_mesh().vertex_number()
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=target, qualitythr=0.3, preserveboundary=True,
                                                boundaryweight=10.0, optimalplacement=False, preservenormal=True,
                                                planarquadric=True, autoclean=False)
    ms.save_current_mesh(f'{WORK}/out.obj', save_textures=False)
    v, f, w = read_obj(f'{WORK}/out.obj')
    # each output vertex -> its source glTF vertex: MeshLab drops collapsed vertices and keeps the survivors in their
    # input order, so an in-order scan on position names every survivor exactly (seam pairs share a position)
    if nv0 != len(pos):
        raise SystemExit(f'MeshLab read {nv0} vertices of {len(pos)}: it merged some, the identity scan needs all')
    ident = np.zeros(len(v), np.int64); j = 0; gap = 0.0
    for i, p_ in enumerate(v):
        while j < len(pos) and np.abs(pos[j] - p_).max() > 2e-6:
            j += 1
        if j == len(pos):
            raise SystemExit(f'output vertex {i} not found in order')
        ident[i] = j; gap = max(gap, float(np.abs(pos[j] - p_).max())); j += 1
    out_src = ident[f]
    missing = 0
    du_all = np.abs(uv[out_src] - w).sum(-1); worst_uv = float(du_all.max()); bad_uv = int((du_all > 1e-4).sum())
    # chart check: every face's corners on one UV chart of the source (glTF index components)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    r = np.r_[idx[:, 0], idx[:, 1]]; c_ = np.r_[idx[:, 1], idx[:, 2]]
    _, chart = connected_components(coo_matrix((np.ones(len(r)), (r, c_)), shape=(len(pos), len(pos))), directed=False)
    split_faces = int((chart[out_src].min(1) != chart[out_src].max(1)).sum())
    print(f'   MeshLab read {nv0} vertices; faces spanning two charts: {split_faces}', flush=True)
    keep, newidx = np.unique(out_src.ravel(), return_inverse=True)
    for name, ai in src['attributes'].items():
        acc = doc['accessors'][ai]
        arr = A[name][keep]
        prim['attributes'][name] = append(arr, like=acc, target=34962, minmax=(name == 'POSITION'),
                                          ctype=acc['componentType'], typ=acc['type'])
    it = 5125 if len(keep) > 65535 else 5123
    prim['indices'] = append(newidx.astype(np.uint32 if it == 5125 else np.uint16), target=34963, ctype=it, typ='SCALAR')
    print(f'LOD1TEX primitive {pi} material {prim.get("material")}: {len(idx)} -> {len(f)} faces (target {target}), '
          f'{len(keep)} vertices, vertex identity scan gap {gap:.1e} m; MeshLab corner UVs differing from the kept vertex (ignored): {bad_uv}', flush=True)
while len(binary) % 4:
    binary.append(0)
doc['buffers'][0]['byteLength'] = len(binary)
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
out = struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binary)) + struct.pack('<II', len(js), 0x4E4F534A) + js \
    + struct.pack('<II', len(binary), 0x004E4942) + bytes(binary)
open(OUT, 'wb').write(out)
print('LOD1TEX written', OUT)
