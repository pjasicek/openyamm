"""Real-mesh tests on every frame of every clip: gate.py [clip ...]. Hands, sleeves, legs, coat, cape, collar, floor; wrist bend, one-frame turns, edge stretch.
Depths in mm with the worst frame. No Blender."""
import sys; import numpy as np; import fast; from pose import Fig
G = Fig(); base = np.array([p.split('.')[0] for p in G.fp]); L = np.char.find(G.fp.astype(str), '.L') >= 0; vb = np.array([p.split('.')[0] for p in G.vp]); vL = np.char.find(G.vp.astype(str), '.L') >= 0; V = G.V; W = G.W; ix = G.ix
arm = {s: W[:, [ix[x] for x in G.N if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}; fa = {s: arm[s][G.F].min(1) > .55 for s in 'LR'}; anyarm = (arm['L'] + arm['R'])[G.F].max(1) > .15
torso = np.isin(base, ('Top',)) & ~anyarm; HARD = np.isin(base, ('Skin', 'Hair', 'Collar', 'Collar_rim', 'Belt', 'Buckle', 'Skirt', 'Shoe', 'Neck_rim')) | torso; BACK = np.isin(base, ('Top', 'Skirt', 'Belt')); CPO, CPI, SKF = G.F[base == 'Cape'], G.F[base == 'CapeIn'], G.F[base == 'Skirt']
FING = {s: [ix[x] for x in G.N if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))] for s in 'LR'}; HV = {s: np.flatnonzero(np.isin(vb, ('Hand', 'Nails')) & (W[:, FING[s]].sum(1) > .6)) for s in 'LR'}; AV = {s: np.flatnonzero((vb == 'Top') & (arm[s] > .97)) for s in 'LR'}
ARME = {s: fast.edges(G.F[fa[s] & np.isin(base, ('Top', 'Hand', 'Cuff', 'Nails'))]) for s in 'LR'}; SV = np.flatnonzero(vb == 'Skirt'); ROW = np.unique((V[SV][:, 2] / .06).round().astype(int), return_inverse=True)[1]; ci = [ix[x] for x in G.N if x.startswith('Cape')]; CV = np.flatnonzero(np.isin(vb, ('Cape', 'CapeIn')) & (W[:, ci].sum(1) > .5))
LEG = [(q, np.flatnonzero(np.isin(vb, ('Leg', 'Shoe', 'Shoe_sole')) & (vL == (q == 'L')) & ((V[:, 2] > lo) & (V[:, 2] <= hi))), ix[f'B_{q}_{a_}'], ix[f'B_{q}_{b_}']) for q in 'LR' for a_, b_, lo, hi in (('Thigh', 'Calf', .47, 9), ('Calf', 'Foot', .12, .47), ('Foot', 'Toe0', -1, .12))]
FL = {n: np.flatnonzero(np.char.startswith(vb.astype(str), n)) for n in ('Cape', 'Skirt', 'Shoe', 'Top', 'Hand', 'Collar', 'Hair', 'Skin', 'Belt')}; ED = fast.edges(G.F); EL = np.linalg.norm(V[ED[:, 0]] - V[ED[:, 1]], axis=1); ek = EL > .012; ED, EL = ED[ek], EL[ek]; eb = vb[ED[:, 0]]; COL = fast.edges(G.F[np.isin(base, ('Collar', 'Collar_rim'))]); HEAD = G.F[np.isin(base, ('Skin', 'Hair')) & (V[G.F][:, :, 2].min(1) > 1.42)]
def border(f):
    """Faces that touch an open border of the tested surface: there inside and outside are not defined."""
    u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
OPEN = {}
def test(P, X, m):
    f = G.F[m]; d, h = fast.nearest(P, X, f, .06); op = OPEN.setdefault(m.tobytes(), border(f)); e = np.where((h >= 0) & ~op[np.maximum(h, 0)], -d, -1); i = int(e.argmax()); return float(e[i]) * 1000, (str(G.fp[m][h[i]]) if h[i] >= 0 else '')
TOPF = G.F[base == 'Top']; TBO = border(TOPF); UND = np.flatnonzero(np.isin(vb, ('Shirt', 'Shirt_rim'))); ONT = np.flatnonzero(np.isin(vb, ('Front', 'Band')))
def side(v, X): d, h = fast.nearest(X[v], X, TOPF, .05); return np.where((h >= 0) & ~TBO[np.maximum(h, 0)], d, np.nan)
D0 = side(UND, V), side(ONT, V)
def out_of(Y, Q, X, F): k = len(Y); fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, F); return (float(np.abs(fast.nearest(Y[fl], X, F, .25)[0]).max() * 1000), int(fl.sum())) if fl.any() else (0., 0)
if __name__ == '__main__':
    for c in sys.argv[1:] or G.names:
        if c == 'Dead': continue
        out = {}
        def rep(k, f, mm, w='', lim=1.0):
            if mm > lim: out.setdefault(k, []).append((mm, f, w))
        for f in range(G.n(c)):
            X = G.mesh(c, f); p = G.c[c + '|p'][f]
            for s in 'LR':
                o = 'R' if s == 'L' else 'L'; rep('hand ' + s, f, *test(X[HV[s]], X, HARD)); rep(f'hand {s} in the other arm', f, *test(X[HV[s]], X, fa[o] & np.isin(base, ('Top', 'Hand')))); rep(f'hand {s} in the leg', f, *test(X[HV[s]], X, base == 'Leg')); rep('sleeve ' + s, f, *test(X[AV[s]], X, HARD), 4)
                rep('arm through the cape, edges', f, float(fast.pierce(X, ARME[s], X, CPI).sum()), s, 0)
            for q, lvq, a0, a1 in LEG:                     # the line from a point of the leg to its bone must not cross the coat
                A, B = p[a0], p[a1]; Y = X[lvq]; t = np.clip((Y - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); Q = A + t[:, None] * (B - A); m, k = out_of(Y, Q, X, SKF); rep('leg through the coat', f, m, f'{q} {k} points', 3); m, k = out_of(Y, Q, X, CPI); rep('leg through the cape', f, m, q, 3)
            Y = X[SV]; Q = np.array([Y[ROW == r].mean(0) for r in range(ROW.max() + 1)])[ROW]; m, k = out_of(Y, Q, X, CPI); rep('coat through the cape', f, m, k, 3); rep('cape in the back or coat', f, *test(X[CV], X, BACK), 3); rep('collar in the head, edges', f, float(fast.pierce(X, COL, X, HEAD).sum()), '', 0)
            a = side(UND, X) * 1000; a[~(D0[0] < 0)] = np.nan; rep('shirt through the coat', f, float(np.nanmax(np.r_[a, 0])), int((a > 1.5).sum()), 1.5); a = -side(ONT, X) * 1000; a[~(D0[1] > 0)] = np.nan; rep('coat through its gold front or the red bands', f, float(np.nanmax(np.r_[a, 0])), int((a > .5).sum()), .5)
            for n, v in FL.items(): rep('floor ' + n, f, float(-X[v][:, 2].min() * 1000), '', 4)
            r = np.linalg.norm(X[ED[:, 0]] - X[ED[:, 1]], axis=1) / EL; i = int(r.argmax()); rep('edge stretch over 2.5, x100', f, r[i] * 100, f'{eb[i]} z {V[ED[i, 0], 2]:.2f} {int((r > 2.5).sum())} edges', 250)
        Rm = G.c[c + '|R']; q = {}
        for s in 'LR':
            a_, b_ = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; rel = Rm[:, a_].transpose(0, 2, 1) @ Rm[:, b_]; bx = np.degrees(np.arccos(np.clip(rel[:, 0, 0], -1, 1))); st = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))).max(); q[s] = (round(float(bx.max())), round(float(st(rel))), round(float(st(Rm[:, b_]))))
        print(f'== {c} ({G.n(c)} frames) wrist bend max / turn per frame in the arm / in space: L {q["L"]} R {q["R"]}')
        for k, v in out.items(): w = max(v, key=lambda x: x[0]); print(f'   {k}: {len(v)} frames, worst {w[0]:.0f} at f{w[1]} {w[2]}, frames {v[0][1]}..{v[-1][1]}')
