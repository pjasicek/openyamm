"""The shared build_lods.py with a triangle budget per part at LOD2 and LOD3 (one collapse over everything eats face, hands and the belt). Inner shells and rims of thin cloth are left out: line.py adds
reversed twins of the outer shell after everything else. Called by repair_run.py with build_lods.py's arguments."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np, pymeshlab
from scipy.spatial import cKDTree
import build_lods as b
import farparts as p
# part: triangles at LOD2, at LOD3, weight of held borders
B = {'Skin': (390, 188, .3), 'Hair': (225, 96, .3), 'Eye': (16, 8, 0), 'Shirt': (220, 110, .3), 'Trousers': (156, 73, .3), 'Vest': (130, 66, 1), 'Lapel': (131, 131, 1), 'Cap': (16, 14, 1), 'Skirt_front': (60, 36, 1.5), 'Skirt_back': (52, 30, 1.5), 'Skirt_band': (8, 4, 1.5), 'Belt': (163, 163, 1.5), 'Collar': (30, 24, 1), 'Cuff': (28, 14, 1), 'Hand': (104, 74, .5), 'Pocket': (14, 0, 0), 'Pocket_flap': (10, 0, .5),
     'Boot': (74, 34, .3), 'Boot_cuff': (30, 20, 1), 'Boot_sole': (20, 10, 0), 'Boot_heel': (4, 4, 0), 'Boot_ball': (4, 4, 0)}
def key(n):
    if n.startswith('Cap'): return 'Cap'
    h, _, t = n.partition('.'); return h + (t[1:] if t[1:].startswith('_') and h == 'Boot' else '')
names = [str(x) for x in np.unique(p.fp)]
def dec(points, faces, target, hold, w=None):
    if target >= len(faces): return faces
    u, l = np.unique(faces, return_inverse=True); k = {} if w is None else {'v_scalar_array': w(points[u])}; m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=points[u], face_matrix=l.reshape(-1, 3).astype(np.int32), **k))
    m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preserveboundary=False, boundaryweight=max(hold, .01), optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=bool(k)); r = m.current_mesh(); d, i = cKDTree(points[u]).query(r.vertex_matrix()); assert d.max() < 1e-9; return u[i][r.face_matrix().astype(np.int64)]
def kept(points, a, b):
    """Share of the surface and, on the worst axis, of the extent that is left. Borders are weighted, never locked (preserveboundary): locked ones ate the shirt's whole budget and its sleeves."""
    ar = lambda f: np.linalg.norm(np.cross(points[f[:, 1]] - points[f[:, 0]], points[f[:, 2]] - points[f[:, 0]]), axis=1).sum(); e = lambda f: np.ptp(points[np.unique(f)], axis=0); x = e(a); k = x > .02; return ar(b) / ar(a), (e(b)[k] / x[k]).min() if k.any() else 1.
def face(X):      # y up, he faces +z: brow to chin most, then the ears, the neck under the collar least
    w = np.where(X[:, 1] > 1.54, 2., .4); w[(X[:, 1] > 1.545) & (X[:, 1] < 1.70) & (X[:, 2] > .07)] = 9; w[np.abs(X[:, 0]) > .085] = np.where(X[np.abs(X[:, 0]) > .085][:, 1] > 1.55, 5, .3); return w
def fingers(X):
    lo = X[:, 1].min(); return 1 + 4 * np.clip((lo + .10 - X[:, 1]) / .04, 0, 1)
def collapse(points, faces, target, weight=0.0):
    far = target / len(faces) < .125; i = p.label(points, faces); d = np.linalg.norm(points[faces].mean(1) - p.CEN[i], axis=1); assert np.median(d) < 1e-4, np.median(d); lab = p.fp[i]; gone = p.IN[i] | UNDER[i]; faces, lab = faces[~gone], lab[~gone]; out = []; say = []; bad = []
    for n in np.unique(lab):
        k = key(str(n)); t = B[k][1 if far else 0]
        if not t: continue
        q = faces[lab == n]; w = face if n == 'Skin' else fingers if k == 'Hand' else None; r = dec(points, q, t, B[k][2], w); out.append(r); ka, ke = kept(points, q, r); say.append(f'{n} {len(q)}->{len(r)} ({ka:.2f} {ke:.2f})'); bad += [f'{n} area {ka:.2f} extent {ke:.2f}'] * int(ka < .6 or ke < .75)
    q = np.vstack(out); print('BUDGET', 'LOD3' if far else 'LOD2', len(faces), '->', len(q), '; '.join(say)); assert not bad, ('part lost', bad); return q
LIGHT = p.light(); UNDER = (p.fp == 'Shirt') & (LIGHT < .12) & (np.abs(p.CEN[:, 0]) < .17)      # shirt in full shade under the vest, chest in shade under the shirt: at the far levels they only come through
CHEST = (p.fp == 'Skin') & (LIGHT < .25) & (p.CEN[:, 1] < 1.41); UNDER |= CHEST | ((p.fp == 'Trousers') & (LIGHT < .12) & (p.CEN[:, 1] < .475))      # and the trouser legs inside the boots: they came through the cuffs
print('left out: shirt under the vest', int((UNDER & ~CHEST).sum()), 'chest under the shirt', int(CHEST.sum()), 'of skin below 1.50 m', int(((p.fp == 'Skin') & (p.CEN[:, 1] < 1.50)).sum()))
def smooth(path, node):
    """Normals of LOD2 and LOD3 from their own shape, part by part. The LOD0 vertex normals they come with sit in folds; the normal map then had to bend them back so hard that it was all blotches."""
    import json, struct
    b_ = open(path, 'rb').read(); n = struct.unpack_from('<I', b_, 12)[0]; d = json.loads(b_[20:20 + n]); B_ = bytearray(b_[28 + n:]); T = {5126: '<f4', 5125: '<u4', 5123: '<u2'}; K = dict(SCALAR=1, VEC3=3)
    def view(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, B_, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize))
    base = {q_['attributes']['NORMAL'] for m in d['meshes'] if m['name'][-4:] not in ('LOD2', 'LOD3') for q_ in m['primitives'] if 'NORMAL' in q_['attributes']}
    for m in d['meshes']:
        if m['name'][-4:] not in ('LOD2', 'LOD3'): continue
        for q_ in m['primitives']:
            X = view(q_['attributes']['POSITION']).astype(float); f = view(q_['indices']).reshape(-1, 3).astype(int); N = view(q_['attributes']['NORMAL']); assert q_['attributes']['NORMAL'] not in base; lab = p.far(X, f); ids = {x: k for k, x in enumerate(np.unique(lab))}; vp = np.zeros(len(X)); vp[f.ravel()] = np.repeat([ids[x] for x in lab], 3)
            key = np.unique(np.c_[X.round(5), vp], axis=0, return_inverse=True)[1].reshape(-1); t = X[f]; e = t[:, [1, 2, 0]] - t; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); fn = un(np.cross(e[:, 0], e[:, 1])); u = un(e); ang = np.arccos(np.clip(-(u * u[:, [2, 0, 1]]).sum(-1), -1, 1)); s = np.zeros((key.max() + 1, 3)); [np.add.at(s, key[f[:, c]], fn * ang[:, c:c + 1]) for c in range(3)]; new = un(s)[key]; bad = np.linalg.norm(new, axis=1) < .5; new[bad] = N[bad]; N[:] = new.astype('f4')
        print('SMOOTH normals', m['name'])
    open(path, 'wb').write(b_[:28 + n] + bytes(B_))
if __name__ == '__main__': b.collapse = collapse; b.main(); smooth(sys.argv[3], sys.argv[2])
