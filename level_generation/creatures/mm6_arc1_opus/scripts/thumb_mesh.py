"""Last stage of the bow hand: the thumb is laid on the first two fingers with the skinned mesh itself (grip.py works with capsules, which are too thick at the tips and leave a gap).
thumb_mesh.py <in.json> <out.json> [n=60] [tip=n,f,a in mm: where the tip should lie, seen from the grip: out of the palm, towards the knuckles, up the grip]"""
import json, sys
from motion import *
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
a_ = [x for x in sys.argv[1:] if '=' not in x]; kv = dict(x.split('=') for x in sys.argv[1:] if '=' in x); D = json.loads((P / a_[0]).read_text()); wr, F, A, N = g['handL']; HL = ix['B_L_Hand']; lift = lambda q: F * q[0] + A * q[1] + N * q[2]
c = wr + lift(D['origin']); ax = unit(lift(D['axes'][2])); n_ = unit(N - ax * (N @ ax)); f_ = unit(F - ax * (F @ ax)); RG = .0108; HG = np.array(D['hinge']); B0 = np.array(D['base']); K = [[ix[f'B_L_Finger{f}{i}'] for i in ('', 1, 2)] for f in range(5)]
def pose(x):
    b = B0.copy(); h = HG.copy(); b[0] = x[:3]; h[0] = [0, *np.degrees(x[3:])]; R = BR[None].copy(); fingers(R, 'L', h[None], base=b); return R, fk(R, Bp[0][None])
arm = isp('Arm.L'); wt = W[:, K[0]].sum(1); wf = W[:, [k for f in range(1, 5) for k in K[f]]].sum(1); fc = FC[arm[FC].all(1)]; TF = fc[(wt[fc] > .5).all(1)]; HF = fc[(wt[fc] < .05).all(1) & ((wf + W[:, HL])[fc] > .5).all(1)]
U = [(i / 4, j / 4) for i in range(5) for j in range(5 - i)]
TV = np.unique(TF); TF0 = TF; TF = np.searchsorted(TV, TF0)
def pts(v, f): t = v[f]; return np.concatenate([t[:, 0] * (1 - a - b) + t[:, 1] * a + t[:, 2] * b for a, b in U])
R, p = pose(np.r_[B0[0], np.radians(HG[0, 1:])]); s = skin(R, p)[0]; HP = pts(s, HF); t = s[HF]; HN = np.tile(unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])), (len(U), 1)); own = pts(W[:, K[1] + K[2] + K[3]], HF); tree = cKDTree(HP); fing = own[:, :6].sum(1) > .5; ftree = cKDTree(HP[fing])
wd = pts(W, TF0)[:, K[0]]; end = wd[:, 2] > .5; mid = (wd[:, 1] > .5); co = lambda q: np.array([(q - c) @ n_, (q - c) @ f_, (q - c) @ ax]).T * 1e3; TP = np.array([float(v) for v in kv.get('tip', '30,4,44').split(',')])
def res(x, full=False):
    R, p = pose(x); q = pts(skin(R, p, TV)[0], TF); d, i = tree.query(q); sg = ((q - HP[i]) * HN[i]).sum(1); d = np.where((sg < 0) & (d < .012), -d, d); r = q - c; r = r - np.outer(r @ ax, ax); gr = np.linalg.norm(r, axis=1) - RG; use = end | mid
    k = np.sort(np.minimum(d, 9)[use]); pen = np.minimum(k[:12] + .0006, 0) * 1e3; pg = np.minimum(np.sort(gr[use])[:6], 0) * 1e3; e = np.sort(ftree.query(q[end])[0]); con = np.maximum(e[: len(e) // 3], 0).reshape(-1)[:: max(1, len(e) // 36)] * 1e3; tp = co(p[:, K[0][2]] + np.einsum('nij,j->ni', R[:, K[0][2]], BR[K[0][2]].T @ (g['tipsL'][0] - Bp[K[0][2]])))[0]
    h = x[3:]; o = np.r_[2.2 * pen, 2.2 * pg, .45 * con, .22 * (tp - TP), 1.2 * np.linalg.norm(x[:3]), 8 * max(0, h[0] - 1.05), 8 * max(0, h[1] - 1.35), 8 * max(0, -h[0]), 8 * max(0, -h[1])]
    return (o, k[0] * 1e3, gr[use].min() * 1e3, e[: len(e) // 3].mean() * 1e3, co(p[0, K[0]]), tp) if full else o
rng = np.random.default_rng(3); X0 = [np.r_[B0[0], np.radians(HG[0, 1:])]] + [np.r_[B0[0] + rng.normal(0, .45, 3), rng.uniform(.1, .9), rng.uniform(.1, 1.2)] for _ in range(int(kv.get('n', 40)))]
o = res(X0[0], True); np.set_printoptions(suppress=True, precision=1); print('before: cost', (o[0] ** 2).sum() / 2, 'deepest', o[1], 'grip', o[2], 'end pad to fingers', o[3], 'joints', o[4].tolist(), 'tip', o[5])
S = sorted((least_squares(res, x, diff_step=2e-3, max_nfev=40) for x in X0), key=lambda r: r.cost); print('costs', [round(r.cost, 1) for r in S[:6]]); x = S[0].x; o = res(x, True)
print('after: deepest', o[1], 'grip', o[2], 'end pad to fingers', o[3], 'joints', o[4].round(1).tolist(), 'tip', o[5], 'base', np.degrees(x[:3]), 'hinges', np.degrees(x[3:]))
D['base'][0] = x[:3].tolist(); D['hinge'][0] = [0., *np.degrees(x[3:]).tolist()]; (P / a_[1]).write_text(json.dumps(D, indent=1))
