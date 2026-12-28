"""The eyelids: the skin over the eyeball is cut away and a clean almond with a thick edge is sewn into the hole.
socket(v, f, eye centre, side, n) -> v, f of the skin with its lids. Used by low.py (game mesh) and boards.py (detailed mesh)."""
import math, numpy as np
O_ = np.array([0, -.052, .028]); R1 = .0185
def almond(n):
    q = np.linspace(0, 1, n // 2 + 1); q = .5 - .5 * np.cos(math.pi * q); up = np.c_[26. + 32.5 * q, 1754 + 3.0 * q + 22 * q * (1 - q)]; lo = np.c_[26. + 32.5 * q, 1754 + 3.0 * q - 21 * q * (1 - q)][::-1]; p = np.vstack([up, lo[1:-1]]) / 1e3; p[:, 1] += O_[2]; return p
def ball(g, r, ce, sg): x = g[:, 0] - abs(ce[0]); z = g[:, 1] - ce[2]; s = np.hypot(x, z); k = np.minimum(1, R1 * .985 / np.maximum(s, 1e-9)); x, z = x * k, z * k; v = np.stack([x, -np.sqrt(np.maximum(R1 ** 2 - x * x - z * z, 0)), z], 1); return v / np.linalg.norm(v, axis=1)[:, None] * r * [sg, 1, 1] + ce
def scraps(v, f, ce):
    """drops loose pieces of skin that lie wholly at the eye"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.vstack([f[:, :2], f[:, 1:]]); n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), False); far = np.zeros(n); np.maximum.at(far, lab[f[:, 0]], np.linalg.norm(v[f[:, 0]] - ce, axis=1)); return f[far[lab[f[:, 0]]] > .06]
def socket(v, f, ce, sg, n=14, cut=.0075):
    from tear import border, compact, clip, biggest
    v = np.asarray(v, float); f = np.asarray(f, int); A = almond(n); m = len(A); B = almond(96); pc = np.array([.0425, 1.7560 + O_[2]]); q = np.c_[v[:, 0] * sg, v[:, 2]]
    near = (np.linalg.norm(v - ce, axis=1) < .060) & (v[:, 1] < ce[1] + .012); i = np.flatnonzero(near); dd = np.linalg.norm(q[i, None] - B[None], axis=2).min(1); x, z = q[i].T; X, Z = B.T; X2, Z2 = np.roll(X, -1), np.roll(Z, -1); ins = (((Z[None] > z[:, None]) != (Z2[None] > z[:, None])) & (x[:, None] < (X2 - X)[None] * (z[:, None] - Z[None]) / np.where(np.abs(Z2 - Z) < 1e-12, 1e-12, Z2 - Z)[None] + X[None])).sum(1) % 2 == 1
    lim = cut * (1 + .30 * np.clip((x - .045) / .012, 0, 1)); D = np.full(len(v), 1.); D[i] = np.where(ins, -dd, dd) - lim
    v, keep = clip(v, f, D); keep = scraps(v, np.array(keep), ce)
    # points that nearly fall together on the cut are welded
    bl = np.unique(np.concatenate(border(keep))); bl = bl[np.linalg.norm(v[bl] - ce, axis=1) < .05]; mp = np.arange(len(v)); eps = .0016 if len(v) < 40000 else .0002
    for a_ in range(len(bl)):
        if mp[bl[a_]] != bl[a_]: continue
        for b_ in bl[a_ + 1:]:
            if mp[b_] == b_ and np.linalg.norm(v[bl[a_]] - v[b_]) < eps: mp[b_] = bl[a_]
    keep = mp[keep]; keep = keep[(keep[:, 0] != keep[:, 1]) & (keep[:, 1] != keep[:, 2]) & (keep[:, 0] != keep[:, 2])]; v, keep = compact(v, keep); keep = np.array(keep)
    loops = [np.array(l) for l in border(keep) if np.linalg.norm(v[np.array(l)].mean(0) - ce) < .04]; size = [np.linalg.norm(np.diff(v[l], axis=0), axis=1).sum() for l in loops]; L = loops[int(np.argmax(size))]; print('   socket, rims', np.round(np.array(size) * 1e3).astype(int).tolist(), 'mm')
    d = A - pc; l_ = np.linalg.norm(d, axis=1)[:, None]; rows = [ball(pc + d * (1 + g / l_), r, ce, sg) for g, r in ((0, R1 - .0015), (0, R1 + .0020), (.0026, R1 + .0030), (.0056, R1 + .0022))]; N = len(v); V = np.vstack([v] + rows); F = [[N + k * m + i, N + k * m + (i + 1) % m, N + (k + 1) * m + (i + 1) % m, N + (k + 1) * m + i] for k in range(3) for i in range(m)]
    F = [[a, b, c] for a, b, c, e in F] + [[a, c, e] for a, b, c, e in F]; R = N + 3 * m + np.arange(m); ang = lambda I: np.unwrap(np.arctan2(V[I][:, 2] - pc[1], (V[I][:, 0] * sg - pc[0]) * .75)); a0, a1 = ang(R), ang(L)
    if a0[-1] < a0[0]: R = R[::-1]; a0 = ang(R)
    if a1[-1] < a1[0]: L = L[::-1]; a1 = ang(L)
    s = np.argmin(np.abs(np.angle(np.exp(1j * (a1 - a0[0]))))); L = np.roll(L, -s); a1 = ang(L); a1 += 2 * math.pi * round((a0[0] - a1[0]) / 2 / math.pi); i = j = 0; nr, nl = len(R), len(L); P = lambda I, k: V[I[k % len(I)]]
    while i < nr or j < nl:                                     # sews the two rings: the shorter diagonal first, never far ahead in angle
        A0 = a0[i + 1] if i + 1 < nr else a0[0] + 2 * math.pi; A1 = a1[j + 1] if j + 1 < nl else a1[0] + 2 * math.pi; go = j >= nl or (i < nr and (np.linalg.norm(P(R, i + 1) - P(L, j)) + 2e-2 * A0 < np.linalg.norm(P(R, i) - P(L, j + 1)) + 2e-2 * A1))
        if go: F.append([R[i % nr], R[(i + 1) % nr], L[j % nl]]); i += 1
        else: F.append([R[i % nr], L[(j + 1) % nl], L[j % nl]]); j += 1
    F = np.array(F); n_l = 6 * m; nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V[F].mean(1); out = c - ce
    e0 = (F < N + 2 * m).all(1) & (F >= N).all(1); mid = np.array([pc[0] * sg, ce[1] - R1, pc[1]]); ref = np.where(e0[:, None], mid - c, out); fl = (nn * ref).sum(1) < 0; fl[n_l:] = nn[n_l:, 1].sum() > 0; F[fl] = F[fl][:, ::-1]; a, b = compact(V, np.vstack([keep, F])); return a, np.array(b)
