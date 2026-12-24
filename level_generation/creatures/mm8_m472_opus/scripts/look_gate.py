"""The head turned to the full look limits of the binding (yaw 25, pitch 15) in every standing and walking clip, tested on the mesh: hair, chin and neck against the cuirass and its
rims, hands and sleeves against head and hair. look_gate.py [yaw pitch] [detail]. Prints the worst depth in mm per clip and turn and what the same frames hold without a turn; exit 1 if over a limit."""
import sys, multiprocessing; import numpy as np; import fast; from pose import Fig
A = [float(x) for x in sys.argv[1:] if x.replace('.', '').isdigit()]; YAW, PIT = A if len(A) == 2 else (25., 15.); G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; b = lambda a: np.array([p.split('.')[0] for p in a]); fb, vb = b(G.fp), b(G.vp)
def border(f): u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
PL = F[np.isin(fb, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))]; plO = border(PL); HD = F[np.isin(fb, ('Skin', 'Hair', 'Brow'))]; hdO = border(HD); RN = F[fb == 'RimNeck']; rnO = border(RN)
HA = np.flatnonzero((vb == 'Hair') & (V[:, 2] < 1.52)); NK = np.flatnonzero((vb == 'Skin') & (V[:, 2] > 1.478)); HN = np.flatnonzero(vb == 'Hand'); arm = W[:, [i for i, x in enumerate(G.N) if 'Arm' in x or 'Forearm' in x or x.startswith('Sleeve')]].sum(1); SL = np.flatnonzero((vb == 'Sleeve') & (arm > .97))
TUBE = np.isin(fb[np.isin(fb, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))], ('RimNeck', 'RimArm'))      # closed rolls 6 mm thick: nearest to an edge the sign is a guess, and nothing can be deeper in them than they are thick
NECK = np.flatnonzero(vb == 'RimNeck'); NFACE = np.isin(fb[np.isin(fb, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))], ('RimNeck',)); assert len(NECK) == 96      # 24 rings of 4 points
def deep(P, X, f, op, R=.05):
    d, h = fast.nearest(P, X, f, R); i = np.maximum(h, 0); m = (h >= 0) & NFACE[i % len(NFACE)] if f is PL else np.zeros(len(P), bool)
    if m.any(): d = d.copy(); a = X[NECK].reshape(-1, 4, 3); r = np.linalg.norm(a - a.mean(1, keepdims=True), axis=2).mean(); a = a.mean(1); e = np.roll(a, -1, 0) - a; q = P[m][:, None] - a; t = np.clip((q * e).sum(2) / (e * e).sum(1), 0, 1); d[m] = np.linalg.norm(q - e * t[..., None], axis=2).min(1) - r      # the neck roll: true distance to its centre line
    return np.where((h >= 0) & ~op[i] & ~((f is PL) & (TUBE[i % len(TUBE)] & (d < -.014))), -d, -1)
def collar(G, X, c, f, idx): R, p = G.turned(c, f); s = ix['B_Spine']; q = (X[idx] - p[s]) @ (R[s] @ G.B[s].T) + G.p0[s]; return (np.hypot(q[:, 0], q[:, 1] + .025) < .085) & (q[:, 2] > 1.36)
LOOKS = [(0, 0), (YAW, 0), (-YAW, 0), (0, PIT), (0, -PIT), (YAW, PIT), (-YAW, PIT), (YAW, -PIT), (-YAW, -PIT)]; LIM = {'hair in the plate': 8, 'chin or neck in the plate': 1, 'hands in head or hair': 1, 'sleeves in head or hair': 4}
def one(a):
    c, lk = a; o = {k: (0., 0, -1) for k in LIM}; zone = np.zeros(len(HA))
    for f in range(0, G.n(c), 3 if c in ('Standing', 'Fidget') else 1):
        X = G.mesh(c, f, lk); e = deep(X[HA], X, PL, plO); e[collar(G, X, c, f, HA)] = -1; zone = np.maximum(zone, e); E = {'hair in the plate': (e, HA), 'chin or neck in the plate': (deep(X[NK], X, PL, plO), NK), 'hands in head or hair': (deep(X[HN], X, HD, hdO), HN), 'sleeves in head or hair': (deep(X[SL], X, HD, hdO), SL)}
        for k, (d, i) in E.items():
            if d.max() * 1000 > o[k][0]: o[k] = (float(d.max() * 1000), f, int(i[d.argmax()]))
    return c, lk, o, zone
if __name__ == '__main__':
    J = [(c, lk) for c in ('Standing', 'Walking', 'Running', 'Attack', 'Cast', 'Fidget', 'Hit') for lk in LOOKS]; bad = 0; Z = {}
    with multiprocessing.get_context('fork').Pool(5) as pool: R = pool.map(one, J, chunksize=1)
    for c in dict.fromkeys(j[0] for j in J):
        for k, lim in LIM.items():
            v = {lk: o[k] for d, lk, o, _ in R if d == c}; w = max(v, key=lambda x: v[x][0]); m = v[w]
            if m[0] > lim: bad += 1
            print(f'{c:9s} {k:26s} straight {v[(0, 0)][0]:4.0f} | worst turn {m[0]:4.0f} mm (limit {lim}) at yaw {w[0]:.0f} pitch {w[1]:.0f} (+ = down) f{m[1]}' + (f' at rest point {G.V[m[2]].round(3).tolist()}' if m[0] > lim else ''))
    if 'detail' in sys.argv:
        for c, lk, o, z in R:
            if lk in ((0, 0), (0, -PIT), (YAW, 0), (0, PIT)):
                v = V[HA]; bk = v[:, 1] > .02; print(c, lk, 'mm by height, back:', [(round(h, 2), round(float(z[bk & (abs(v[:, 2] - h) < .02)].max(initial=0) * 1000))) for h in np.arange(1.24, 1.52, .04)], 'sides:', [(round(h, 2), round(float(z[~bk & (abs(v[:, 2] - h) < .02)].max(initial=0) * 1000))) for h in np.arange(1.40, 1.52, .03)])
    print('LOOK', f'yaw {YAW:.0f} pitch {PIT:.0f}:', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
