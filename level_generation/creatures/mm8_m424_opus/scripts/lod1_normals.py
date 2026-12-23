"""lod1_normals.py <glb> <node> [--check | --normals | --lift]: LOD1 takes its vertex normals from LOD0 at the same place of the UV atlas. The shared builder's collapse mixes the normals of cloth and lining at the hems:
skirt, caps and boot cuffs turned dark at LOD1. The normal map was baked against LOD0's normals, so these are the right ones for it. Then the band and the lapels are lifted by LIFT, because the coarser cloth below came through. --normals before stitch_lod1.py (which moves points, so the place would be wrong after it), --lift after it. Rewrites the file."""
import json, os, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import farparts as p
LIFT = dict(Skirt_band=.0045, Lapel=.0015, Belt=.001)
path, node = sys.argv[1:3]; b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); T = {5126: '<f4', 5125: '<u4', 5123: '<u2'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def view(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize))
mesh = lambda name: sorted(next(m for m in d['meshes'] if m['name'] == name)['primitives'], key=lambda q: q['material']); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
for q0, q1 in zip(mesh(node), mesh(node + '_LOD1')):
    A0, A1 = q0['attributes'], q1['attributes']; assert A0['NORMAL'] != A1['NORMAL']; f = view(q0['indices']).reshape(-1, 3).astype(int); uv, N, X = (view(A0[k]).astype(float) for k in ('TEXCOORD_0', 'NORMAL', 'POSITION')); S = 12; g = np.array([(i, j, S - i - j) for i in range(S + 1) for j in range(S + 1 - i)]) / S
    pu = np.einsum('gk,fkc->fgc', g, uv[f]).reshape(-1, 2); pn = un(np.einsum('gk,fkc->fgc', g, N[f]).reshape(-1, 3)); px = np.einsum('gk,fkc->fgc', g, X[f]).reshape(-1, 3)
    f1 = view(q1['indices']).reshape(-1, 3).astype(int); u1, x1, n1 = view(A1['TEXCOORD_0']).astype(float), view(A1['POSITION']).astype(float), view(A1['NORMAL']); c = un(np.cross(x1[f1[:, 1]] - x1[f1[:, 0]], x1[f1[:, 2]] - x1[f1[:, 0]])); face = np.zeros_like(x1); [np.add.at(face, f1[:, k], c) for k in range(3)]; face = un(face)
    # last term of the score: at a hard edge LOD0 has several normals at one place
    dist, i = cKDTree(pu).query(u1, k=32); dot = (pn[i] * face[:, None]).sum(-1); sc = dist * 4 + np.linalg.norm(px[i] - x1[:, None], axis=2) + .02 * (dot < 0) + .002 * (1 - dot); j = i[np.arange(len(i)), sc.argmin(1)]; new = pn[j]; old = un(n1.astype(float)); a = np.degrees(np.arccos(np.clip((new * old).sum(1), -1, 1)))
    print(node, 'LOD1 vertices', len(a), 'normals off by more than 30 degrees', int((a > 30).sum()), 'more than 60', int((a > 60).sum()), 'median', round(float(np.median(a)), 1), 'against own faces: old < 0:', int(((old * face).sum(1) < 0).sum()), 'new < 0:', int(((new * face).sum(1) < 0).sum()), 'TANGENT' if 'TANGENT' in A1 else '')
    if '--check' in sys.argv: continue
    if '--lift' in sys.argv: new = old
    else: n1[:] = new.astype('f4')
    if '--normals' in sys.argv: continue
    part = p.far(X, f)[j // len(g)]; up = np.array([LIFT.get(str(x), 0) for x in part]); P1 = view(A1['POSITION']); out = new.copy(); hid = p.IN[p.label(X, f)][j // len(g)]
    for x in LIFT:                                             # cloth, cut edge and lining of a part move together, or slits open between them
        k = np.flatnonzero(part == x); o = k[~hid[k]]
        if len(o): c_ = x1[o]; near = cKDTree(c_).query_ball_point(x1[k], .03); m_ = un(np.stack([new[o[h]].sum(0) if h else new[k[r]] for r, h in enumerate(near)])); out[k] = m_
    move = out * up[:, None]; w = np.unique(np.round(x1, 6), axis=0, return_inverse=True)[1].reshape(-1); cnt = np.maximum(np.bincount(w, up > 0), 1); mv = np.stack([np.bincount(w, move[:, r]) / cnt for r in range(3)], 1)[w]; P1[:] = (x1 + mv).astype('f4'); a_ = d['accessors'][A1['POSITION']]
    lo, hi = P1.min(0).astype(float), P1.max(0).astype(float); assert (lo > np.array(a_['min']) - 1e-4).all() and (hi < np.array(a_['max']) + 1e-4).all(), 'the lift changed the outline box'; print('lifted', int((up > 0).sum()))
if '--check' not in sys.argv: open(path + '.tmp', 'wb').write(b[:28 + n] + bytes(B)); os.replace(path + '.tmp', path)
