"""lining_fit.py <lods.glb>: LOD1. The shared builder reduces cloth, lining and the floor in the robe apart from each other, with other vertices and weights; when the skirt bends (Death) they drift apart
and lining and floor come through the cloth as black dashes (the lead, STOP B; work/floorchk.py measures it). So skirt, its lining, the floor and the claws are LOD0's own triangles, and the backs of the
banners and the sleeve linings are the reduced outer triangles turned over, with the very same vertices and weights and the lining's own texture."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts'))
from transfer_textures import closest_on_triangles
f = Path(sys.argv[1]); raw = f.read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); b = bytearray(raw[28 + n:]); DT = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def view(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = NC[a['type']]; d = np.dtype(DT[a['componentType']]); return np.ndarray((a['count'], c), d, b, o, (v.get('byteStride', c * d.itemsize), d.itemsize)).copy()
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); face = lambda x: unit(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]))
def comps(w): k = w.max() + 1; _, c = connected_components(coo_matrix((np.ones(w.size), (w.ravel(), np.roll(w, 1, 1).ravel())), shape=(k, k)), directed=False); return c[w[:, 0]]
g = np.load(P / 'work/rig.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); RV = g['v'] @ C.T; names = np.array([str(x) for x in g['parts']]); vp = names[g['part']]
node = next(x for x in doc['nodes'] if x.get('name') == 'M170' and 'mesh' in x); m0 = doc['meshes'][node['mesh']]; p1 = doc['meshes'][m0['extras']['openyamm_lods'][0]]['primitives'][0]; p0 = next(p for p in m0['primitives'] if p['material'] == p1['material'])
A0 = {k: view(i) for k, i in p0['attributes'].items()}; A1 = {k: view(i) for k, i in p1['attributes'].items()}; F0, F1 = (view(p['indices']).reshape(-1, 3).astype(int) for p in (p0, p1))
for k in A1: A0.setdefault(k, np.zeros((len(A0['POSITION']), 4), A1[k].dtype))
X0, X1 = A0['POSITION'].astype(float), A1['POSITION'].astype(float); d, i = cKDTree(RV).query(X0); fp0 = np.where((d[F0] > 1e-4).any(1), 'plug', vp[i[F0[:, 0]]]); fp0[(fp0 == 'plug') & (X0[F0][:, :, 1].max(1) < .3)] = 'floor'
c0, n0 = X0[F0].mean(1), face(X0[F0]); tree = cKDTree(c0); wd = np.unique(A1['POSITION'], axis=0, return_inverse=True)[1].ravel(); cp = comps(wd[F1]); n1 = face(X1[F1]); d, i = tree.query(X1[F1].mean(1), k=24); lab = fp0[i[np.arange(len(F1)), (d + np.where((n0[i] * n1[:, None]).sum(-1) < .4, .05, 0)).argmin(1)]]; part = lab.copy()
for q in np.unique(cp): m = cp == q; u, z = np.unique(lab[m], return_counts=True); part[m] = 'floor' if abs(n1[m][:, 1].mean()) > .5 and X1[F1[m]][:, :, 1].max() < .4 else u[z.argmax()]
out = {k: [] for k in A1}; tri = []; total = 0
def add(att, faces):
    global total
    [out[k].append(att[k]) for k in out]; tri.append(faces + total); total += len(att['POSITION'])
def take(A, faces): u, w = np.unique(faces, return_inverse=True); add({k: A[k][u] for k in out}, w.reshape(-1, 3))
WHOLE = lambda p: np.isin(p, ('Skirt', 'ZHem', 'floor')) | np.char.startswith(p.astype(str), 'Nail'); BACK = np.array([str(p)[:2] in ('ZB', 'ZS') for p in part]); gone = WHOLE(part) | BACK
take(A1, F1[~gone]); take(A0, F0[WHOLE(fp0)]); print('LOD1:', int(gone.sum()), 'triangles out, from LOD0', int(WHOLE(fp0).sum()), end='')
chart = np.zeros(len(X0), int); cc = comps(F0); chart[F0.ravel()] = np.repeat(cc, 3)
def paint(x, z):
    """UV per corner (triangles x 3): the nearest point of one chart of the lining."""
    L = F0[fp0 == z]; q = cKDTree(X0[L].mean(1)).query(x.mean(1))[1]; ch = chart[L[:, 0]]; uv = np.zeros((len(x), 3, 2))
    for k in range(len(x)): T = L[ch == ch[q[k]]]; t = X0[T]; D, ba = closest_on_triangles(x[k], np.repeat(t[None, :, 0], 3, 0), np.repeat(t[None, :, 1], 3, 0), np.repeat(t[None, :, 2], 3, 0)); m = D.argmin(1); uv[k] = (ba[np.arange(3), m][:, :, None] * A0['TEXCOORD_0'][T[m]]).sum(1)
    return uv
def rim(w): e = [tuple(x) for x in np.r_[w[:, :2], w[:, 1:], w[:, [2, 0]]].tolist()]; s = set(e); return [x for x in e if x[::-1] not in s]
for z, o in (('ZBanner.L', 'Banner.L'), ('ZBanner.R', 'Banner.R'), ('ZSleeve.L', 'Tunic'), ('ZSleeve.R', 'Tunic')):
    ZV = RV[vp == z]; Oi = np.flatnonzero(fp0 == o); near = cKDTree(ZV).query(X0)[0] < 1e-3; use = near[F0[Oi]].any(1); T = F1[part == o]; T = T[use[cKDTree(c0[Oi]).query(X1[T].mean(1))[1]]]; T = T[:, ::-1]; corner = T.ravel(); att = {k: A1[k][corner] for k in out}; att['NORMAL'] = -att['NORMAL']; att['TEXCOORD_0'] = paint(X1[T], z).reshape(-1, 2).astype('f4'); N = len(T)
    if z[1] == 'S':      # the sleeve is closed up in the arm: a fan from the inner rim of the lining to its middle
        at1 = lambda a: X1[np.flatnonzero(wd == a)[0]]; cuff = cKDTree(np.array([at1(a) for e in rim(wd[F1[part == o]]) for a in e]))
        L = F0[fp0 == z]; v = np.unique(L); ap = v[cKDTree(X0[np.unique(F0[Oi])]).query(X0[v])[0].argmax()]; e = [x for x in rim(wd[T]) if max(cuff.query([at1(a) for a in x])[0]) > 1e-5]; first = {a: np.flatnonzero(wd == a)[0] for x in e for a in x}
        q = {k: np.array([y for x in e for y in (A1[k][first[x[1]]], A1[k][first[x[0]]], A0[k][ap])], A1[k].dtype) for k in out}; t = q['POSITION'].reshape(-1, 3, 3).astype(float); q['NORMAL'] = np.repeat(face(t), 3, 0).astype('f4'); q['TEXCOORD_0'] = paint(t, z).reshape(-1, 2).astype('f4'); att = {k: np.r_[att[k], q[k]] for k in out}; N += len(e); print(f', {z} fan {len(e)}', end='')
    u, w = np.unique(np.concatenate([att[k].astype('f8').round(6) for k in sorted(att)], 1), axis=0, return_index=True, return_inverse=True)[1:]; add({k: att[k][u] for k in out}, w.reshape(-1, 3)); print(f', {z} {N}', end='')
def store(x, ty, ct, target):
    while len(b) % 4: b.append(0)
    doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes, target=target)); b.extend(x.tobytes()); a = dict(bufferView=len(doc['bufferViews']) - 1, componentType=ct, count=len(x), type=ty)
    if ty == 'VEC3': a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    doc['accessors'].append(a); return len(doc['accessors']) - 1
for k in out: a = doc['accessors'][p1['attributes'][k]]; new = {q: a[q] for q in ('normalized',) if q in a}; p1['attributes'][k] = store(np.ascontiguousarray(np.concatenate(out[k]).astype(DT[a['componentType']])), a['type'], a['componentType'], 34962); doc['accessors'][-1].update(new)
T = np.concatenate(tri); p1['indices'] = store(T.reshape(-1, 1).astype('<u4'), 'SCALAR', 5125, 34963); print(f'; {len(F1)} -> {len(T)} triangles, {len(X1)} -> {total} vertices'); doc['buffers'][0]['byteLength'] = len(b)
while len(b) % 4: b.append(0)
s = json.dumps(doc, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); tmp = f.with_suffix('.tmp'); tmp.write_bytes(struct.pack('<III', 0x46546c67, 2, 12 + 8 + len(s) + 8 + len(b)) + struct.pack('<II', len(s), 0x4e4f534a) + s + struct.pack('<II', len(b), 0x4e4942) + bytes(b)); tmp.rename(f)
