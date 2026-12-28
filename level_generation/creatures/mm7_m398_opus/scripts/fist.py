"""fist.py: closes the sword hand on the real leather. Measures with the mesh of every finger piece against the grip's own oval (hand to hilt stays as in grip.json): the four fingers by their hinges, the thumb by its base and hinges on the
free leather between the first finger and the guard. fist.py [measure]; writes hinge and base into scripts/grip.json."""
import json, sys
from motion import *
from scipy.optimize import least_squares
np.set_printoptions(suppress=True, precision=1, linewidth=180); GJ = P / 'scripts/grip.json'; D = json.loads(GJ.read_text()); HR, SW = ix['B_R_Hand'], ix['Sword']; K = [[ix[f'B_R_Finger{f}{i}'] for i in ('', 1, 2)] for f in range(5)]
c = np.load(P / 'work/clips.npz'); KS = c['Standing|R'][0][HR].T @ c['Standing|R'][0][SW]; o_ = c['Standing|R'][0][HR].T @ (c['Standing|p'][0][SW] - c['Standing|p'][0][HR])
G = np.load(P / 'work/frozen/geo_Sword.npz'); gv = np.c_[G['v'][:, 0], G['v'][:, 2], -G['v'][:, 1]]; A0, B0 = .0145, .01256; TOP = .0445
T = {j: V[FC[(W[:, j] > .5)[FC].all(1)]] for k in K for j in k}; bary = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1 - a, max(2, int(round((1 - a) * 4)) + 1))]); SM = {j: (np.einsum('kb,tbc->tkc', bary, t).reshape(-1, 3) - Bp[j]) @ BR[j] for j, t in T.items()}
PALM = V[FC[(W[:, HR] > .5)[FC].all(1)]]; PALM = ((np.einsum('kb,tbc->tkc', bary, PALM).reshape(-1, 3) - Bp[HR]) @ BR[HR] - o_) @ KS; from scipy.spatial import cKDTree; TP = cKDTree(PALM)
def finger(f, base, hinge):
    """samples of the three pieces in the frame of the grip (x edge, y up the blade, z across), with the joints"""
    R = np.eye(3); p = np.zeros(3); o = []; J = []
    for i in range(3): k = K[f][i]; p = p + R @ loc[k]; R = R @ BR[par[k]].T @ (rv(np.asarray(base, float)) if i == 0 else np.eye(3)) @ BR[k] @ rv(np.array([0, math.radians(hinge[i]), 0])); o.append((p + SM[k] @ R.T - o_) @ KS); J.append((p - o_) @ KS)
    return o, np.array(J)
gap = lambda q: (lambda r, s: r * (1 - 1 / np.maximum(s, 1e-6)))(np.hypot(q[:, 0], q[:, 2]), np.hypot(q[:, 0] / A0, q[:, 2] / B0))
def far(q, J): d = np.linalg.norm(q - J, axis=1); return q[d > np.percentile(d, 72)]
def show(D):
    for f in range(5): o, J = finger(f, D['base'][f], D['hinge'][f]); print('finger', f, 'gap to the leather of the three pieces mm', np.array([gap(q).min() for q in o]) * 1e3, 'of the tip', round(gap(far(o[2], J[2])).min() * 1e3, 1), 'height', np.array([[q[:, 1].min(), q[:, 1].max()] for q in o]).ravel() * 1e3)
show(D)
if 'measure' in sys.argv: sys.exit()
for f in range(1, 5):
    h0 = np.array(D['hinge'][f]); other = None
    def res(h): o, J = finger(f, D['base'][f], h); g_ = [gap(q).min() for q in o]; t = gap(far(o[2], J[2])).min(); d = TP.query(o[2])[0].min(); e = lambda v, w: (6 if v < 3e-4 else w) * (v - 3e-4) * 1e3; return np.r_[e(g_[0], .5), e(g_[1], 1.2), e(g_[2], 1.2), e(t, .8), 3 * max(0, .0015 - d) * 1e3, (h - h0) / 40]
    r = min((least_squares(res, h0 + s, diff_step=1e-3, max_nfev=80) for s in ([0, 0, 0], [6, 0, 10], [-6, 6, 10], [8, -10, 20])), key=lambda r: r.cost); D['hinge'][f] = r.x.tolist()
FI = np.concatenate([q for f in (1, 2) for q in finger(f, D['base'][f], D['hinge'][f])[0]]); TF = cKDTree(FI); rng = np.random.default_rng(3); best = None
def th(x):
    o, J = finger(0, x[:3], [0, x[3], x[4]]); a = [gap(q) for q in o]; q = np.concatenate(o[1:]); e = lambda v, w: (6 if v < 3e-4 else w) * (v - 3e-4) * 1e3; near = [TF.query(z)[0].min() for z in o[1:]]; tip = far(o[2], J[2])
    return np.r_[4 * min(0, a[0].min()) * 1e3, e(a[1].min(), .7), e(a[2].min(), 1.5), e(gap(tip).min(), 1.0), 1.0 * max(0, near[1] - .003) * 1e3, [3 * max(0, .0022 - d) * 1e3 for d in near], 4 * max(0, q[:, 1].max() - TOP) * 1e3, 3 * max(0, .0015 - TP.query(o[2])[0].min()) * 1e3, x[:3] * 1.2, 40 * max(0, np.linalg.norm(x[:3]) - .95), .5e3 * max(0, .026 - tip[:, 1].mean()), .3e3 * max(0, -tip[:, 0].mean()), 8 * max(0, -.05 - x[3] / 57), 50 * max(0, x[3] / 57 - 1.05), 8 * max(0, -.05 - x[4] / 57), 50 * max(0, x[4] / 57 - 1.3), 6 * max(0, tip[:, 2].mean() + .004) * 1e2]
R_ = sorted((least_squares(th, np.r_[rng.normal(0, .6, 3), rng.uniform(0, 55), rng.uniform(0, 70)], diff_step=1e-3, max_nfev=80) for _ in range(60)), key=lambda r: r.cost); print('thumb costs', [round(r.cost, 1) for r in R_[:6]]); x = R_[0].x; D['base'][0] = x[:3].tolist(); D['hinge'][0] = [0., *x[3:].tolist()]; print('thumb', np.degrees(x[:3]), x[3:], 'distance to the first two fingers mm', [round(TF.query(z)[0].min() * 1e3, 1) for z in finger(0, x[:3], [0, *x[3:]])[0]])
show(D); print('hinges', np.array(D['hinge'])); GJ.write_text(json.dumps(D, indent=1))
