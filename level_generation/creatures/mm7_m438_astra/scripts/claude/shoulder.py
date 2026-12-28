"""shoulder.py <clips.glb>: weights at the shoulders, armpits and the left elbow from the clips themselves. Averaging the weights left a dark slit between collar bone and shoulder and a pocket in the armpit. Here the wanted skin is found first:
in sampled frames of every clip the posed surface is relaxed and gets its rest relief back (delta mush), then every point gets the four bone weights that come nearest to it in all frames. Run after assemble.py; changes only j and w of work/body.npz."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import scipy.sparse as sp
from scipy.optimize import nnls
g = dict(np.load(W / 'body_base.npz')); v = g['v'] * 1000; f = g['f'].astype(int); pt = g['part']; D = np.zeros((len(v), len(NAMES))); [np.add.at(D, (np.arange(len(v)), g['j'][:, b].astype(int)), g['w'][:, b]) for b in range(4)]
k = np.isin(pt, ['Torso', 'L arm', 'R arm', 'Skull', 'Palm']); fk = f[k[f].all(1)]; u, inv = np.unique(np.round(v, 2), axis=0, return_inverse=True); inv = inv.ravel(); use = np.unique(inv[fk]); loc = np.full(len(u), -1); loc[use] = np.arange(len(use)); first = np.zeros(len(u), int); first[inv[::-1]] = np.arange(len(v))[::-1]; rep = first[use]; X = v[rep]; F = loc[inv[fk]]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; w0 = D[rep]; n = len(X)
e = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); A = sp.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); dg = np.maximum(np.asarray(A.sum(1)), 1)
c_ = [(JP('L_UpperArm')[0] + [8, 0, -14], 205, 110), (JP('L_Forearm')[0], 118, 60), (JP('R_UpperArm')[0] + [-4, 0, -10], 160, 90)]; m = np.max([ss(a, b, np.linalg.norm(X - c, axis=1)) for c, a, b in c_], 0); m *= ss(ARM_L - 60, ARM_L - 110, np.where(X[:, 0] < -150, arm_axis(X)[0], -99)); act = np.flatnonzero(m > .02); print(n, 'points,', len(act), 'solved')
# wanted skin: as rigid as possible against the bind pose, rotations smooth over the neighbours (Sorkine and Alexa; Levi and Gotsman), the points outside the region held
from scipy.sparse.linalg import splu
fr_ = m > .30; I, J_ = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; cot = np.zeros(len(I)); key = {(a, b): q for q, (a, b) in enumerate(zip(I, J_))}
for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
    p, q = X[F[:, a]] - X[F[:, c]], X[F[:, b]] - X[F[:, c]]; ct = np.clip((p * q).sum(1) / np.maximum(np.linalg.norm(np.cross(p, q), axis=1), 1e-6), .05, 4) / 2
    for u_, w_, t_ in zip(F[:, a], F[:, b], ct): cot[key[(u_, w_)]] += t_; cot[key[(w_, u_)]] += t_
Lw = sp.coo_matrix((cot, (I, J_)), (n, n)).tocsr(); Lp = sp.diags(np.asarray(Lw.sum(1)).ravel()) - Lw; a_ = np.flatnonzero(fr_); h_ = np.flatnonzero(~fr_); lu = splu(Lp[a_][:, a_].tocsc()); Lh = Lp[a_][:, h_]; ed = X[I] - X[J_]; near1 = np.flatnonzero(np.asarray((abs(A[:, a_]).sum(1) > 0)).ravel() | fr_); AR = sum(np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1).sum() for _ in (0,)) / 2
sel = np.isin(I, near1); I2, J2, E2, C2 = I[sel], J_[sel], ed[sel], cot[sel]
def arap(p0, it=45, alpha=.35):
    p = p0.copy(); R = np.tile(np.eye(3), (n, 1, 1)); el = alpha * float(np.median((ed ** 2).sum(1)))
    for q in range(it):
        S = np.zeros((n, 3, 3)); np.add.at(S, I2, C2[:, None, None] * np.einsum('na,nb->nab', E2, p[I2] - p[J2]))
        if q: np.add.at(S, I2, el * C2[:, None, None] * R[J2].transpose(0, 2, 1))
        U, _, Vt = np.linalg.svd(S[near1]); V = Vt.transpose(0, 2, 1); dt = np.sign(np.linalg.det(V @ U.transpose(0, 2, 1))); V[:, :, 2] *= dt[:, None]; R[near1] = V @ U.transpose(0, 2, 1)
        b = np.zeros((n, 3)); np.add.at(b, I2, .5 * C2[:, None] * np.einsum('nab,nb->na', R[I2] + R[J2], E2)); x = lu.solve(b[a_] - Lh @ p[h_]); p[a_] = x
    return p
def hollow(x): nn = vnormals(x, F); return ((A @ x / dg - x) * nn).sum(1), nn
H0 = .5 * np.maximum(hollow(X)[0], 0)
def fill(p, it=90):
    """No point may lie deeper between its neighbours than it does in the bind pose: the dimple between collar bone and shoulder fills up, bulges stay."""
    for _ in range(it): h, nn = hollow(p); p = p + nn * (.55 * np.maximum(h - H0 - .1, 0) * ss(.1, .5, m))[:, None]
    return p
gl = G('', sys.argv[1]); Ms = []; ws = []
sys.path.insert(0, str(P / 'work/tmp')); from strip import mats
for c, st, we in (('Standing', 40, 3.), ('Attack', 2, 1.), ('Hit', 2, 1.), ('Death', 2, .8), ('Dead', 40, 2.), ('Walk2', 9, .7), ('Jog', 6, .7), ('Sprint', 5, .7), ('Fidget', 12, .7)):
    t, M, _ = mats(gl, c); f_ = np.unique(np.round(np.linspace(0, len(M) - 1, max(2, int(round(t[-1] * 30 / st)) + 1))).astype(int)); Ms += [M[i] for i in f_]; ws += [we * (2. if c == 'Attack' and 20 <= t[i] * 30 <= 38 else 1.) for i in f_]
Ms = np.stack(Ms); ws = np.sqrt(np.array(ws)); Xh = np.c_[X, np.ones(n)]; T = np.zeros((len(Ms), n, 3)); B = np.zeros_like(T)
for i, M in enumerate(Ms): p = np.einsum('nj,jab,nb->na', w0, M[:, :3], Xh); B[i] = p; T[i] = fill(arap(p))
near = (A + sp.eye(n)); near = near @ near @ near; j_ = w0.copy(); cand = (near @ (w0 > .02).astype(float)) > 0; r0 = []; r1 = []
for i in act:
    js = np.flatnonzero(cand[i])
    def fit(js):
        L = np.einsum('kjab,b->kaj', Ms[:, js, :3], Xh[i]) * ws[:, None, None]; R = T[:, i] * ws[:, None]; q = np.vstack([L.reshape(-1, len(js)), np.full((1, len(js)), 4000.), 6. * np.eye(len(js))]); return nnls(q, np.r_[R.ravel(), 4000., 6. * w0[i, js]])[0]
    x = fit(js); k4 = np.argsort(-x)[:4]; x = fit(js[k4]); x /= x.sum(); r0.append(np.linalg.norm(B[:, i] - T[:, i], axis=1).max()); j_[i] = 0; j_[i, js[k4]] = x; r1.append(np.linalg.norm(np.einsum('kab,b->ka', np.einsum('j,kjab->kab', j_[i], Ms[:, :, :3]), Xh[i]) - T[:, i], axis=1).max())
print('farthest from the wanted skin (mm), median / p95 / max: before', np.percentile(r0, [50, 95, 100]).round(1), 'after', np.percentile(r1, [50, 95, 100]).round(1))
for _ in range(2): j_ = j_ + .35 * m[:, None] * (A @ j_ / dg - j_)          # neighbours agree
new = D.copy(); hit = loc[inv] >= 0; hit &= k; new[hit] = j_[loc[inv[hit]]]; g['j'], g['w'] = four(new); assert abs(g['w'].sum(1) - 1).max() < 1e-6; np.savez(W / 'body.npz', **g)
