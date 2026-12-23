"""layers1.py <lods.glb>: LOD1. The shared builder reduces skirt, lining and inner robe apart from each other, with other vertices and weights; in the run and in Death they drift apart and the dark inside
comes through as dashes (scripts/dash.py measures it). So skirt, its lining and the inner robe are LOD0's own triangles; the cape is reduced over the poses of all clips (posed.py; its turned-in side edge got lost) and its
lining is the same cape turned over: the same vertices and weights, the lining's own texture. Lining triangles nobody ever sees (dash.seen) are left out."""
import sys; from pathlib import Path; f = Path(sys.argv[1]); ARG = sys.argv[2:]; sys.argv = ['dash.py', str(f)]; sys.path.insert(0, str(Path(__file__).parent)); from dash import *
sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts')); from transfer_textures import closest_on_triangles
from PIL import Image, ImageDraw; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def comps(w): k = w.max() + 1; return connected_components(coo_matrix((np.ones(w.size), (w.ravel(), np.roll(w, 1, 1).ravel())), shape=(k, k)), directed=False)[1][w[:, 0]]
import build_far as BF; CAPE = (int(ARG[0]), float(ARG[1])) if len(ARG) > 1 else (285, 2.)
WHOLE = ('Skirt', 'SkirtIn', 'Inner', 'InnerBack'); b = bytearray(B); m0 = next(x for x in d['meshes'] if x['name'] == 'M274'); m1 = next(x for x in d['meshes'] if x['name'] == 'M274_LOD1'); L0, L1 = mesh('LOD0'), mesh('LOD1'); k = 0
p1 = m1['primitives'][k]; p0 = next(p for p in m0['primitives'] if p['material'] == p1['material']); assert m0['primitives'][0] is p0
A0, A1 = ({s: acc(i) for s, i in p['attributes'].items()} for p in (p0, p1)); F0, F1 = (acc(p['indices']).reshape(-1, 3).astype(int) for p in (p0, p1)); lab0, lab1 = L0[4][:len(F0)], L1[4][:len(F1)].copy(); assert not np.isin(L1[4][len(F1):], WHOLE + ('Cape', 'CapeIn')).any()
for s in A1:
    if s not in A0: A0[s] = np.zeros((len(A0['POSITION']), 4), A1[s].dtype)
    if A0[s].dtype != A1[s].dtype: print('type', s, A0[s].dtype, A1[s].dtype); assert s.startswith('WEIGHTS') and A1[s].dtype.kind == 'f'; A0[s] = (A0[s] / {'u1': 255, '<u2': 65535, 'uint8': 255, 'uint16': 65535}[str(A0[s].dtype)]).astype(A1[s].dtype)
w = np.unique(np.round(A1['POSITION'], 6), axis=0, return_inverse=True)[1].ravel(); cp = comps(w[F1])
for q in np.unique(cp):
    m = cp == q; u, z = np.unique(lab1[m], return_counts=True)
    if np.isin(u, WHOLE + ('Cape', 'CapeIn')).any(): print('piece', m.sum(), dict(zip(u, z)))
    lab1[m] = u[z.argmax()] if z.max() > .7 * z.sum() else lab1[m]
sys.argv = ['x', str(f)]
def cut_edges(pt):
    """Edges of LOD0's cape where the texture is cut (above the hem trim on one side), as pairs of welded points."""
    f = F0[lab0 == 'Cape']; x = acc(p0['attributes']['POSITION']).astype(float); i = cKDTree(pt).query(x[f].reshape(-1, 3))[1].reshape(-1, 3); e = {}
    for a, b_ in zip(i, f):
        for k_ in range(3): q = sorted(((a[k_], b_[k_]), (a[k_ - 2], b_[k_ - 2]))); e.setdefault((int(q[0][0]), int(q[1][0])), set()).add((int(q[0][1]), int(q[1][1])))
    return [k_ for k_, v in e.items() if len(v) > 1]
BF.b.collapse = lambda pt, fa, target, w=0.: BF.moving(pt, fa[BF.label(pt, fa) == 'Cape'], CAPE[0], CAPE[1], 'Cape', cut_edges(pt))
co, add = BF.b.decimate_primitive(d, bytes(B), p0, .5); n0 = len(A0['POSITION']); src_ = np.array([x[0] for x in add], int)
for s in A0:      # LOD0's vertices, then the corners made new at texture seams
    e = A0[s][src_].copy()
    if s == 'TEXCOORD_0': e = np.array([A0[s][x[0]] if x[1] is None else x[1] for x in add], 'f4').reshape(-1, 2)
    if s == 'NORMAL': e[[i for i, x in enumerate(add) if x[2]]] *= -1
    A0[s] = np.concatenate([A0[s], e])
co = np.where(co >= 0, co, n0 - 1 - co); XC = A0['POSITION'].astype(float); LC = F0[lab0 == 'Cape']; UC = A0['TEXCOORD_0']
def off(faces, S=2048):
    """Share of each triangle that reads outside LOD0's cape chart."""
    im = Image.new('L', (S, S)); dr = ImageDraw.Draw(im); [dr.polygon([tuple(x * S) for x in t], fill=255, outline=255) for t in UC[LC]]
    q = np.clip((np.einsum('kc,tcd->tkd', np.random.default_rng(0).dirichlet([1, 1, 1], 60), UC[faces]) * S).astype(int), 0, S - 1); return 1 - (np.asarray(im)[q[..., 1], q[..., 0]] > 0).mean(1)
# The chart has a slit; the shared builder reads across it, into unpainted texture. Such a triangle takes the nearest points of the cloth reached from its middle without crossing a cut.
e = {}; [e.setdefault(tuple(sorted((int(t[k_]), int(t[k_ - 2])))), []).append(n_) for n_, t in enumerate(LC) for k_ in range(3)]; nb = [set() for _ in LC]; [nb[a].add(c_) for v in e.values() for a in v for c_ in v if a != c_]
bad = np.flatnonzero(off(co) > .05); print('cape off its chart', len(bad), end=' ')
for i in bad:
    x = XC[co[i]]; mid = x.mean(0); R = 1.3 * np.linalg.norm(x - mid, axis=1).max(); D = closest_on_triangles(mid[None], *(XC[LC][None, :, k_] for k_ in range(3)))[0][0]; got = {int(D.argmin())}; todo = list(got)
    while todo:
        for z in nb[todo.pop()]:
            if z not in got and D[z] < R: got.add(z); todo.append(z)
    T = LC[sorted(got)]; D, ba = closest_on_triangles(x, *(np.repeat(XC[T][None, :, k_], 3, 0) for k_ in range(3))); j = D.argmin(1)
    k0 = len(XC); A0 = {s: np.concatenate([A0[s], A0[s][co[i]]]) for s in A0}; A0['TEXCOORD_0'][k0:] = (ba[np.arange(3), j][:, :, None] * UC[T[j]]).sum(1); XC = A0['POSITION'].astype(float); UC = A0['TEXCOORD_0']; co[i] = np.arange(k0, k0 + 3)
z = off(co); print('->', (z > .05).sum(), 'worst', z.max().round(2), end=', ')
cape = co[:, ::-1]; gone = np.isin(lab1, WHOLE + ('Cape', 'CapeIn')); whole = np.isin(lab0, WHOLE)
X1 = A1['POSITION'].astype(float); X0 = A0['POSITION'].astype(float); L = F0[lab0 == 'CapeIn']; chart = comps(F0)[lab0 == 'CapeIn']
X1 = A0['POSITION'].astype(float); q = cKDTree(X0[L].mean(1)).query(X1[cape].mean(1))[1]; uv = np.zeros((len(cape), 3, 2))
for i in range(len(cape)):
    T = L[chart == chart[q[i]]]; t = X0[T]; D, ba = closest_on_triangles(X1[cape[i]], *(np.repeat(t[None, :, c], 3, 0) for c in range(3))); j = D.argmin(1); uv[i] = (ba[np.arange(3), j][:, :, None] * A0['TEXCOORD_0'][T[j]]).sum(1)
c = cape.ravel(); tw = {s: A0[s][c].copy() for s in A1}; tw['NORMAL'] = -tw['NORMAL']; tw['TEXCOORD_0'] = uv.reshape(-1, 2).astype('f4')
if 'TANGENT' in tw: tw['TANGENT'][:, 3] *= -1
PART = [(A1, F1[~gone], False), (A0, co, False), *((A0, F0[lab0 == n], n != 'Skirt') for n in WHOLE), (tw, np.arange(len(c)).reshape(-1, 3), True)]
def join(keep):
    out = {s: [] for s in A1}; tri = []; o = 0
    for (A, F, _), k in zip(PART, keep):
        u, v = np.unique(F[k], return_inverse=True); v = v.reshape(-1, 3); a = {s: A[s][u] for s in A1}
        if A is tw: r, y = np.unique(np.concatenate([a[s].astype(float).round(6) for s in sorted(a)], 1), axis=0, return_index=True, return_inverse=True)[1:]; a = {s: a[s][r] for s in a}; v = y.reshape(-1)[v]
        [out[s].append(a[s]) for s in out]; tri.append(v + o); o += len(a['POSITION'])
    return {s: np.concatenate(out[s]) for s in out}, np.concatenate(tri)
keep = [np.ones(len(x[1]), bool) for x in PART]; A, F = join(keep); wt = np.hstack([A[s].astype(float) for s in sorted(A) if s.startswith('WEI')]); jt = np.hstack([A[s].astype(int) for s in sorted(A) if s.startswith('JOI')]); n = seen((A['POSITION'], F.astype(np.int32).copy(), jt, wt, None)); o = 0
for i, x in enumerate(PART):
    m = n[o:o + len(x[1])]; o += len(m)
    if x[2]: z = np.sort(m); keep[i] = m > z[np.searchsorted(np.cumsum(z), .002 * z.sum())]
    print(('others', 'Cape', *WHOLE, 'cape turned')[i], keep[i].sum(), 'of', len(m), end=', ')
A, F = join(keep)
def store(x, i, tgt):
    q = d['accessors'][i]; x = np.ascontiguousarray(x)
    while len(b) % 4: b.append(0)
    d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes, target=tgt)); b.extend(x.tobytes()); a = dict(bufferView=len(d['bufferViews']) - 1, componentType=q['componentType'], count=len(x), type=q['type'], **({'normalized': True} if q.get('normalized') else {}))
    if q['type'] == 'VEC3': a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    d['accessors'].append(a); return len(d['accessors']) - 1
new = {s: store(A[s], p1['attributes'][s], 34962) for s in A}; i = store(F.reshape(-1, 1).astype({5123: '<u2', 5125: '<u4'}[d['accessors'][p1['indices']]['componentType']]), p1['indices'], 34963); assert len(A['POSITION']) < 65536
p1['attributes'] = new; p1['indices'] = i; 
ex = m0['extras']; si = ex['openyamm_shadow_lods'][1]; sh = BF.b.merge_body_shadow(d, b, m1); sh['name'] = d['meshes'][si]['name']; ext = d['meshes'][si]['primitives'][0].get('extensions')      # the shadow follows the new cloth
if ext: sh['primitives'][0]['extensions'] = ext
BF.b.tuck_shadow(d, b, sh, m0, 1); d['meshes'][si] = sh; b = bytearray(BF.b.compact(d, b)); d['buffers'][0]['byteLength'] = len(b)
while len(b) % 4: b.append(0)
s = json.dumps(d, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); t = f.with_suffix('.tmp'); t.write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(s) + len(b)) + struct.pack('<II', len(s), 0x4e4f534a) + s + struct.pack('<II', len(b), 0x4e4942) + bytes(b)); t.rename(f)
print('LOD1 body', len(F1), '->', len(F), 'triangles; whole LOD1', len(L1[1]) - len(F1) + len(F))
