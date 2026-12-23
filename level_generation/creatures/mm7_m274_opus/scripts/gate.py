"""Real-mesh tests on every frame of every clip: gate.py [clip ...]. Staff, hands, bells, legs, cape, beard, floor; wrist bend and one-frame turns.
Depths in mm with the worst frame. No Blender."""
import sys; import numpy as np; import fast; from pose import Fig
G = Fig(); base = np.array([p.split('.')[0] for p in G.fp]); L = np.char.find(G.fp.astype(str), '.L') >= 0; vb = np.array([p.split('.')[0] for p in G.vp]); vL = np.char.find(G.vp.astype(str), '.L') >= 0; V = G.V; W = G.W; ix = G.ix
arm = {s: W[:, [ix[x] for x in G.N if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'Sleeve{s}', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}; fa = {s: arm[s][G.F].min(1) > .55 for s in 'LR'}; anyarm = (arm['L'] + arm['R'])[G.F].max(1) > .15
def F(*n, m=None): k = np.isin(base, n); return G.F[k if m is None else k & m]
torso = np.isin(base, ('Top',)) & ~anyarm; BODY = np.isin(base, ('Skin', 'Hair', 'Beard', 'Braid', 'Tassel', 'Ring', 'Mantle', 'Mantle_rim', 'Roll', 'Collar', 'Collar_rim', 'Belt', 'Medal', 'Skirt', 'Shoe')) | torso
y = np.linspace(-1.17, .74, 128); ST = np.c_[0 * y, y, 0 * y]; a = np.linspace(0, 2 * np.pi, 16, endpoint=False); ring = np.c_[0 * a, .885 + .125 * np.cos(a), .125 * np.sin(a)]; rad = np.r_[np.full(len(y), .0150), np.full(16, .001)]; ST = np.r_[ST, ring]
ed = {n: fast.edges(G.F[np.isin(base, n)]) for n in (('Hand',),)}
nr = fast.vnormals(V, G.F); BV = np.flatnonzero(np.isin(vb, ('Beard', 'Tassel', 'Ring', 'Braid')) & (V[:, 2] < 1.55) & (nr[:, 1] < -.45)); SV = np.flatnonzero(vb == 'Skirt'); ROW = np.unique((V[SV][:, 2] / .06).round().astype(int), return_inverse=True)[1]; SKF, CPF = G.F[base == 'Skirt'], G.F[base == 'CapeIn']
TU = np.flatnonzero((vb == 'Top') & (V[:, 2] > 1.42) & (np.abs(V[:, 0]) < .30)); MNF = G.F[(base == 'Mantle') & (np.cross(V[G.F[:, 1]] - V[G.F[:, 0]], V[G.F[:, 2]] - V[G.F[:, 0]])[:, 2] > 0)]
LEG = [(q, np.flatnonzero(np.isin(vb, ('Leg', 'Shoe', 'Shoe_sole')) & (vL == (q == 'L')) & ((V[:, 2] > lo) & (V[:, 2] <= hi))), ix[f'B_{q}_{a_}'], ix[f'B_{q}_{b_}']) for q in 'LR' for a_, b_, lo, hi in (('Thigh', 'Calf', .47, 9), ('Calf', 'Foot', .12, .47), ('Foot', 'Toe0', -1, .12))]
def border(f):
    """Faces that touch an open border of the tested surface: there inside and outside are not defined."""
    u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
OPEN = {}; BC = np.isin(base, ('Beard',)) * False | torso | np.isin(base, ('Mantle', 'Belt', 'Medal')); BO = border(G.F[BC])
fN = np.cross(V[G.F[:, 1]] - V[G.F[:, 0]], V[G.F[:, 2]] - V[G.F[:, 0]]); CHF = G.F[BC & (fN[:, 1] < 0)]
def who(h, f): return '' if h < 0 else str(f[h])
def test(P, r, X, m):
    f = G.F[m]; d, h = fast.nearest(P, X, f, .06); op = OPEN.setdefault(m.tobytes(), border(f)); e = np.where((h >= 0) & ~op[np.maximum(h, 0)], r - d, -1); i = int(e.argmax()); return float(e[i]) * 1000, (str(G.fp[m][h[i]]) if h[i] >= 0 else ''), int((e > 0).sum())
for c in sys.argv[1:] or G.names:
    if c == 'Dead': continue
    out = {}
    def rep(k, f, mm, w='', lim=1.0):
        if mm > lim: out.setdefault(k, []).append((mm, f, w))
    for f in range(G.n(c)):
        X, S = G.mesh(c, f); j = ix['Staff']; R, p = G.c[c + '|R'][f, j], G.c[c + '|p'][f, j]; P = ST @ R.T + p
        d, w, n = test(P, rad, X, BODY); rep('staff in body', f, d, w); d, w, n = test(P, rad, X, fa['R'] & np.isin(base, ('Top', 'Hand'))); rep('staff in free arm', f, d, w); d, w, n = test(P, rad, X, np.isin(base, ('Cape',))); q = fast.nearest(P, X, G.F[np.isin(base, ('Cape', 'CapeIn'))], .05); m = (np.abs(q[0]) < rad) & (q[1] >= 0); rep('staff touches cape', f, float(m.sum()), '', 0)
        Y = X[TU]; k = len(Y); Q = Y * [.55, 1, 1] + X[TU].mean(0) * [.45, 0, 0] - [0, 0, .12]; fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, MNF); d_, h_ = fast.nearest(Y[fl], X, MNF, .1) if fl.any() else (np.zeros(1), 0); rep('shoulder through the mantle', f, float(np.abs(d_).max() * 1000) * bool(fl.any()), int(fl.sum()), 3)
        far = np.r_[np.abs(y) > .13, np.ones(16, bool)]; d, w, n = test(P[far], rad[far], X, fa['L'] & np.isin(base, ('Top',))); rep('staff in own bell', f, d, w)
        for s, hv in (('L', (vb == 'Hand') & vL), ('R', (vb == 'Hand') & ~vL)):
            hv &= arm[s] > .9; wr = G.c[c + '|p'][f, ix[f'B_{s}_Hand']]; hv = np.flatnonzero(hv); hv = hv[W[hv][:, [ix[x] for x in G.N if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) > .6]; d, w, n = test(X[hv], 0, X, BODY); rep('hand ' + s, f, d, w)
            sv = np.flatnonzero((vb == 'Top') & (arm[s] > .97)); d, w, n = test(X[sv], 0, X, BODY); rep('sleeve ' + s, f, d, w, 4)
        # legs: the line from a point of the leg to its bone must not cross the robe; robe: the line to the middle of its ring must not cross the cape
        for q, lvq, a0, a1 in LEG: A, B = G.c[c + '|p'][f, a0], G.c[c + '|p'][f, a1]; Y = X[lvq]; t = np.clip((Y - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); Q = A + t[:, None] * (B - A); k = len(Y); E = np.c_[np.arange(k), np.arange(k) + k]; YQ = np.vstack([Y, Q]); fl = fast.pierce(YQ, E, X, SKF); dd, h = fast.nearest(Y[fl], X, SKF, .25) if fl.any() else (np.zeros(1), 0); rep('leg through the robe', f, float(np.abs(dd).max() * 1000) * bool(fl.any()), q, 3); fl = fast.pierce(YQ, E, X, CPF); rep('leg through the cape', f, float(fl.sum()), q, 0)
        Y = X[SV]; k = len(Y); Q = np.array([Y[ROW == r].mean(0) for r in range(ROW.max() + 1)])[ROW]; fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, CPF); dd, h = fast.nearest(Y[fl], X, CPF, .25) if fl.any() else (np.zeros(1), 0); rep('robe through the cape', f, float(np.abs(dd).max() * 1000) * bool(fl.any()), int(fl.sum()), 3)
        d, h = fast.nearest(X[BV], X, G.F[BC], .08); m = (h >= 0) & ~BO[np.maximum(h, 0)]; fw = (G.c[c + '|R'][f, ix['B_Spine2']] @ G.B[ix['B_Spine2']].T) @ np.array([0, -1., 0]); Y = X[BV]; k = len(Y); fl = fast.pierce(np.vstack([Y, Y + fw * .10]), np.c_[np.arange(k), np.arange(k) + k], X, CHF); rep('beard buried in the chest, points', f, float(fl.sum()), str(G.vp[BV[fl]][:1]) if fl.any() else '', 0)
        for n in ('Cape', 'Skirt', 'Shoe', 'Top', 'Hand', 'Mantle', 'Collar', 'Hair', 'Beard'): rep('floor ' + n, f, float(-X[vb == n][:, 2].min() * 1000), '', 5)
        rep('floor staff', f, float(-S[:, 2].min() * 1000), '', 4)
    Rm = G.c[c + '|R']; q = {}
    for s in 'LR':
        a_, b_ = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; rel = Rm[:, a_].transpose(0, 2, 1) @ Rm[:, b_]; bx = np.degrees(np.arccos(np.clip(rel[:, 0, 0], -1, 1))); st = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))).max() if len(M) > 1 else 0; q[s] = (round(float(bx.max())), round(float(st(rel))), round(float(st(Rm[:, b_]))))
    print(f'== {c} ({G.n(c)} frames) wrist L bend {q["L"][0]}, turn/frame in the arm {q["L"][1]}, in space {q["L"][2]} | R {q["R"]}')
    for k, v in out.items(): w = max(v); print(f'   {k}: {len(v)} frames, worst {w[0]:.0f} at f{w[1]} {w[2]}, frames {v[0][1]}..{v[-1][1]}')
