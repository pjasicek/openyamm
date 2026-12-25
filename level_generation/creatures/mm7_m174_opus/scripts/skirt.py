"""The hanging dress and the front cloth on it, without a cloth solver (25 December, after the user's review): the stand's own cloth is carried by the hips, hangs upright, and every pleat is pushed outwards by the
legs. How far is ONE smooth field d(frame, row, column) for the whole clip: a heavy strip that resists bending, hangs by its weight, pulls its neighbours along and moves smoothly in time, and lies nowhere inside a
leg (a convex problem with a lower bound, solved by splitting). So no pleat can break into a kink and nothing can shake. Lengths along the pleats are kept; over a shoe the hem rides up. Used by sim.py."""
import os; import numpy as np; import scipy.sparse as sp
E = lambda k, v: float(os.environ.get('SK_' + k, v))
BEND, HOOP, TIME, TIME2, HOLD, GAP = E('BEND', .035), E('HOOP', .018), E('TIME', .0010), E('TIME2', 4e-7), E('HOLD', .05), E('GAP', .012)
def yaw(Q): a = np.arctan2(Q[:, 1, 0], Q[:, 0, 0]); c, s = np.cos(a), np.sin(a); o = np.zeros_like(Q); o[:, 0, 0], o[:, 0, 1], o[:, 1, 0], o[:, 1, 1], o[:, 2, 2] = c, -s, s, c, 1; return o
def d1(n, h): return sp.diags([-1 / h, 1 / h], [0, 1], (n - 1, n))
def ring(n): return sp.csr_matrix((np.r_[-np.ones(n), np.ones(n)], (np.r_[np.arange(n), np.arange(n)], np.r_[np.arange(n), (np.arange(n) + 1) % n])), (n, n))
def field(low, s, dx, loop, fix=2, rounds=250, bend=BEND, hoop=HOOP, time=TIME, time2=TIME2):
    """Smallest-energy field over the bound `low` (frames, rows, columns); s: length along the pleat at each row, dx: distance between columns at each row; the first `fix` rows stay 0."""
    F, R, C = low.shape; h = np.diff(s); m = np.r_[h[0] / 2, (h[1:] + h[:-1]) / 2, h[-1] / 2]; I = sp.identity; G = d1(R, h); D2 = sp.diags(1 / ((h[1:] + h[:-1]) / 2)) @ d1(R - 1, np.ones(R - 2)) @ G; T_ = (s[-1] - (s[1:] + s[:-1]) / 2) + .03
    Kr = G.T @ sp.diags(T_ * h) @ G + bend * D2.T @ sp.diags(m[1:-1]) @ D2 + HOLD * sp.diags(m); Ku = ring(C); Ku = Ku.T @ Ku; Mu = Ku @ Ku
    # the energy falls apart into waves in time and around the body: one small system in the rows for each pair
    lc, Uc = np.linalg.eigh(Ku.toarray())
    if F == 1: lt, Ut = np.zeros(1), np.ones((1, 1))
    else: A = ring(F) if loop else d1(F, np.ones(F - 1)); B_ = A @ A if loop else d1(F - 1, np.ones(F - 2)) @ A; lt, Ut = np.linalg.eigh((time * 900 * (A.T @ A) + time2 * 810000 * (B_.T @ B_)).toarray())
    rho = 6.; D = np.arange(R); S = np.tile(Kr.toarray(), (F, C, 1, 1)); S[..., D, D] += hoop * lc[None, :, None] * (m / dx ** 2) + hoop * .0015 * lc[None, :, None] ** 2 * (m / dx ** 4) + (lt[:, None, None] + rho) * m
    S = np.linalg.inv(S[..., fix:, fix:]); b = low[:, fix:]; M = m[None, fix:, None]; z = np.maximum(0, b); u = np.zeros_like(z)
    for _ in range(rounds): q = np.einsum('tk,trc,cl->klr', Ut, rho * M * (z - u), Uc, optimize=True); x = np.einsum('tk,klr,cl->trc', Ut, np.einsum('klrs,kls->klr', S, q), Uc, optimize=True); z = np.maximum(x + u, b); u += x - z
    o = np.zeros(low.shape); o[:, fix:] = x; return o, float(np.maximum(b - x, 0).max() * 1000)
def legs(R, p, NM):
    """Thighs, calves, feet up to the ball; the front leg's thigh and calf repeated towards the middle, so that one knee carries the whole front."""
    j = lambda n: p[:, NM.index(n)]; r = lambda P_, h: np.c_[P_, np.full(len(P_), h)]; o = []
    for s in 'LR':
        a, k, f, t = (j(f'B_{s}_{x}') for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); d = t - f; g = 1 if s == 'R' else -1
        for q in (0, .05, .10, .15, .20): e = np.array([g * q, 0, 0]); o += [np.c_[r(a + e, .086), r(k + e, .080)], np.c_[r(k + e, .080), r(f + e * .6 + [0, 0, .03], .072)]]
        o.append(np.c_[r(f - d * .30, .062), r(t + d * .25, .054)])
    return np.stack(o, 1)
def bound(X, o, cap):
    """How far each point must go along its own direction o to leave every capsule (frames, points); -9 where none is in the way."""
    out = np.full(X.shape[:2], -9.)
    for c in range(cap.shape[1]):
        A, B = cap[:, c, None, :3], cap[:, c, None, 4:7]; ab = B - A; cc = (ab ** 2).sum(-1); w = X - A; b = (o * ab).sum(-1); d = (w * o).sum(-1); e = (w * ab).sum(-1); oo = (o * o).sum(-1); t = np.clip((e * oo - b * d) / np.maximum(cc * oo - b * b, 1e-6), 0, 1); r = cap[:, c, None, 3] + (cap[:, c, None, 7] - cap[:, c, None, 3]) * t + GAP; m = w - ab * t[..., None]; al = (m * o).sum(-1); la = (m ** 2).sum(-1) - al ** 2; hit = la < r * r; out = np.where(hit, np.maximum(out, np.sqrt(np.maximum(r * r - la, 0)) - al), out)
    return out
def dress(X0, ref, R, p, loop, NM, shoe, nz, nu, trail=None, wind=0., F0=None):
    """X0: the stand's dress (rows, columns), ref: (rotation, place) of the hips there; R, p the clip; shoe: the shoes' points per frame; trail: extra way back per frame and point. F0: the front cloth's points in the
    stand; returns dress and front cloth, (frames, points, 3)."""
    F = len(R); h = NM.index('B_Pelvis'); X0 = X0.reshape(nz, nu, 3).astype(float); Q = R[:, h] @ ref[0].T; Qy = yaw(Q); o0 = X0 - [0, -.043, 0]; o0[..., 2] = 0; o0 /= np.linalg.norm(o0, axis=2)[..., None]; o0 = np.broadcast_to(o0[-3], X0.shape)
    seg = np.linalg.norm(np.diff(X0, axis=0), axis=2); s = np.r_[0, np.cumsum(seg.mean(1))]; dx = np.linalg.norm(np.roll(X0, -1, 1) - X0, axis=2).mean(1); a = np.clip((s - s[1]) / (s[5] - s[1]), 0, 1); a = a * a * (3 - 2 * a); lean = np.clip((s - s[1]) / (s[-1] - s[1]), 0, 1)
    def carried(Y0, a_): d = Y0 - ref[1]; return p[:, h][:, None] + (1 - a_)[None, :, None] * np.einsum('fab,nb->fna', Q, d) + a_[None, :, None] * np.einsum('fab,nb->fna', Qy, d)
    B = carried(X0.reshape(-1, 3), np.repeat(a, nu)); o = np.einsum('fab,nb->fna', Qy, o0.reshape(-1, 3)); B[..., 1] += wind * np.repeat(lean ** 1.4, nu)
    if trail is not None: B[..., 1] += trail
    cap = legs(R, p, NM); zr = np.repeat(X0[-1, :, 2][None], F, 0); d = np.zeros((F, nz, nu)); X = B.copy()
    for it in range(4):
        low = bound(np.concatenate([B[..., :2], X[..., 2:]], 2), o, cap).reshape(F, nz, nu); low[:, :2] = -9; low = np.minimum(low, .60); d, left = field(low, s, dx, loop)
        Y = (B + o * d.reshape(F, -1)[..., None]).reshape(F, nz, nu, 3); hz = np.linalg.norm(np.diff(Y[..., :2], axis=1), axis=3); dz = np.sqrt(np.maximum(seg[None] ** 2 - hz ** 2, (.25 * seg[None]) ** 2)); top = Y[:, 1, :, 2]; z = top[:, None] - np.concatenate([np.zeros((F, 1, nu)), np.cumsum(dz[:, 1:], 1)], 1)      # rows from the second down
        hem = z[:, -1]; want = np.maximum(hem - .03, zr); H = Y[:, -1]; oh = o.reshape(F, nz, nu, 3)[:, -1]; lift = np.full((F, nu), -9.)
        for f in range(F): w = shoe[f][:, None, :2] - H[f][None, :, :2]; al = (w * oh[f][None, :, :2]).sum(2); la = np.abs(w[..., 0] * oh[f][None, :, 1] - w[..., 1] * oh[f][None, :, 0]); m = (al > -.06) & (al < .06) & (la < .045) & (shoe[f][:, None, 2] < .26); lift[f] = np.where(m, shoe[f][:, None, 2], -9).max(0) + .012
        need = np.maximum(lift - want, 0); e = smooth_over(need, loop); want = want + e
        k = (top - want) / (top - hem); Y[:, 1:, :, 2] = top[:, None] + (z - top[:, None]) * k[:, None]; X = Y.reshape(F, -1, 3)
    print(f'   dress: still inside a leg, most {left:.1f} mm; hem lifted most {e.max() * 1000:.0f} mm; pushed most {d.max() * 1000:.0f} mm; pleats shortened or stretched {k.min():.2f} .. {k.max():.2f}')
    if F0 is None: return X, None
    # the front cloth moves with the same field, read at its own height and side
    n = len(F0); ro = np.interp(-F0[:, 2], -X0[..., 2].mean(1), np.arange(nz)); an = lambda v: np.arctan2(v[..., 0], -(v[..., 1] + .043)); th0 = an(X0[-3]); od = np.argsort(th0); co = np.interp(an(F0), th0[od], np.arange(nu)); r0 = np.clip(ro.astype(int), 0, nz - 2); fr = ro - r0; c0 = np.clip(co.astype(int), 0, nu - 2); fc = co - c0; D = (X - X0.reshape(-1, 3)[None]).reshape(F, nz, nu, 3)
    # smooth across the pleats, so that the sheet keeps its own flat shape
    from scipy.ndimage import gaussian_filter1d; D = gaussian_filter1d(D, 1.5, axis=2, mode='wrap'); Dd = D[:, :, od]; S = sum(Dd[:, r0 + i, c0 + j] * ((fr if i else 1 - fr) * (fc if j else 1 - fc))[None, :, None] for i in (0, 1) for j in (0, 1)); 
    # a flat sheet: at every height one straight line across, in front of every pleat under it
    x, q = F0[:, 0] / .12, (F0[:, 2] - F0[:, 2].min()) / np.ptp(F0[:, 2]) * 2 - 1; L = np.polynomial.legendre.legvander(q, 5); A = np.concatenate([L, L * x[:, None]], 1); Ax = L; pin = 1 + 30 * (q > .9)
    lsq = lambda M: np.linalg.solve(M.T @ (M * pin[:, None]) + 1e-6 * np.eye(M.shape[1]), (M * pin[:, None]).T); Py, Px = lsq(A), lsq(Ax); y = S[..., 1].copy(); t = y.copy()
    for _ in range(40): fit = (A @ (Py @ t.T)).T; t = np.minimum(fit, y)
    S = np.stack([(Ax @ (Px @ S[..., 0].T)).T, fit - .002, (Ax @ (Px @ S[..., 2].T)).T], 2); return X, F0[None] + S
def smooth_over(b, loop):
    """Smooth surface over a bump map (frames, columns): the least-energy cover, a column's width of two or three and two frames wide."""
    F, C = b.shape
    if not (b > 0).any(): return np.zeros_like(b)
    A = ring(F) if loop else d1(F, np.ones(F - 1)); U = ring(C); lc, Uc = np.linalg.eigh((6. * U.T @ U + 4 * (U.T @ U) @ (U.T @ U)).toarray()); lt, Ut = np.linalg.eigh((8. * A.T @ A).toarray()); S = 1 / (lt[:, None] + lc[None] + 6); q = np.maximum(b, 0); z = q.copy(); u = np.zeros_like(z)
    for _ in range(300): x = Ut @ (S * (Ut.T @ (5 * (z - u)) @ Uc)) @ Uc.T; z = np.maximum(x + u, q); u += x - z
    return np.maximum(z, 0).reshape(F, C)
