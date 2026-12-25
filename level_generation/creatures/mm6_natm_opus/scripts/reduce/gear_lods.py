"""gear_lods.py <spear|buckler> <glb with LOD0 only> <out.glb>: LOD1 to LOD3 of the spear or the buckler from fewer rings and sides of the same grids (gearlib.py). Every corner takes UV and normal of a vertex of LOD0; the place is LOD0's too, but for bands that would cut into what they go round (moved out).
LOD0, pictures and the three variants stay byte for byte. After mm6_bar1_opus/scripts/reduce/sword_lods.py."""
import copy, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
kind = sys.argv[1]; g = Glb(sys.argv[2]); m0 = g.d['meshes'][0]; pr = m0['primitives'][0]; ac = {k: g.acc(i) for k, i in pr['attributes'].items()}; FG = g.acc(pr['indices']).reshape(-1, 3).astype(int); X = ac['POSITION'].astype(float); UV = ac['TEXCOORD_0'].astype(float); N = ac['NORMAL'].astype(float)
q = np.load(P / f'work/frozen/{kind}.npz'); parts = {str(n): q[f'{n}|v'].astype(float) for n in q['names']}
pv = [(n, i) for n, v in parts.items() for i in range(len(v))]; allv = np.vstack(list(parts.values())); K = np.ptp(X[:, 2]) / np.ptp(allv[:, 2]); lo = X.min(0) - allv.min(0) * K; assert np.abs(lo).max() < 2e-5, lo      # frozen axes = the file's, times K
gz = np.load(P / 'work/frozen/geo_Gear.npz'); own, gf, lab = gz['own'] * K, gz['f'], gz['lab'].astype(str); s = np.char.startswith(lab, kind.capitalize()); src = own[gf[s]]; labs = lab[s]; assert len(src) == len(FG)
from scipy.spatial import cKDTree
d, near = cKDTree(src.reshape(len(src), 9)).query(np.stack([X[np.roll(FG, r, 1)].reshape(len(FG), 9) for r in range(3)], 1).reshape(-1, 9)); d = d.reshape(-1, 3); near = near.reshape(-1, 3); r = d.argmin(1); assert d.min(1).max() < 1e-4; part = np.array([x.split('.')[1] for x in labs[near[np.arange(len(FG)), r]]])
fn = np.cross(X[FG[:, 1]] - X[FG[:, 0]], X[FG[:, 2]] - X[FG[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-15
par = list(range(len(FG)))
def find(x):
    while par[x] != x: x = par[x]
    return x
ed = {}
for f in range(len(FG)):
    for i in range(3):
        a, b = sorted((tuple(X[v].round(5)) + tuple(UV[v].round(5)) for v in (FG[f, i], FG[f, (i + 1) % 3]))); e = (a, b)
        if e in ed: par[find(f)] = find(ed[e])
        else: ed[e] = f
chart = np.array([find(f) for f in range(len(FG))]); area = lambda a, b, c: np.linalg.norm(np.cross(b - a, c - a)); uva = lambda a, b, c: abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]); med = np.median([uva(*UV[f]) / max(area(*X[f]), 1e-12) for f in FG])
LOST = []
def corners(name, tri, pos):
    """for a new triangle (vertex numbers of the part, places): the file records with the fitting UVs, all from one chart if it can be"""
    v = parts[name] * K; fs = np.flatnonzero(part == name); p = np.array(pos); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); ok = fs[fn[fs] @ n > .1]; ok = ok if len(ok) else fs; c = v[list(tri)].mean(0); ok = ok[np.argsort(np.linalg.norm(X[FG[ok]].mean(1) - c, axis=1) + .02 * (1 - fn[ok] @ n))]
    at = lambda f, t: [FG[f, i] for i in range(3) if np.linalg.norm(X[FG[f, i]] - v[t]) < 3e-5]
    for ch in dict.fromkeys(chart[ok].tolist()):
        o = []
        for t in tri: r = [(N[x] @ n, x) for f in fs[chart[fs] == ch] for x in at(f, t)]; o.append(max(r)[1] if r else None)
        if None not in o and .1 * med < uva(*UV[o]) / max(area(*v[list(tri)]), 1e-12) < 4 * med: return [(x, x) for x in o]
    LOST.append(name); f = ok[0]; D = np.linalg.norm(v[list(tri)][:, None] - X[FG[f]][None], axis=2); perm = min(((0, 1, 2), (1, 2, 0), (2, 0, 1)), key=lambda z: sum(D[i, z[i]] for i in range(3))); o = []
    for i, t in enumerate(tri): o.append((max((N[x] @ n, x) for f_ in fs for x in at(f_, t))[1], int(FG[f, perm[i]])))
    return o
def ring(name, R, S, keep, sides, tip=None, base=None, grow=1., close=True, flip=None):
    """tube of rings `keep` with `sides` of S; grow: ring number -> factor about the ring's middle; triangles look away from the middle line"""
    v = parts[name] * K; rows = [[r * S + i for i in sides] for r in keep]; pos = {}
    for r, row in zip(keep, rows): c = v[r * S:r * S + S].mean(0); k = grow.get(r, 1.) if isinstance(grow, dict) else grow; [pos.__setitem__(i, c + (v[i] - c) * k) for i in row]
    T = []; m = len(sides); cs = [np.mean([pos[i] for i in row], 0) for row in rows]
    def add(t, c):
        p = [pos[i] for i in t]; n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(n) > 1e-12: T.append((name, tuple(t) if n @ (np.mean(p, 0) - c) > 0 else (t[0], t[2], t[1]), pos))
    for (a, ca), (b, cb) in zip(zip(rows, cs), zip(rows[1:], cs[1:])):
        for i in range(m if close else m - 1): j = (i + 1) % m; add((a[i], a[j], b[j]), (ca + cb) / 2); add((a[i], b[j], b[i]), (ca + cb) / 2)
    for e, row, c, o in ((tip, rows[-1], cs[-1], cs[-2]), (base, rows[0], cs[0], cs[1])):
        if e is not None: pos[e] = v[e]; [add((row[i], row[(i + 1) % m], e), o + (o - c) * 0) for i in range(m)]
    return T
def surf(name, tris, want, grow=None):
    v = parts[name] * K; pos = {i: v[i] for i in range(len(v))} | (grow or {}); T = []
    for t in tris: p = [pos[i] for i in t]; n = np.cross(p[1] - p[0], p[2] - p[0]); T.append((name, tuple(t) if n @ want(np.mean(p, 0)) > 0 else (t[0], t[2], t[1]), pos))
    return T
def level(l):
    if kind == 'spear':
        T = ring('Shaft', 6, 6, {1: [0, 2, 3, 5], 2: [0, 3, 5], 3: [0, 3, 5]}[l], {1: [0, 1, 2, 3, 4, 5], 2: [0, 2, 3, 5], 3: [0, 2, 4]}[l], base=(36 if l < 3 else None), grow={1: 1., 2: 1.06, 3: 1.25}[l])
        for w in range(4): T += ring(f'Winding{w}', 4, 7, {1: [0, 2, 3], 2: [0, 3], 3: [0, 3]}[l], {1: [0, 1, 3, 4, 6], 2: [0, 2, 4, 5], 3: [0, 2, 5]}[l], grow={1: 1.08, 2: 1.28, 3: 1.5}[l])
        return T + ring('Point', 5, 4, {1: [0, 1, 2, 3, 4], 2: [0, 1, 2, 3], 3: [0, 2, 3]}[l], range(4), tip=21, base=(20 if l == 1 else None))
    up = lambda s: (lambda c: np.array([0, 0, s])); quad = lambda a, b, c, d: [(a, b, c), (a, c, d)]
    def disc(R): return [t for a, b in zip(R, R[1:]) for i in range(8) for t in quad(a * 8 + i, a * 8 + (i + 1) % 8, b * 8 + (i + 1) % 8, b * 8 + i)] + [(24, R[0] * 8 + i, R[0] * 8 + (i + 1) % 8) for i in range(8)]
    T = surf('Face', disc({1: [0, 1, 2], 2: [1, 2], 3: [2]}[l]), up(1)) + surf('Inside', disc({1: [0, 2], 2: [0, 2], 3: [2]}[l]), up(-1))
    v = parts['Rim'] * K; mid = lambda i: v[4 * i:4 * i + 4].mean(0); T += [x for i in range(8) for a, b in {1: ((0, 1), (1, 2), (2, 3)), 2: ((0, 1), (1, 3)), 3: ((0, 1), (1, 3))}[l] for x in surf('Rim', quad(4 * i + a, 4 * ((i + 1) % 8) + a, 4 * ((i + 1) % 8) + b, 4 * i + b), lambda c, i=i: c - (mid(i) + mid((i + 1) % 8)) / 2)]
    for n in ('Strap0', 'Strap1'):
        v = parts[n] * K; keep = {1: [1, 2, 4, 6, 8, 10, 11], 2: [1, 3, 6, 9, 11], 3: [1, 3, 6, 9, 11]}[l]; arc = v[8:44]; c = (arc.min(0) + arc.max(0)) / 2; c[2] = v[[8, 40]].mean(0)[2]; k = {1: 1.02, 2: 1.05, 3: 1.05}[l]; pos = {i: np.array([c[0] + (v[i][0] - c[0]) * k, v[i][1], c[2] + (v[i][2] - c[2]) * k]) for r in keep[1:-1] for i in range(4 * r, 4 * r + 4)}
        for a, b in zip(keep, keep[1:]):
            m_ = v[[4 * a, 4 * a + 1, 4 * a + 2, 4 * a + 3, 4 * b, 4 * b + 1, 4 * b + 2, 4 * b + 3]].mean(0)
            for s0, s1 in {1: ((0, 1), (1, 2), (2, 3)), 2: ((1, 2), (3, 0)), 3: ((1, 2),)}[l]: T += surf(n, quad(4 * a + s0, 4 * b + s0, 4 * b + s1, 4 * a + s1), lambda x, a=a, b=b, s0=s0, s1=s1: (v[[4 * a + s0, 4 * a + s1, 4 * b + s0, 4 * b + s1]].mean(0) - v[[*range(4 * a, 4 * a + 4), *range(4 * b, 4 * b + 4)]].mean(0)))
    return T
ids = []
for l in (1, 2, 3):
    LOST.clear(); T = level(l); rec, P_, cnt = [], [], {}
    for name, t, pos in T: rec += corners(name, t, [pos[i] for i in t]); P_ += [pos[i] for i in t]; cnt[name] = cnt.get(name, 0) + 1
    rec = np.array(rec); key, ix = np.unique(np.c_[rec, np.round(np.array(P_) * 1e6).astype(int)], axis=0, return_index=True)[1], np.unique(np.c_[rec, np.round(np.array(P_) * 1e6).astype(int)], axis=0, return_inverse=True)[1].ravel(); at = {}
    for k, i in pr['attributes'].items(): val = np.array(P_)[key] if k == 'POSITION' else ac[k][rec[key, int(k.startswith('TEXCOORD'))]]; at[k] = g.add(val, g.d['accessors'][i]['type'], g.d['accessors'][i]['componentType'], k == 'POSITION')
    new = copy.deepcopy({k: v for k, v in pr.items() if k not in ('attributes', 'indices')}); new.update(attributes=at, indices=g.add(ix.reshape(-1, 1), 'SCALAR', 5123)); ids.append(len(g.d['meshes'])); g.d['meshes'].append(dict(name=f"{m0['name']}_LOD{l}", primitives=[new])); v = np.array(P_); fa = np.cross(v[1::3] - v[0::3], v[2::3] - v[0::3]); bad = (np.einsum('ij,ij->i', fa, ac['NORMAL'][rec[0::3, 0]].astype(float)) < 0).sum()
    print(f'LOD{l}', len(T), '%.0f %%' % (100 * len(T) / len(FG)), cnt, 'over two charts', len(LOST), 'normal against face', int(bad), 'box mm', (v.min(0) * 1000).round(1), (v.max(0) * 1000).round(1))
print('LOD0', len(FG), 'box mm', (X.min(0) * 1000).round(1), (X.max(0) * 1000).round(1)); m0.setdefault('extras', {})['openyamm_lods'] = ids; g.write(sys.argv[3]); print('WROTE', sys.argv[3])
