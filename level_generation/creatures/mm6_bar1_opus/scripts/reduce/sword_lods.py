"""sword_lods.py <sword.glb with LOD0> <out.glb>: LOD1 to LOD3 of the sword, built from fewer rings of the same grids; every corner is a vertex of LOD0 with one of its own normals and, but for triangles over two charts, UVs, so textures and the three variants stay. LOD0 and pictures stay byte for byte.
Leaf of the guard = rings of four (base, widest place, tip) + two cap centres; blade = rings of four + tip (its second ring is a UV seam and stays); knob and hub = 42 point balls; grip and stones = rings of seven. (A collapse by qem.py lost leaves and tore the pommel off below 160 triangles.)"""
import copy, json, sys; from pathlib import Path; import numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import ConvexHull
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
g = Glb(sys.argv[1]); m0 = g.d['meshes'][0]; pr = m0['primitives'][0]; ac = {k: g.acc(i) for k, i in pr['attributes'].items()}; FG = g.acc(pr['indices']).reshape(-1, 3).astype(int)      # corners of the file, face order of the frozen mesh
q = np.load(P / 'work/frozen/geo_Sword.npz'); F, V = q['f'], q['v'].astype(float); assert len(F) == len(FG); nm = [str(x) for x in q['names']]; UV = ac['TEXCOORD_0'][FG]
e = np.r_[F[:, [0, 1]], F[:, [1, 2]]]; cl = connected_components(coo_matrix((np.ones(len(e)), e.T), (len(V), len(V))), directed=False)[1]; comp = [(nm[q['part'][cl[F[:, 0]] == c][0]], np.nonzero(cl[F[:, 0]] == c)[0], np.nonzero(cl == c)[0]) for c in range(cl.max() + 1)]
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12
par = list(range(len(F)))                                  # charts: faces joined over edges with the same UVs
def find(x):
    while par[x] != x: x = par[x]
    return x
ed = {}
for f in range(len(F)):
    for i in range(3):
        a, b = sorted([(int(F[f, i]), *UV[f, i].round(5)), (int(F[f, (i + 1) % 3]), *UV[f, (i + 1) % 3].round(5))]); k = (a, b)
        if k in ed: par[find(f)] = find(ed[k])
        else: ed[k] = f
chart = np.array([find(f) for f in range(len(F))])
def dense(tri, out): a, b = ac['TEXCOORD_0'][out[1:]] - ac['TEXCOORD_0'][out[0]]; return abs(a[0] * b[1] - a[1] * b[0]) / max(np.linalg.norm(np.cross(V[tri[1]] - V[tri[0]], V[tri[2]] - V[tri[0]])) * K ** 2, 1e-12)      # texture per m2 (4.6 on LOD0): more = the triangle runs over foreign charts
K = float(np.ptp(ac['POSITION'][:, 2]) / np.ptp(V[:, 2])) if np.ptp(ac['POSITION'][:, 2]) > .5 else float(np.ptp(ac['POSITION'][:, 1]) / np.ptp(V[:, 2]))
def corners(tri, fs):
    """file corners for a new triangle: the chart of the source face that lies nearest and looks the same way, then in it the record whose normal fits best"""
    n = np.cross(V[tri[1]] - V[tri[0]], V[tri[2]] - V[tri[0]]); n /= np.linalg.norm(n); c = V[list(tri)].mean(0); ok = fs[fn[fs] @ n > .2]; ok = ok if len(ok) else fs; order = ok[np.argsort(np.linalg.norm(V[F[ok]].mean(1) - c, axis=1) + .02 * (1 - fn[ok] @ n))]; best = None
    for ch in dict.fromkeys(chart[order].tolist()):
        out = []
        for v in tri: r = [(ac['NORMAL'][FG[f, i]] @ n, FG[f, i]) for f in fs[chart[fs] == ch] for i in range(3) if F[f, i] == v]; out.append(max(r)[1] if r else None)
        if None not in out and dense(tri, out) < 9: return [(x, x) for x in out]
    out = []
    for v in tri: out.append(max((ac['NORMAL'][FG[f, i]] @ n, FG[f, i]) for f in fs for i in range(3) if F[f, i] == v)[1])
    near = next((FG[f] for f in order if len(set(FG[f]) ) == 3), FG[order[0]]); d = np.linalg.norm(V[list(tri)][:, None] - V[F[order[0]]][None], axis=2); p = min(((0, 1, 2), (1, 2, 0), (2, 0, 1)), key=lambda q_: sum(d[i, q_[i]] for i in range(3))); LOST.append(1); return [(a, int(near[p[i]])) for i, a in enumerate(out)]      # over two charts: own places and normals, the texture of the nearest source face
LOST = []
def out_(T, axis):                                         # outward: away from the nearest point of the line (or point) axis
    r = []
    for t in T:
        p = V[list(t)]; n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(n) < 1e-10: continue
        r.append(tuple(t) if n @ (p.mean(0) - axis(p.mean(0))) > 0 else (t[0], t[2], t[1]))
    return r
line = lambda a, b: (lambda p: a + np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1) * (b - a))
def rings(R, tip=None, base=None):
    T = []
    for a, b in zip(R, R[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); T += [(a[i], a[j], b[j]), (a[i], b[j], b[i])]
    if tip is not None: T += [(R[-1][i], R[-1][(i + 1) % len(R[-1])], tip) for i in range(len(R[-1]))]
    if base is not None: T += [(R[0][i], R[0][(i + 1) % len(R[0])], base) for i in range(len(R[0]))]
    return T
def ball(u, n):
    p = V[u]; c = (p.min(0) + p.max(0)) / 2; pick = [int(p[:, 2].argmin()), int(p[:, 2].argmax()), int(p[:, 0].argmin()), int(p[:, 0].argmax()), int(p[:, 1].argmin()), int(p[:, 1].argmax())]
    while len(pick) < n: d = np.linalg.norm(p[:, None] - p[pick][None], axis=2).min(1); pick.append(int(d.argmax()))
    k = np.array(pick); return out_([tuple(u[k[t]]) for t in ConvexHull(p[k]).simplices], lambda x: c)
ids = []
for l in (1, 2, 3):
    T = []; cnt = {}; nl = 0; LOST.clear()
    for ci, (name, fs, u) in enumerate(comp):
        p = V[u]
        if name == 'Blade':
            R = [u[4 * i:4 * i + 4] for i in range(7)]; ax = line(V[u[28]], V[u[29]]); keep = {1: [0, 1, 4, 5, 6], 2: [0, 1, 4, 5], 3: [0, 1, 4]}[l]; t = out_(rings([R[i] for i in keep], u[29]), ax)
        elif name == 'Guard' and len(u) == 14:
            nl += 1; r0, r1, r2 = u[:4], u[4:8], u[8:12]; ax = line(V[u[12]], V[u[13]]); wide = abs(p[:, 0]).max() > .045; t = []      # sides 0, 1 = front with their own tip and base corner, sides 2, 3 = back: the caps lie on other charts
            for m, tr in ((1, (0, 1, 2)), (3, (2, 3, 0))):
                L, Rr = r1[tr[0]], r1[tr[2]]
                if l == 1: t += out_(rings([r0[list(tr)], r1[list(tr)]])[:4] + [(r1[tr[0]], r1[m], r2[m]), (r1[m], r1[tr[2]], r2[m])], ax)
                else: q_ = [(r0[m], L, r2[m]), (r0[m], r2[m], Rr)] if l == 2 or wide else [(L, r2[m], Rr)]; o = V[r1[m]] - V[u[12:14]].mean(0); t += [x if np.cross(V[x[1]] - V[x[0]], V[x[2]] - V[x[0]]) @ (V[r1[m]] - V[r1[4 - m]]) > 0 else (x[0], x[2], x[1]) for x in q_]
        elif name == 'Guard':
            knob = p[:, 2].max() < 0; t = ball(u, {1: 24 if knob else 12, 2: 12, 3: 6}[l])
        elif name == 'GuardStone':
            c = p.mean(0); s = np.sign(c[1]); yy = p[:, 1] * s; o = np.argsort(yy); print('stone', len(u), np.round(np.sort(yy) * 1000, 1)) if l == 1 and ci == 17 else None; r = [u[i:i + 7] for i in (0, 7, 14)]; top = u[21]
            t = {1: lambda: rings([r[0], r[1]], top), 2: lambda: [], 3: lambda: []}[l](); t = out_(t, lambda x: c - np.array([0, s * .02, 0]))
        else:
            R = [u[7 * i:7 * i + 7] for i in range(3)]; k = {1: range(7), 2: (0, 1, 3, 4, 6), 3: (0, 2, 5)}[l]; t = out_(rings([R[0][list(k)], R[2][list(k)]]), line(V[R[0]].mean(0), V[R[2]].mean(0)))
        T += [corners(x, fs) for x in t]; cnt[name] = cnt.get(name, 0) + len(t)
    f = np.array(T).reshape(-1, 2); u, ix = np.unique(f, axis=0, return_inverse=True); ix = ix.ravel(); at = {k: g.add(ac[k][u[:, int(k == 'TEXCOORD_0')]], g.d['accessors'][i]['type'], g.d['accessors'][i]['componentType'], k == 'POSITION') for k, i in pr['attributes'].items()}
    new = copy.deepcopy({k: v for k, v in pr.items() if k not in ('attributes', 'indices')}); new.update(attributes=at, indices=g.add(ix.reshape(-1, 1), 'SCALAR', 5123)); ids.append(len(g.d['meshes'])); g.d['meshes'].append(dict(name=m0['name'].replace('_LOD0', f'_LOD{l}'), primitives=[new])); v = ac['POSITION'][u[:, 0]]
    print(f'LOD{l}', len(f) // 3, cnt, 'over two charts', len(LOST),  'box mm', (v.min(0) * 1000).round(1), (v.max(0) * 1000).round(1))
v = ac['POSITION']; print('LOD0', len(F), 'box mm', (v.min(0) * 1000).round(1), (v.max(0) * 1000).round(1)); m0.setdefault('extras', {})['openyamm_lods'] = ids; g.write(sys.argv[2]); print('WROTE', sys.argv[2])
