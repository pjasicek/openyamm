"""staff_far.py <staff.glb> <out.glb>: lighter LOD1 to LOD3 of the staff, LOD0 and all else as it is. The staff is turned work on a regular grid, so a far level is a choice of LOD0's own rows and sides per piece (SPEC), never a collapse:
a collapse tore the narrow rings open or dropped shaft and blade. Every piece keeps its length and its width; a ring with five sides is drawn 6 % wider, else the shaft shows through. UVs and normals: of the corners LOD0 has at a place, those that lie together on the texture."""
import sys; from collections import defaultdict; from PIL import Image, ImageDraw; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb; sys.path[:0] = [str(Path(__file__).resolve().parents[3] / 'lod_repair_claude/scripts'), str(Path(__file__).resolve().parents[5] / 'tools')]
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
W = Path(__file__).resolve().parents[2] / 'work'; z = np.load(W / 'staff_corners.npz'); X, N, U, F, part = z['X'], z['N'], z['U'], z['F'], z['part']; u, pl = np.unique(X.round(5), axis=0, return_inverse=True); pl = pl.ravel(); G = pl[F]; n, c = cc(sp.coo_matrix((np.ones(len(G) * 2), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), shape=(len(u),) * 2), directed=False)
pt = np.zeros(len(u), int); pt[G.ravel()] = np.repeat(part, 3); at = defaultdict(list); [at[p].append(i) for i, p in enumerate(pl)]
# rows from bottom to top (blade, turned metal, shaft) or from the tip inwards (hooks); 'a', 'b' = the closing point below or above; second value: every how many-th side, or the sides themselves
SPEC = {1: dict(foot=(('a', 0, 2, 8), 1), crown=((1, 8, 11), 1), grip=((1, 6, 7), 1), ring=((1, 2), 1), shaft=((0, 1, 2, 3, 4), 1), blade=((0, 2, 3, 4, 5, 6, 'b'), 1), gem=(('a', 1, 3, 'b'), 1), hook=(('a', 2, 4), 1)),
        2: dict(foot=(('a', 0, 2, 8), 2), crown=((1, 4, 8, 11), 2), grip=((1, 3, 6), 2), ring=((1, 2), 2), shaft=((0, 1, 2, 4), 2), blade=((0, 2, 3, 5, 'b'), 1), gem=(('a', 2, 'b'), 1), hook=(('a', 2, 4), 1)),
        3: dict(foot=(('a', 0, 2, 8), 2), crown=((1, 8, 11), 2), grip=((1, 6), 2), ring=((1, 2), 2), shaft=((0, 1, 2, 4), 2), blade=((0, 3, 'b'), 1), gem=(('a', 2, 'b'), 1), hook=(('a', 2, 4), 1))}
def rows(i):
    ps = np.flatnonzero(c == i); q = u[ps]; kind = pt[ps][0]; hook = kind == 0 and abs(q[:, 0].mean()) > .02
    if hook: o = np.argsort(-np.abs(q[:, 0])); r = [ps[o[k:k + 4]] for k in range(0, 20, 4)]; name = 'hook'
    else: ys = sorted({round(float(y), 3) for y in q[:, 1]}); r = [ps[np.abs(q[:, 1] - y) < .0006] for y in ys]; name = {1: 'shaft', 2: 'gem', 3: 'blade'}.get(kind) or {10: 'foot', 12: 'crown', 8: 'grip', 4: 'ring'}[len(r)]
    out = []; mid = {}
    for k, p in enumerate(r):
        x = u[p]; m = x.mean(0) if hook else np.array([0, x[0, 1], 0]); d = x - m
        if hook: a = np.arctan2(d[:, 2], d @ np.array([.35 * np.sign(m[0]), -1, 0]) * -1)
        else: a = np.arctan2(d[:, 2], d[:, 0])
        s = np.ones(len(p), bool) if hook or name == 'blade' else np.hypot(d[:, 0], d[:, 2]) > 1e-4; out.append(p[s][np.argsort(a[s])]); mid[k] = p[~s]
    return name, out, mid
uk = np.unique(np.c_[pl, U.round(5)], axis=0, return_inverse=True)[1].ravel(); e = defaultdict(list); [e[tuple(sorted((uk[t[i]], uk[t[i - 1]])))].append(k) for k, t in enumerate(F) for i in range(3)]; pr_ = np.array([(q[0], b) for q in e.values() for b in q[1:]]); chart = cc(sp.coo_matrix((np.ones(len(pr_)), pr_.T), shape=(len(F),) * 2), directed=False)[1]
of = {h: np.unique(F[chart == h]) for h in range(chart.max() + 1)}; owner = {h: c[pl[i[0]]] for h, i in of.items()}; CN = {h: np.cross(X[F[chart == h]][:, 1] - X[F[chart == h]][:, 0], X[F[chart == h]][:, 2] - X[F[chart == h]][:, 0]) for h in of}
UI = U.copy()      # corners drawn 2.5 texels into their chart, else the neighbour's gold shows as a line on the shaft
for h, i in of.items(): m = (U[i].min(0) + U[i].max(0)) / 2; UI[i] += np.clip(m - U[i], -2.5 / 512, 2.5 / 512)
im = Image.new('I', (1024, 1024), -1); dr = ImageDraw.Draw(im); [dr.polygon([tuple(x) for x in U[t] % 1 * 1024], fill=int(h), outline=int(h)) for t, h in zip(F, chart)]; MAP = np.asarray(im); BA = np.array([(i, j, 12 - i - j) for i in range(1, 12) for j in range(1, 12 - i)]) / 12
def out(w, h): q = (BA @ UI[w] % 1 * 1024).astype(int); return (MAP[q[:, 1], q[:, 0]] != h).mean()      # share of the face that lies beside its chart
def corners(t):
    """one chart for the whole face: each place takes that chart's corner there, or its nearest one; the normal comes from the place itself. -> (place, corner of the UV, corner of the normal) x 3"""
    x = u[list(t)]; fn = np.cross(x[1] - x[0], x[2] - x[0]); l = np.linalg.norm(fn)
    if l < 1e-9: return None
    fn /= l; best = None
    for h, i in of.items():
        if owner[h] != c[t[0]]: continue
        d = np.linalg.norm(X[i][None] - x[:, None], axis=2) + .002 * (1 - N[i] @ fn); k = d.argmin(1); a = CN[h].sum(0); q = d.min(1).sum() + .02 * (1 - a @ fn / max(np.linalg.norm(CN[h], axis=1).sum(), 1e-12)); w = i[k]; ar = abs(np.linalg.det(np.array([U[w[1]] - U[w[0]], U[w[2]] - U[w[0]]]))); q += .03 * (ar < 1e-7) + .3 * out(w, h)
        if best is None or q < best[0]: best = (q, w)
    if pt[t[0]] == 1 and out(best[1], chart[np.isin(F, best[1]).any(1)][0]) > .02:      # the shaft's chart is folded: a side that leaves it shows the picture of the nearest side that does not
        h = chart[np.isin(F, best[1]).any(1)][0]; i = of[h]; ps = np.flatnonzero(pt == 1); alt = []
        for s in (1, -1, 2, -2, 3, -3, 4, -4):
            co, si = np.cos(np.radians(40 * s)), np.sin(np.radians(40 * s)); y = x @ np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]); d = np.linalg.norm(X[i][None] - y[:, None], axis=2); w = i[d.argmin(1)]; alt.append((out(w, h) > .02, d.min(1).max() > .003, abs(s), out(w, h), w))
        best = (0, min(alt, key=lambda a: a[:4])[4])
    return [(int(p), int(w), int(max(at[p], key=lambda i: N[i] @ fn))) for p, w in zip(t, best[1])]
def shaft(r, rr, step):
    """The shaft: each side of a far level shows the picture of ONE side of LOD0, stretched to its width. Long faces over the folded chart showed dark streaks."""
    out_ = []; own = {}
    for t in F: own.setdefault(frozenset(int(p) for p in pl[t]), t)
    def quad(k, s):      # LOD0's corners at row k and k + 1, side s: {(row, end): corner}
        A, B = r[k], r[k + 1]; n9 = len(A); w = {A[s]: (0, 0), A[(s + 1) % n9]: (0, 1), B[s]: (1, 0), B[(s + 1) % n9]: (1, 1)}; q = {}
        for f in F:
            if set(pl[f]) <= set(w): q.update({w[pl[i]]: i for i in f})
        return q
    for a_, b_ in zip(rr, rr[1:]):
        n9 = len(r[0]); ids = list(range(0, n9, step))
        for j, s in enumerate(ids):
            e = ids[(j + 1) % len(ids)]; lo, hi = quad(a_, s), quad(b_ - 1, s); c4 = {(0, 0): (r[a_][s], lo[0, 0]), (0, 1): (r[a_][e], lo[0, 1]), (1, 0): (r[b_][s], hi[1, 0]), (1, 1): (r[b_][e], hi[1, 1])}
            for t in (((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))):
                x = np.array([u[c4[q][0]] for q in t]); fn = np.cross(x[1] - x[0], x[2] - x[0]); g = x.mean(0); t = t if fn @ [g[0], 0, g[2]] > 0 else (t[0], t[2], t[1]); fn = fn if fn @ [g[0], 0, g[2]] > 0 else -fn; out_.append([(int(c4[q][0]), int(c4[q][1]), int(max(at[c4[q][0]], key=lambda i: N[i] @ fn))) for q in t])
    return out_
def level(k):
    T = []; wide = {}; cnt = defaultdict(int)
    for i in range(n):
        name, r, mid = rows(i); rr, side = SPEC[k][name]; L = []
        for x in rr:
            if x == 'a': L.append(mid[0][:1] if len(mid[0]) else r[0][:1])
            elif x == 'b': L.append(mid[len(r) - 1][:1] if len(mid[len(r) - 1]) else (r[-1] if name == 'blade' else r[-1][:1]))
            else: L.append(r[x][list(side)] if isinstance(side, tuple) else r[x][::side])
        if side == 2 and name != 'shaft': [wide.update({int(p): 1.06 for p in l}) for l in L if len(l) > 1]
        if name == 'shaft': T += shaft(r, rr, side); cnt[name] = len(shaft(r, rr, side)); continue
        m = u[np.concatenate(L)].mean(0) if name != 'hook' else None; f = []
        for A, B in zip(L, L[1:]):
            s = max(len(A), len(B))
            for j in range(s):
                if name == 'blade' and rr[-1] == 'b' and B is L[-1]: f.append((A[j], B[0], A[(j + 1) % 4])); continue      # LOD0's tip has four points, a far level one: else a crack
                a0, a1, b0, b1 = A[j % len(A)], A[(j + 1) % len(A)], B[j % len(B)], B[(j + 1) % len(B)]; f += [t for t in ((a0, b0, b1), (a0, b1, a1)) if len(set(t)) == 3]
        for t in f:      # outwards: away from the axis of its own two rows
            x = u[list(t)]; fn = np.cross(x[1] - x[0], x[2] - x[0]); g = x.mean(0); q = min(zip(L, L[1:]), key=lambda ab: 0 if set(t) <= set(ab[0]) | set(ab[1]) else 1); ax = u[np.concatenate(q)].mean(0) if name in ('hook', 'gem') or 'x' == name else np.array([0, g[1], 0]); d = g - ax
            if name in ('foot', 'gem') and np.hypot(*d[[0, 2]]) < 1e-3: d = np.array([0, d[1] or -1, 0])
            if name == 'foot' and np.ptp(x[:, 1]) < 1e-4: d = np.array([0, -1., 0])
            t = t if fn @ d > 0 else (t[0], t[2], t[1]); o = corners(t)
            if o: T.append(o); cnt[name] += 1
    print(f'LOD{k}', len(T), dict(cnt)); return np.array(T), wide
if __name__ == '__main__':
    g = Glb(sys.argv[1]); M = g.d['meshes']; g0 = M[0]['primitives'][0]['attributes']; assert np.abs(g.acc(g0['POSITION'])[:len(g.acc(g0['POSITION']))] - X[np.unique(F)]).max() < 1e-6
    for k in (1, 2, 3):
        T, wide = level(k); q, ix = np.unique(T.reshape(-1, 3), axis=0, return_inverse=True); x = u[q[:, 0]].copy(); f = np.array([wide.get(int(i), 1.) for i in q[:, 0]]); x[:, [0, 2]] *= f[:, None]; p = next(m for m in M if m['name'] == f'Staff_LOD{k}')['primitives'][0]; p['attributes'] = dict(POSITION=g.add(x, 'VEC3', mm=True), NORMAL=g.add(N[q[:, 2]], 'VEC3'), TEXCOORD_0=g.add(UI[q[:, 1]], 'VEC2')); p['indices'] = g.add(ix.reshape(-1, 1), 'SCALAR', 5123)
    from splice_lods import compact; from build_actor_lods import write_glb
    B = compact(g.d, bytearray(g.B)); write_glb(Path(sys.argv[2]), g.d, bytes(B)); print('WROTE', sys.argv[2])
