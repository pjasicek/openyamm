"""gridparts.py: dress, its lining and the cuffs of LOD2 and LOD3 built from their own grids instead of collapsed (a collapse of 26 pleats left folds cutting through each other), and the place of every far triangle
on those grids and on the mantle's, for transfer_own.py. Every corner is a vertex of LOD0 (rig point -> vertex of the primitive), so weights and poses stay exact.
Grids: Skirt 13 rows x 67 columns (closed), SkirtIn = its rows 6 to 12 and one point of the ceiling, Cuff 5 x 12 (closed), Mantle 10 x 33 outside, then the same inside."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / 'work/frozen/geo_Body.npz'); PN = [str(x) for x in g['parts']]; S = {n: int(g['start'][i]) for i, n in enumerate(PN)}; GR, GC, SR, SC = (int(x) for x in g['grid'])
NP_ = 26; _r = np.random.default_rng(11); PW = np.cumsum(_r.uniform(.80, 1.22, NP_)); PW = np.r_[0, PW] / PW[-1]      # the pleats as in garments.py
SHAPE = {'Skirt': (SR, SC, True), 'SkirtIn': (7, SC, True), 'Cuff.L': (5, 12, True), 'Cuff.R': (5, 12, True), 'Mantle.L': (GR, GC, False), 'Mantle.R': (GR, GC, False), 'Mantle.L|in': (GR, GC, False), 'Mantle.R|in': (GR, GC, False)}
IDS = {n: i for i, n in enumerate(SHAPE)}
def place():
    """rig point -> (grid number or -1, row, column)"""
    o = np.full((len(g['v']), 3), -1)
    for n, (r, c, _) in SHAPE.items(): s = S[n.split('|')[0]] + (r * c if '|in' in n else 0); k = np.arange(r * c); o[s + k] = np.c_[np.full(r * c, IDS[n]), k // c, k % c]
    return o
PL = place()
def corners(ri):
    """rig points of triangles (n,3) -> grid number per triangle (-1: not on one grid), (n,3,2) row and column, unwrapped across the seam"""
    a = PL[ri]; k = np.where((a[:, 0, 0] == a[:, 1, 0]) & (a[:, 1, 0] == a[:, 2, 0]), a[:, 0, 0], -1); rc = a[..., 1:].astype(float)
    for n, (r, c, w) in SHAPE.items():
        if w: m = k == IDS[n]; x = rc[m][..., 1]; x[x < x.max(1, keepdims=True) - c / 2] += c; rc[m, :, 1] = x
    return k, rc
def crests(step):
    u = np.load(P / 'work/skirt_grid.npz')['u']; return np.array(sorted({int(np.argmin(np.abs((u - x + .5) % 1 - .5))) for x in PW[:-1]}))[::step]
LEVEL = {'LOD2': dict(cols=crests(1), rows=[0, 3, 5, 7, 9, 10, 12], inner=7, cuff=np.arange(12)), 'LOD3': dict(cols=crests(2), rows=[0, 4, 7, 10, 12], inner=7, cuff=np.arange(0, 12, 2), mantle=([0, 2, 5, 7, 9], [0, 4, 8, 12, 16, 20, 24, 28, 32]))}
def build(k, F0, V, N):
    """triangles (0, a, b, c, origin triangle) of dress, lining and cuffs. F0: triangles of LOD0's body primitive, same order as the frozen faces; V, N its vertices."""
    L = LEVEL[k]; ri = q['ri']; at = {}; [at.setdefault(int(r), set()).add(int(v)) for r, v in zip(ri.ravel(), F0.ravel())]; at = {r: np.array(sorted(v)) for r, v in at.items()}; T = []; gk, _ = corners(ri); cen = V[F0].mean(1)
    def tri(n, a, b, c, out):
        """rig points a, b, c, turned so that the triangle looks along out"""
        p = [V[at[x][0]] for x in (a, b, c)]; m = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(m) < 1e-10: return
        if m @ out < 0: b, c, m = c, b, -m
        vs = [at[x][np.argmax(N[at[x]] @ m)] for x in (a, b, c)]; f = np.flatnonzero(gk == IDS[n]); T.append([0, *vs, f[np.argmin(((cen[f] - V[vs].mean(0)) ** 2).sum(1))]])
    def rim(n, t, out):
        p = [V[at[x][0]] for x in t]; m = np.cross(p[1] - p[0], p[2] - p[0]); a, b, c = t
        if np.linalg.norm(m) < 1e-10: return
        if m @ out < 0: b, c, m = c, b, -m
        T.append([0, *(at[x][np.argmax(N[at[x]] @ m)] for x in (a, b, c)), RF[n][np.argmin(((cen[RF[n]] - V[[at[x][0] for x in (a, b, c)]].mean(0)) ** 2).sum(1))]])
    RF = {n: np.flatnonzero((q['part'] == PN.index(n)) & (gk < 0)) for n in ('Mantle.L', 'Mantle.R')}
    def ring(n, rows, cols, base, sign, axis=None):
        C = SHAPE[n][1]
        for r0, r1 in zip(rows[:-1], rows[1:]):
            for c0, c1 in zip(cols, np.roll(cols, -1)):
                a, b, c, d = (base + r * C + x for r, x in ((r0, c0), (r0, c1), (r1, c1), (r1, c0))); pts = np.array([V[at[x][0]] for x in (a, b, c, d)]); mid = pts.mean(0)
                if axis is None: out = np.array([mid[0], 0, mid[2] - CZ])
                else: out = mid - axis[0]; out = out - axis[1] * (out @ axis[1]); out = out if r0 not in (0, 3) else axis[1] * (-1 if r0 == 0 else 1)      # rolled edges look along the arm
                cut = np.linalg.norm(pts[0] - pts[2]) > np.linalg.norm(pts[1] - pts[3])      # the shorter diagonal
                for t in (((a, b, d), (b, c, d)) if cut else ((a, b, c), (a, c, d))): tri(n, *t, out * sign)
    CZ = V[[at[S['Skirt'] + 6 * SC + c][0] for c in range(SC)]][:, 2].mean(); cols = L['cols']; ring('Skirt', L['rows'], cols, S['Skirt'], 1); inn = [r - 6 for r in L['rows'] if r >= L['inner']]; ring('SkirtIn', inn, cols, S['SkirtIn'], -1)
    top = S['SkirtIn'] + 7 * SC      # the dark ceiling
    if top in at:
        for c0, c1 in zip(cols, np.roll(cols, -1)): tri('SkirtIn', S['SkirtIn'] + inn[0] * SC + c0, S['SkirtIn'] + inn[0] * SC + c1, top, np.array([0, -1., 0]))
    for s in 'LR':
        n = 'Cuff.' + s; b = S[n]; mids = np.array([np.mean([V[at[b + r * 12 + c][0]] for c in range(12)], 0) for r in (1, 3)]); d = mids[1] - mids[0]; d /= np.linalg.norm(d); ring(n, [0, 1, 3, 4], L['cuff'], b, 1, (mids[0], d))
    if 'mantle' in L:      # outside, lining and rim from the same columns and rows: they cannot cross
        rows, mc = L['mantle']; n = GR * GC
        for s in 'LR':
            b = S['Mantle.' + s]; X = lambda i: V[at[i][0]]; pt = np.array([[X(b + r * GC + c) for c in range(GC)] for r in range(GR)]); iv = np.array([[X(b + n + r * GC + c) for c in range(GC)] for r in range(GR)]); off = (pt - iv)
            for r0, r1 in zip(rows[:-1], rows[1:]):
                for c0, c1 in zip(mc[:-1], mc[1:]):
                    q4 = [r0 * GC + c0, r0 * GC + c1, r1 * GC + c1, r1 * GC + c0]; o = off[r0:r1 + 1, c0:c1 + 1].mean((0, 1)); cut = np.linalg.norm(pt[r0, c0] - pt[r1, c1]) > np.linalg.norm(pt[r0, c1] - pt[r1, c0])
                    for t in (((0, 1, 3), (1, 2, 3)) if cut else ((0, 1, 2), (0, 2, 3))): tri('Mantle.' + s, *(b + q4[i] for i in t), o); tri('Mantle.' + s + '|in', *(b + n + q4[i] for i in t), -o)
            path = [(r, 0) for r in rows] + [(GR - 1, c) for c in mc[1:]] + [(r, GC - 1) for r in rows[-2::-1]]; ctr = pt[rows[-2], GC // 2]
            for (r0, c0), (r1, c1) in zip(path[:-1], path[1:]):
                i, j = b + r0 * GC + c0, b + r1 * GC + c1; m = (X(i) + X(j)) / 2; r_, c_ = (r0 + r1) // 2, (c0 + c1) // 2; inside = pt[r_ if c0 == c1 else GR - 3, (2 if c0 == 0 else GC - 3) if c0 == c1 else c_]; e = m - inside
                rim('Mantle.' + s, (i, i + n, j + n), e); rim('Mantle.' + s, (i, j + n, j), e)
    if 'front' in L:      # the front cloth from its own rows and columns (garments.py): outline, three hems and the point stay exact; the back is the turned copy on the same points
        ID = np.load(P / 'work/front_grid.npz')['ids']; b = S['Front']; ff = np.flatnonzero(q['part'] == PN.index('Front')); fn = np.cross(V[F0[ff, 1]] - V[F0[ff, 0]], V[F0[ff, 2]] - V[F0[ff, 0]])[:, 2]
        def add(t, z):
            p = [V[at[x][0]] for x in t]; m = np.cross(p[1] - p[0], p[2] - p[0]); a_, b_, c_ = t if m[2] * z > 0 else (t[0], t[2], t[1]); m = m * np.sign(m[2] * z); o = ff[np.sign(fn) == z]; T.append([0, *(at[x][np.argmax(N[at[x]] @ m)] for x in (a_, b_, c_)), o[np.argmin(((cen[o] - np.mean(p, 0)) ** 2).sum(1))]])
        for (r0, a), (r1, c) in L['front']:
            i = j = 0; X = lambda r, k: b + int(ID[r, k])
            while i < len(a) - 1 or j < len(c) - 1:      # the two lines are joined from left to right, always the nearer next point
                if j == len(c) - 1 or (i < len(a) - 1 and (a[i + 1] - a[0]) / max(a[-1] - a[0], 1) <= (c[j + 1] - c[0]) / max(c[-1] - c[0], 1)): t = (X(r0, a[i]), X(r0, a[i + 1]), X(r1, c[j])); i += 1
                else: t = (X(r0, a[i]), X(r1, c[j]), X(r1, c[j + 1])); j += 1
                add(t, 1); add(t, -1)
    return np.array(T)
