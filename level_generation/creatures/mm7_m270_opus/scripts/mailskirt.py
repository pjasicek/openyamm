"""The skirt of heavy mail over a finished clip: the cloth is solved over the legs (cloth.c), then the 48 skirt joints are fitted to it (skirtfit.py, the real
points and weights of the game's mail), so what the game skins is the solved cloth. solve(body, mode) -> R, p with the skirt joints filled in."""
import os; [os.environ.setdefault(k_, "4") for k_ in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")]          # eight workers with a full set of threads each drowned the PC (28 Dec)
import ctypes
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from pose import *
N, M = 60, 23; REST = np.load(P / 'work/skirt_rest.npy').reshape(-1, 3); LIB = ctypes.CDLL(str(P / 'work/cloth.so')); D_ = ctypes.POINTER(ctypes.c_double); RT, NC, NR = g['rt'], 12, 4; SJ = np.array([[ix[f'Skirt{c}_{r}'] for r in range(NR)] for c in range(NC)]).ravel(); PEL = ix['B_Pelvis']
PAR = dict(g=9.81, drag=1.1, bend=.12, shear=.30, th=.013, fric=.22, sub=30, it=14, ffr=.35, visc=14.0, open=.10, back=1., hold=400., loose=60., loop=20.)
SEAT = None; TRAIL = None; EXTRA = []; HIP, THI = 0., .018; KNEE = 0.          # more room at the bent knee, set per clip by clips.py
def colliders(R, p, fat=0.):
    """Capsules of hips, thighs, shins and shoes per frame: (a, ra, b, rb)."""
    o = []; q = lambda n, x: p[:, ix[n]] + np.einsum('nij,j->ni', R[:, ix[n]] @ BR[ix[n]].T, np.asarray(x, float) - Bp[ix[n]]); n = len(R); c = lambda a, ra, b, rb: o.append(np.c_[a, np.full(n, ra), b, np.full(n, rb)])
    c(q('B_Pelvis', (.058, .014, .89)), .084 + HIP * fat, q('B_Pelvis', (-.058, .014, .89)), .084 + HIP * fat)
    for S, k in (('L', 1), ('R', -1)):
        H, Kn, An = q(f'B_{S}_Thigh', J_['hip'] * [k, 1, 1]), q(f'B_{S}_Calf', J_['knee'] * [k, 1, 1]), q(f'B_{S}_Foot', J_['ankle'] * [k, 1, 1]); c(H, .036 + THI * fat, Kn, .040 + KNEE + .008 * fat); c(Kn, .042 + KNEE + .006 * fat, An, .054 + .010 * fat); x = .103 * k; [(c(q(f'B_{S}_Foot', (x + d, .042, .046)), .045, q(f'B_{S}_Foot', (x + d * 1.5, -.075, .038)), .045), c(q(f'B_{S}_Toe0', (x + d * 1.6, -.082, .034)), .043, q(f'B_{S}_Toe0', (x + d * 1.1, -.120, .030)), .038)) for d in (-.011, .011)]; c(q(f'B_{S}_Foot', (x, .030, .05)), .046, q(f'B_{S}_Calf', (x, .018, .20)), .047)
    if SEAT is not None:          # in the low set the mail lies over the seat, as deep as in the bitmap; it goes before the lift (per frame 0..1): there it made one hard point under the belt
        sg = np.sign(SEAT[1]); u = SEAT[0] if len(SEAT[0]) == n else np.zeros(n); y0, z0, r0, y1, z1, r1 = SEAT[1:]
        for k in (1, -1): o.append(np.c_[q('B_Pelvis', (.055 * k, y0 - .045 * sg, z0)) + u[:, None] * [0, .045 * sg, 0], r0 - .02 + .02 * u, q('B_L_Thigh' if k > 0 else 'B_R_Thigh', (.060 * k, y1 - .045 * sg, z1)) + u[:, None] * [0, .045 * sg, 0], r1 - .02 + .02 * u])
    if TRAIL is not None:          # low down the mail trails over the rear heel and hangs over the front toe as in the bitmap: a soft roll behind the rear calf that grows and goes with the lift (per frame 0..1)
        u = TRAIL[0] if len(TRAIL[0]) == n else np.zeros(n); S, k, d0, d1, r0 = TRAIL[1:]; o.append(np.c_[q(f'B_{S}_Foot', (.103 * k, .03, .09)) + u[:, None] * [0, d0, 0], .044 + r0 * u, q(f'B_{S}_Calf', (.103 * k, .02, .30)) + u[:, None] * [0, d1, 0], .040 + r0 * u])
    for u, a, pa, oa, ra, b_, pb, ob, rb in EXTRA:          # a soft roll of air inside the mail, moved into place and away again (per frame 0..1): (weight, joint, rest point, shift in the world, radius) at both ends
        if len(u) == n: o.append(np.c_[q(a, pa) + u[:, None] * oa, np.full(n, .03) + (ra - .03) * u, q(b_, pb) + u[:, None] * ob, np.full(n, .03) + (rb - .03) * u])
    return np.stack(o, 1)
import skel; J_ = skel.J
def run(top, cap, x0, wind=(0, 0, 0), goal=None, hold=0.):
    F_ = len(top); out = np.zeros((F_, N * M, 3)); a = lambda x: np.ascontiguousarray(x, float).ctypes.data_as(D_); q = PAR; par = np.array([q['g'], q['drag'], q['bend'], q['shear'], q['th'], q['fric'], q['sub'], q['it'], q['ffr'], wind[0] / FPS, wind[1] / FPS, q['visc'], wind[0], wind[1], q['open'], q['back'], float(goal is not None)], float); T_, C_, X_, R_, G_ = (np.ascontiguousarray(x, float) for x in (top, cap, x0, REST, np.zeros(3) if goal is None else np.r_[np.asarray(goal).ravel(), np.broadcast_to(hold, F_)])); LIB.cloth(N, M, F_, a(R_), a(T_), C_.shape[1], a(C_), a(X_), out.ctypes.data_as(D_), a(par), ctypes.c_double(1 / FPS), a(G_)); return out
def carried(R, p, x): return np.einsum('nij,vj->nvi', R[:, PEL] @ BR[PEL].T, x - Bp[PEL]) + p[:, PEL][:, None]
def toprow(R, p): return carried(R, p, REST.reshape(N, M, 3)[:, 0])
def settle(R, p, m=50, hold=45, fat=0.):
    """From the rest pose into the first frame of a clip, slowly, then at rest."""
    k = np.linspace(0, 1, m); k = np.r_[k * k * (3 - 2 * k), np.ones(hold)]; c0, c1 = colliders(np.tile(BR, (1, 1, 1, 1)), Bp[None], fat)[0], colliders(R[:1], p[:1], fat)[0]; t0, t1 = REST.reshape(N, M, 3)[:, 0], toprow(R[:1], p[:1])[0]; g0, g1 = REST, carried(R[:1], p[:1], REST)[0]; return run(t0 + (t1 - t0) * k[:, None, None], c0 + (c1 - c0) * k[:, None, None], REST, goal=g0 + (g1 - g0) * k[:, None, None], hold=PAR['hold'])[-1]
def solve(R, p, mode, start=None, end=None, wind=(0, 0, 0), after=0):
    fat = 1. if mode == 'loop' and len(R) < 60 else 0.; top, cap = toprow(R, p), colliders(R, p, fat); n = len(R)
    if mode == 'loop':
        x0 = settle(R, p, fat=fat) if start is None else start; r = 4 if n > 60 else 9; idx = np.r_[np.tile(np.arange(n - 1), r), 0]; Z = run(top[idx], cap[idx], x0, wind, carried(R, p, REST)[idx], PAR['hold'] if n > 60 else PAR['loop']); c = n - 1; use = 5 if r > 5 else 2; Z = Z[-(use * c + 1):-1].reshape(use, c, N * M, 3); print('   cycles differ by mm (95 %)', round(np.percentile(np.linalg.norm(Z[-1] - Z[0], axis=2), 95) * 1000, 1)); X = Z.mean(0); X = np.concatenate([X, X[:1]])
    else:
        t = np.arange(n) / FPS; T = t[-1]; lo = PAR['loose'] if end is not None else 0.; hk = lo + (PAR['hold'] - lo) * np.maximum(1 - ss(0, .30, t), ss(T - .40, T - .05, t) if end is not None else 0)          # stiff as it hangs in the stand, looser in between
        X = run(top, cap, start if start is not None else settle(R, p), wind, carried(R, p, REST), hk)
        if end is not None: m = min(12, n // 3); k = ss(0, 1, np.linspace(0, 1, m))[:, None, None]; print('   end gap mm', round(np.linalg.norm(X[-1] - end, axis=1).max() * 1000)); X[-m:] = X[-m:] * (1 - k) + end * k
    B = R[:, PEL] @ BR[PEL].T; L_ = np.einsum('nji,nvj->nvi', B, X - p[:, PEL][:, None]); s_ = 1.3 if mode == 'loop' else 1.0       # calm in the hip's own space
    if mode == 'loop': L_ = gf(L_[:-1], s_, axis=0, mode='wrap'); L_ = np.concatenate([L_, L_[:1]])
    else: L_ = gf(L_, s_, axis=0, mode='nearest'); L_[0] = np.einsum('ji,vj->vi', B[0], X[0] - p[0, PEL])
    X = np.einsum('nij,nvj->nvi', B, L_) + p[:, PEL][:, None]; return X
DEPTH = None
def depth(R, p, X):
    """The side outline of the solved mail against the bitmap (panel round 3, point 8): DEPTH = (times, heights as a part of the belt's height, factor per time and height, share taken from the front). The mail is drawn together or let out along y about a line
    near its front edge, smooth in height and time, and never nearer than 9 mm to a leg."""
    from scipy.interpolate import PchipInterpolator as Pc
    if DEPTH is None: return X
    tk, hk, KK, a = DEPTH; n = len(X); t = np.arange(n) / FPS; cap = colliders(R, p); Y = X.reshape(n, N, M, 3).copy(); kt = gf(Pc(tk, np.asarray(KK, float), axis=0)(np.clip(t, tk[0], tk[-1])), 1.0, axis=0, mode='nearest')
    for f in range(n):
        if np.abs(kt[f] - 1).max() < 1e-4: continue
        x = Y[f]; zb = x[:, 0, 2].mean(); z = np.clip(x[..., 2] / zb, 0, 1.02); k = Pc(hk, kt[f])(np.clip(z, hk[0], hk[-1])); g_ = np.linspace(.02, 1.02, 41); lo, hi = np.full(41, 1e9), np.full(41, -1e9); i = np.clip(((z - .02) / .025).round().astype(int), 0, 40); np.minimum.at(lo, i, x[..., 1]); np.maximum.at(hi, i, x[..., 1]); ok = lo < 1e8; lo, hi = np.interp(g_, g_[ok], lo[ok]), np.interp(g_, g_[ok], hi[ok]); lo, hi = gf(lo, 1.5, mode='nearest'), gf(hi, 1.5, mode='nearest'); c = np.interp(z, g_, lo + a * (hi - lo)); w = 1 - (1 - ss(0, .10, (x[:, :1, 2] - x[..., 2]) / zb)); x[..., 1] = c + (x[..., 1] - c) * (1 + (k - 1) * w)
        q = x[:, 1:].reshape(-1, 3)
        for _ in range(3):
            for m in cap[f]:
                p0, r0, p1, r1 = m[:3], m[3], m[4:7], m[7]; d = p1 - p0; s = np.clip((q - p0) @ d / max(d @ d, 1e-9), 0, 1)[:, None]; e = q - p0 - d * s; l = np.linalg.norm(e, axis=1); R_ = r0 + (r1 - r0) * s[:, 0] + .009; b = l < R_; q[b] += e[b] / l[b, None] * (R_ - l)[b, None]
        x[:, 1:] = q.reshape(N, M - 1, 3)
    return Y.reshape(X.shape)
ROWS = np.linspace(0, 1, 10) * (M - 1); RI = np.minimum(ROWS.astype(int), M - 2); RF = (ROWS - RI)[:, None]
def rows(X): X = X.reshape(X.shape[:-2] + (N, M, 3)); return (X[..., RI, :] * (1 - RF) + X[..., RI + 1, :] * RF).reshape(X.shape[:-3] + (600, 3))
import skirtfit as SF
MAIL = np.nonzero(part == PARTS.index('Skirt'))[0]; _f = F[part[F[:, 0]] == PARTS.index('Skirt')]; MODEL = SF.Model(V[MAIL], np.c_[W[MAIL][:, PEL], W[MAIL][:, SJ]], _f - MAIL[0], SJ, PEL, BR, Bp); assert (np.diff(MAIL) == 1).all()
def apart(X, start, gap=.035):
    """lying down: the front of the mail stays above its back (the solver knows no contact of the cloth with itself); each row, at the same place across, half up and half down"""
    n = len(X); Y = X.reshape(n, 60, -1, 3).copy(); front = np.arange(-11, 20) % 60; back = np.arange(19, 50)
    for f in range(start, n):
        u = min(1., (f - start + 1) / 3)
        for r in range(1, Y.shape[2]):
            a, b = Y[f, front, r], Y[f, back, r]; o, q = np.argsort(a[:, 0]), np.argsort(b[:, 0]); d = np.clip(gap - (a[:, 2] - np.interp(a[:, 0], b[q, 0], b[q, 2])), 0, .05); e = np.clip(gap - (np.interp(b[:, 0], a[o, 0], a[o, 2]) - b[:, 2]), 0, .05)
            t = np.clip(np.minimum(np.arange(31), np.arange(30, -1, -1)) / 6., 0, 1); Y[f, front, r, 2] += gf(d, 1.) * t * u * .6; Y[f, back, r, 2] = np.maximum(b[:, 2] - gf(e, 1.) * t * u * .4, np.minimum(b[:, 2], .010))
    return Y.reshape(X.shape)
def fit(R, p, X, loop=False, name=None):
    """the skirt joints that carry the game's mail along the solved cloth (skirtfit.py)"""
    X = rows(X); Ap = R[:, PEL] @ BR[PEL].T; Tp = p[:, PEL] - np.einsum('nab,b->na', Ap, Bp[PEL]); cap = colliders(R, p); A, T, S = SF.solve(MODEL, X, Ap, Tp, cap, loop)
    for _ in range(2 if name == 'Attack' else 0):          # the joints cannot follow the narrow mail of the cast all the way: aim past it by what is missing
        D = X - S; Q = D.reshape(len(D), 60, 10, 3); Q = (np.roll(Q, 1, 1) + 2 * Q + np.roll(Q, -1, 1)) / 4; Z = (Z if _ else X) + .8 * Q.reshape(D.shape); A, T, S = SF.solve(MODEL, Z, Ap, Tp, cap, loop, sweeps=3, init=(A, T), even=True)
    if name == 'Attack': print('   aimed past: off the cloth mm mean', (np.linalg.norm(S - X, axis=2).mean() * 1000).round(1))
    if name: np.savez(P / f'work/tmp/cloth_{name}.npz', X=X, A=A, T=T, Ap=Ap, Tp=Tp, cap=cap)
    R, p = R.copy(), p.copy(); R[:, SJ] = A @ BR[SJ]; p[:, SJ] = np.einsum('njab,jb->nja', A, Bp[SJ]) + T; return R, p
