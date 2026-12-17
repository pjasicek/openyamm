#!/usr/bin/env python3
"""UV-preserving LOD1 body for the Outlaw (step 4, 2026-12-11). apply.py gives the base's LOD1 the new layout by
projecting each LOD1 vertex onto LOD0, so faces that straddle a new chart seam reach across the atlas
(reduction_uv_audit: 331 escaping faces; the base's own LOD1 on its own layout 111). Here LOD1's body primitive is
rebuilt from LOD0's body primitive (mesh "Thief" primitive 0, old daggers already dropped):
- LOD0's vertices are merged by position and UV (normal splits join; UV seams stay apart), so every UV chart is its
  own piece and the chart borders are mesh borders;
- MeshLab's quadric edge collapse with preserved borders (vcg clears the writable flag of border vertices: a seam
  vertex never moves, so both sides of a seam keep the same polyline and no crack opens), no optimal placement
  (every LOD1 vertex is a LOD0 vertex, tracked through the vertex quality), normals preserved;
- each LOD1 corner takes the LOD0 vertex at that position and UV whose normal is nearest the LOD1 face's normal, with
  its normal, UV, joints and weights verbatim.
Target: the triangle count of the LOD1 it replaces (unless given). LOD1's head primitive and the shadow meshes are
untouched. (MeshLab's texture-aware variant on the position-welded mesh left 199 faces on no single chart and 278
escaping in the audit, 2026-12-11.)
Run with claude_shared/meshlab_venv/bin/python (pymeshlab).
Usage: lod1_rebuild.py <in glb> <out glb> [<target triangles>] [--tex=<UV weight>]   (--tex: the texture-aware
collapse, the UV distortion in the cost)"""
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
import pymeshlab as ml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith("--tex")]
TEX = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--tex=")), 0))
SRC, OUT = ARGS[0], ARGS[1]
g = Glb(SRC)
doc = g.doc
assert doc['meshes'][0]['name'] == 'Thief' and doc['meshes'][1]['name'] == 'Thief_LOD1'
pr0 = doc['meshes'][0]['primitives'][0]
pr1 = doc['meshes'][1]['primitives'][0]
A = {k: g.accessor(v) for k, v in pr0['attributes'].items()}
T = g.accessor(pr0['indices']).reshape(-1, 3).astype(np.int64)
old1 = doc['accessors'][pr1['indices']]['count'] // 3
target = int(ARGS[2]) if len(ARGS) > 2 else old1
P = A['POSITION'].astype(np.float64)
N = A['NORMAL'].astype(np.float64)
UV = A['TEXCOORD_0'].astype(np.float64)

key = np.c_[np.round(P / 1e-6).astype(np.int64), np.round(UV * 1e6).astype(np.int64)]
_, uvv = np.unique(key, axis=0, return_inverse=True)
uvv = uvv.reshape(-1)
fa = uvv[T]
used = np.unique(fa)
rep = np.zeros(uvv.max() + 1, np.int64)
rep[uvv[T.reshape(-1)]] = T.reshape(-1)
members = {}
for v in np.unique(T):
    members.setdefault(uvv[v], []).append(v)
print(f'LOD0 body: {len(T)} triangles, {len(np.unique(T))} vertices, {len(used)} position+UV vertices')

if TEX:
    # MeshLab takes wedge UVs with a texture only from a file: OBJ with a material (decimate_tex.py's route); the
    # output corners are matched back by position and nearest UV among the position+UV vertices there
    WORK = HERE / 'work' / 'lod1'
    WORK.mkdir(parents=True, exist_ok=True)
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))  # noqa: E731
    open(WORK / 'tex.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
                                       + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff')) + chunk(b'IEND', b''))
    open(WORK / 'in.mtl', 'w').write('newmtl m\nmap_Kd tex.png\n')
    loc = np.searchsorted(used, fa)
    wuv = UV[rep[fa]].reshape(-1, 2)
    with open(WORK / 'in.obj', 'w') as f:
        f.write('mtllib in.mtl\n')
        f.writelines(f'v {x:.9g} {y:.9g} {z:.9g}\n' for x, y, z in P[rep[used]])
        f.writelines(f'vt {u:.9g} {v:.9g}\n' for u, v in wuv)
        f.write('usemtl m\n')
        f.writelines(f'f {a + 1}/{3 * i + 1} {b + 1}/{3 * i + 2} {c + 1}/{3 * i + 3}\n' for i, (a, b, c) in enumerate(loc))
    ms = ml.MeshSet()
    ms.load_new_mesh(str(WORK / 'in.obj'))
    ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=target, qualitythr=0.3,
                                                              extratcoordw=TEX, preserveboundary=True,
                                                              boundaryweight=1.0, optimalplacement=False,
                                                              preservenormal=True, planarquadric=False)
    ms.save_current_mesh(str(WORK / 'out.obj'), save_textures=False)
    vs, vts, fs, fts = [], [], [], []
    for line in open(WORK / 'out.obj'):
        p = line.split()
        if p and p[0] == 'v':
            vs.append([float(x) for x in p[1:4]])
        elif p and p[0] == 'vt':
            vts.append([float(x) for x in p[1:3]])
        elif p and p[0] == 'f':
            q = [s.split('/') for s in p[1:4]]
            fs.append([int(s[0]) - 1 for s in q])
            fts.append([int(s[1]) - 1 for s in q])
    vs, fs, cuv = np.array(vs), np.array(fs), np.array(vts)[np.array(fts)]
    from scipy.spatial import cKDTree
    tree = cKDTree(P[rep[used]])
    dist, _ = tree.query(vs)
    assert dist.max() < 1e-5, f'a LOD1 vertex moved ({dist.max()})'
    near = tree.query_ball_point(vs, 1e-5)
    F = np.zeros(fs.shape, np.int64)
    uv_err = np.zeros(fs.shape)
    for i in range(len(fs)):
        for k in range(3):
            cd = used[np.array(near[fs[i, k]])]
            e = np.linalg.norm(UV[rep[cd]] - cuv[i, k], axis=1)
            F[i, k] = cd[int(np.argmin(e))]
            uv_err[i, k] = e.min()
    print(f'texture-aware collapse (UV weight {TEX}): corners off their vertex UV {int((uv_err > 1e-5).sum())} '
          f'(max {uv_err.max():.2e})')
else:
    m = ml.Mesh(vertex_matrix=P[rep[used]], face_matrix=np.searchsorted(used, fa).astype(np.int32),
                v_scalar_array=used.astype(np.float64))
    ms = ml.MeshSet()
    ms.add_mesh(m)
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=target, qualitythr=0.3, preserveboundary=True,
                                                boundaryweight=1.0, preservenormal=True, preservetopology=False,
                                                optimalplacement=False, planarquadric=False, autoclean=True)
    out = ms.current_mesh()
    ids = np.round(out.vertex_scalar_array()).astype(np.int64)
    F = ids[out.face_matrix()]
    pos_err = np.abs(out.vertex_matrix() - P[rep[ids]]).max()
    assert pos_err < 1e-6, f'a LOD1 vertex moved ({pos_err})'
fn = np.cross(P[rep[F[:, 1]]] - P[rep[F[:, 0]]], P[rep[F[:, 2]]] - P[rep[F[:, 0]]])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
corner_src = np.zeros(F.shape, np.int64)
for i in range(len(F)):
    for k in range(3):
        cd = np.array(members[F[i, k]])
        corner_src[i, k] = cd[int(np.argmax(N[cd] @ fn[i]))]
src_v, idx = np.unique(corner_src, return_inverse=True)
for k, acc in pr1['attributes'].items():
    g.set_accessor(acc, A[k][src_v])
g.set_accessor(pr1['indices'], idx.reshape(-1))
g.save(OUT)
print(f'LOD1 body: {len(F)} triangles (was {old1}, target {target}), {len(src_v)} vertices -> {OUT}')
