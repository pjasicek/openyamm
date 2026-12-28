"""thumb.py <glb>: smallest turns of the three bones of the right thumb that lay it on the haft (both outer segments touch, nothing goes in, no crossing with the fingers); prints rotation vectors in the hand's frame for motion.py (THUMB)"""
from ren import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rt
from scipy.optimize import least_squares
f = Fig(sys.argv[1]); M = f.at('Standing', 0); X, N = f.pose(M); H = M['B_R_Hand'][:3, :3]; H = H / np.linalg.norm(H, axis=0); o = M['B_R_Hand'][:3, 3]; X = (X - o) @ H * 1000; tag = f.parts
B = np.random.default_rng(0).dirichlet((1, 1, 1), 60)
def surf(k): F = f.F[k[f.F[:, 0]]]; t = X[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; return cKDTree(np.einsum('sk,tkc->tsc', B, t).reshape(-1, 3)), np.repeat(n, 60, 0)
def sd(S, x): d, i = S[0].query(x); v = x - S[0].data[i]; return np.where(((v * S[1][i]).sum(1) < -.5 * d) & (d < 12), -d, d)      # an open surface: far away and beside its rim the sign says nothing
names = f.names if hasattr(f, 'names') else f.g.names; J, W = f.j, f.w; ids = [names.index(f'B_R_Finger4{i}') for i in range(3)]; w = np.stack([(W * (J == i)).sum(1) for i in ids], 1); w = np.vstack([w, np.zeros((len(tag) - len(w), 3))]); palm = tag == 'Rpalm'; th = palm & (w.sum(1) > .01); p = [(M[f'B_R_Finger4{i}'][:3, 3] - o) @ H * 1000 for i in range(3)]
hf = surf(tag == 'club'); fi = [names.index(f'B_R_Finger{a}{b}') for a in range(4) for b in range(3)]; fw = np.r_[(W * np.isin(J, fi)).sum(1), np.zeros(len(tag) - len(W))]; rest = surf(palm & (fw > .5)); x0, w0 = X[th], w[th]; seg = w0.argmax(1); main = w0.max(1) > .5
def pose(r):
    A, t = np.eye(3), np.zeros(3); out = x0 * (1 - w0.sum(1))[:, None]
    for i in range(3): Ri = Rt.from_rotvec(r[3 * i:3 * i + 3]).as_matrix(); c = A @ p[i] + t; A = A @ Ri; t = c - A @ p[i]; out += w0[:, i:i + 1] * (x0 @ A.T + t)
    return out
soft = lambda d: d[np.argsort(d)[:6]].mean()
def cost(r):
    x = pose(r); a, b = sd(hf, x), sd(rest, x); return np.r_[(soft(a[main & (seg == 2)]) - .5) * 1.5, (soft(a[main & (seg == 1)]) - 1.) * .8, np.sort(np.minimum(a + .5, 0))[:25] * 8, np.sort(np.minimum(b + .5, 0))[:25] * 4, r * [3, 3, 3, 3, 3, 3, 3, 3, 3]]
def rep(r, n): x = pose(r); a, b = sd(hf, x), sd(rest, x); print(n, 'to the haft mm, tip', a[main & (seg == 2)].min().round(1), 'middle', a[main & (seg == 1)].min().round(1), 'root', a[main & (seg == 0)].min().round(1), '| deepest in the fingers', b.min().round(1), '| turns deg', np.degrees(np.linalg.norm(r.reshape(3, 3), axis=1)).round(1))
rep(np.zeros(9), 'now'); best = None
for s in range(10):
    q = least_squares(cost, np.random.default_rng(s).normal(size=9) * .15 * (s > 0), diff_step=2e-3, max_nfev=80, bounds=(-.75, .75))
    if best is None or q.cost < best.cost: best = q
rep(best.x, 'solved'); print('THUMB =', best.x.reshape(3, 3).round(3).tolist())


if len(sys.argv) > 2:
    r = best.x; Y = X.copy(); Y[th] = pose(r); W3 = Y / 1000 @ H.T + o; k = np.isin(f.parts, ['Rpalm', 'club', 'Rbrace']); F = f.F[k[f.F[:, 0]]]; im = []
    for V_, n in ((X / 1000 @ H.T + o, 'now'), (W3, 'solved')): im.append([label(shot(V_, N, F, f.col, cam(a, 5, o + H @ [0, -.062, .012], .24, 1.2), (420, 420)), f'{n} {a}') for a in (0, 180, -90, -45)])
    sheet(im, sys.argv[2])
