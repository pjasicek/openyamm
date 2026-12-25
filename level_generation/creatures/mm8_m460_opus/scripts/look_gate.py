"""The head turned to the look limits of the binding in the standing, walking and attack clips, tested on the mesh: hair, jaw and neck against collar and top, jaw against the chest, hands and staff against head and hair.
look_gate.py [yaw pitch] (default 25 15). Prints the worst depth in mm per clip and turn and what the same frames hold without a turn; exit 1 if over a limit."""
import sys, multiprocessing; import numpy as np; import fast; from pose import Fig
A = [float(x) for x in sys.argv[1:] if x.replace('.', '').isdigit()]; YAW, PIT = A if len(A) == 2 else (25., 15.); G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; nb = G.nb; b = lambda a: np.array([p.split('.')[0] for p in a]); fb, vb = b(G.fp), b(G.vp)[:nb]; ALL = np.vstack([V, G.sv + 99])
def border(f): u = np.unique(ALL.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
set_ = lambda m: (F[m], border(F[m])); hz = np.r_[W[:, ix['B_Head']], np.zeros(len(G.sv))]
CL = set_(np.isin(fb, ('Collar', 'CollarRim'))); TP = set_(fb == 'Top'); CH = set_((fb == 'Skin') & (hz[F].max(1) < .02)); HD = set_((np.isin(fb, ('Skin', 'Hair', 'Eye', 'Brow'))) & (hz[F].min(1) > .6))
HA = np.flatnonzero((vb == 'Hair') & (V[:, 2] > 1.44)); JW = np.flatnonzero((vb == 'Skin') & (hz[:nb] > .5)); NK = np.flatnonzero((vb == 'Skin') & (V[:, 2] > 1.50) & (hz[:nb] <= .5)); HN = np.flatnonzero(vb == 'Hand'); ST = np.arange(len(G.sv)) + nb
def deep(P_, X, fo, R=.05): d, h = fast.nearest(P_, X, fo[0], R); return np.where((h >= 0) & ~fo[1][np.maximum(h, 0)], -d, -1)
LOOKS = [(0, 0), (YAW, 0), (-YAW, 0), (0, PIT), (0, -PIT), (YAW, PIT), (-YAW, PIT), (YAW, -PIT), (-YAW, -PIT)]; T = {'hair in the collar': (HA, CL, 4), 'jaw in the collar': (JW, CL, 1), 'neck in the collar': (NK, CL, 1), 'jaw in chest or neck': (JW, CH, 6), 'hands in head or hair': (HN, HD, 1), 'staff in head or hair': (ST, HD, 1)}
def one(a):
    c, lk = a; o = {k: (0., 0, 0) for k in T}
    for f in range(0, G.n(c), 3 if c in ('Standing', 'Fidget') else 1):
        X = G.mesh(c, f, lk)
        for k, (i, fo, lim) in T.items():
            d = deep(X[i], X, fo, .03)
            if d.max() * 1000 > o[k][0]: o[k] = (float(d.max() * 1000), f, int(i[d.argmax()]))
    return c, lk, o
if __name__ == '__main__':
    J = [(c, lk) for c in ('Standing', 'Walking', 'Jog', 'Attack', 'Strike', 'Cast', 'Fidget', 'Hit') if c + '|R' in G.c for lk in LOOKS]; bad = 0
    with multiprocessing.get_context('fork').Pool(5) as pool: R = pool.map(one, J, chunksize=1)
    for c in dict.fromkeys(j[0] for j in J):
        for k, (_, _, lim) in T.items():
            v = {lk: o[k] for d, lk, o in R if d == c}; w = max(v, key=lambda x: v[x][0]); m = v[w]
            if m[0] > lim: bad += 1; print(f'{c:9s} {k:24s} straight {v[(0, 0)][0]:4.0f} | worst turn {m[0]:4.0f} mm (limit {lim}) at yaw {w[0]:.0f} pitch {w[1]:.0f} (+ = down) f{m[1]} at rest point {G.vp[m[2]]} {ALL[m[2]].round(3).tolist()}; corners over', [q for q in v if v[q][0] > lim])
    print('LOOK', f'yaw {YAW:.0f} pitch {PIT:.0f}:', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
