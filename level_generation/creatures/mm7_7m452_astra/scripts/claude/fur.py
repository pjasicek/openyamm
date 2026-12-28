"""Shaggy wool for armholes and hem: a pelt of layered strips. Every strip is one piece from its root to an uneven edge of broad pointed tufts, and the next strip lies over its root, so there is no gap between tufts.
coat() returns the dense form for the bake (the same strips, covered with small locks) and the game mesh, so nothing has to be reduced and the outline agrees.
Tried and dropped: single tufts on a roll. In the game mesh thick ones look like stones, flat ones like leaves, sparse ones like claws on a sausage."""
from geo import *
import os
from scipy.ndimage import gaussian_filter1d
def coat(ctrl, surf, wfun, seed, wd, th, strips, step, close=True, lift=.004, conform=1., lean=0., fine=True, mid=None):
    """ctrl: line the wool follows; wd, th: width and height; strips: lower and upper layer, each (root across, height there, [(valley, tip across; height of valley, tip) for one or both sides]) with across -1..1 = edges of the pelt and heights as part of th; step: width of a tuft; lean: tufts slant along the line"""
    g = np.random.default_rng(seed); m = 'wrap' if close else 'nearest'; c = np.asarray(ctrl, float); c = spline(np.vstack([c, c[:1]]) if close else c, 400); Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; LEN = Ls[-1]; sm = lambda x, s: gaussian_filter1d(x, s, axis=0, mode=m)
    _, _, q, _, n = surf.near(c, 1.); n = un(sm(n, 20)) if mid is None else un((c - mid) * [1, 1, 0])      # a cut edge has no usable normal: there it is given from the middle of the body
    C0 = (sm(q, 11 if close else 2) if mid is None else c) + n * lift; T0 = un(np.gradient(np.vstack([C0[-3:-1], C0, C0[1:3]]), axis=0)[2:-2]) if close else un(np.gradient(C0, axis=0)); n = un(n - T0 * (n * T0).sum(1)[:, None]); B0 = np.cross(T0, n)
    wob = np.clip(1 + .10 * sm(g.normal(size=400), 12) / .20, .82, 1.22)
    if close: wob[-6:] = np.linspace(wob[-6], wob[0], 6)
    def at(u, a): u = np.mod(u, LEN) if close else np.clip(u, 0, LEN); return np.stack([np.interp(u, Ls, a[:, k]) for k in range(3)], -1) if a.ndim > 1 else np.interp(u, Ls, a)
    def put(u, x, h):
        """point of the pelt: u along the line, x across (-1..1), h height as part of th"""
        u, x, h = np.broadcast_arrays(np.asarray(u, float), np.asarray(x, float), np.asarray(h, float)); uc = u if close else np.clip(u, 0, LEN); k = at(uc, wob); lat = x * wd / 2 * k; N_ = un(at(uc, n)); p = at(uc, C0) + un(at(uc, B0)) * lat[..., None] + (0 if close else un(at(uc, T0)) * (u - uc)[..., None])
        if conform: d = surf.ray((p + N_ * .045).reshape(-1, 3), -N_.reshape(-1, 3), .11)[0].reshape(lat.shape); s = np.where(np.isfinite(d), .045 - d, -.030); p = p + N_ * (np.clip(s, -.034, .014) * conform * np.clip(np.abs(x) / .45, 0, 1))[..., None]
        return p + N_ * (h * th * k)[..., None]
    V, F, G_, o = [], [], [], 0
    def add(p, f, out, grp):
        nonlocal o; G_.append(np.full(len(p), grp)); f = np.asarray(f); nn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]).sum(0); f = f if nn @ out > 0 else f[:, ::-1]; V.append(p); F.append(f + o); o += len(p)
    def layer(xr, zz, zh, hr, sides, e, R, low):
        """one layer: tufts to one or both sides of a common root line; the lower layer is closed underneath between its two valley lines, the upper one by a floor that runs back into the wool"""
        k = len(e) - 1; mids = (e[1:] + e[:-1]) / 2; EDGE = []
        for q0, (xv, xt, hv, ht) in enumerate(sides):
            jv, jh = g.uniform(-.12, .30, k + 1), g.uniform(.8, 1.2, k + 1); sk = np.clip(lean + 1.0 * gaussian_filter1d(g.normal(0, .55, k), 1.2, mode=m) + g.normal(0, .15, k), -.5, .5); jt = np.where(g.random(k) < .36, g.uniform(-.70, -.40, k), g.uniform(-.20, .55, k))      # neighbours lean the same way, every third tuft stays short: no row of equal teeth
            if close: jv[-1], jh[-1] = jv[0], jh[0]
            jt = np.maximum(jt, np.maximum(jv[:-1], jv[1:]) - .78)      # a short tuft still ends beyond both its valleys, or the strip turns inside out there
            Q = put(e, xv + (xt - xv) * jv, hv * (jh if not low else 1)); L = xt + (xt - xv) * jt; T = put(mids + sk * np.diff(e), L, ht * g.uniform(.6, 1.5, k)); M = put(mids + sk * .4 * np.diff(e), xv + (L - xv) * .22, (hv * .72 + ht * .28) + .20); Fl = put(e, xv * .55, .22) if len(sides) > 1 else R;      # a strip with tufts on one side is closed on its own root line
            EDGE.append(Q); top = (0 if low else 5) + 0
            for i in range(k):
                out = un(at(mids[i], n)); pn = un(np.cross(Q[i + 1] - Q[i], T[i] - Q[i])); pn = pn if pn @ out > 0 else -pn; M[i] = M[i] + pn * max(0., .0040 - (M[i] - Q[i]) @ pn)      # the back of a tuft stands at least 4 mm over its floor
                add(np.array([R[i], R[i + 1], Q[i], Q[i + 1], M[i], T[i]]), [[0, 1, 4], [0, 4, 2], [1, 3, 4], [2, 4, 5], [4, 3, 5]], out, top); add(np.array([Q[i], Q[i + 1], T[i]]), [[0, 1, 2]], -out, 9)
                if not low: add(np.vstack([Q[i], Q[i + 1], Fl[[i + 1, i]]]), [[0, 1, 2], [0, 2, 3]], -out, 9)
            if not close and not low and len(sides) > 1:
                for i in (0, k): add(np.array([R[i], Q[i], Fl[i]]), [[0, 1, 2]], un(at(e[i], T0)) * (1 if i else -1), 11)
        if low:
            for i in range(k): add(np.array([EDGE[0][i], EDGE[0][i + 1], EDGE[1][i + 1], EDGE[1][i]]), [[0, 1, 2], [0, 2, 3]], -un(at(mids[i], n)), 10)
            if not close:
                for i in (0, k): add(np.array([EDGE[0][i], R[i], EDGE[1][i]]), [[0, 1, 2]], un(at(e[i], T0)) * (1 if i else -1), 11)
    for q1, (xr, hr, sides) in enumerate(strips):
        k = max(3, int(round(LEN / step))); w = np.exp(g.normal(0, .30, k)).clip(.6, 1.6); e = np.r_[0, np.cumsum(w)] / w.sum() * LEN; e = e + (g.uniform(0, LEN / k) if close else 0.); zz = g.uniform(.05, .20, k + 1) * np.where(np.arange(k + 1) % 2, 1, -1); zh = g.uniform(.84, 1.14, k + 1)
        if close: zz[-1], zh[-1] = zz[0], zh[0]
        layer(xr, zz, zh, hr, sides, e, put(e, xr + zz, hr * zh), q1 == 0)
    v, f = np.vstack(V), np.vstack(F); _, i_, j_ = np.unique(np.c_[np.round(v, 6), np.concatenate(G_)], axis=0, return_index=True, return_inverse=True); lv, lf = v[i_], j_.reshape(-1)[f]; low = (lv, lf, wfun(lv))
    if not fine or os.environ.get('FAST'): print('wool, game mesh only:', len(f)); return low, low
    hv, hf = v[f].reshape(-1, 3), np.arange(3 * len(f)).reshape(-1, 3)
    for _ in range(3): a, b, c_ = (hv[hf[:, i]] for i in range(3)); hv = np.stack([a, (a + b) / 2, (c_ + a) / 2, (a + b) / 2, b, (b + c_) / 2, (c_ + a) / 2, (b + c_) / 2, c_, (a + b) / 2, (b + c_) / 2, (c_ + a) / 2], 1).reshape(-1, 3); hf = np.arange(len(hv)).reshape(-1, 3)
    HV, HF, ho = [hv], [hf], len(hv); AR = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; nn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); tip = np.array([len(x) for x in V]); own = np.repeat(np.arange(len(V)), [len(x) for x in F]); six = tip[own] == 6
    k = int(AR[six].sum() / 3.2e-5); pick = g.choice(np.nonzero(six)[0], k, p=AR[six] / AR[six].sum()); bc = g.dirichlet([1, 1, 1], k); st = np.einsum('kj,kjd->kd', bc, v[f[pick]]); base = np.cumsum(np.r_[0, tip])[own[pick]]; aim = v[base + 5] - (v[base] + v[base + 1]) / 2; N1 = nn[pick]; d = un(aim - N1 * (aim * N1).sum(1)[:, None]); d = un(d + np.cross(N1, d) * g.normal(0, .22, k)[:, None]); e_ = np.cross(N1, d)
    al, be = np.linspace(0, 1, 8), np.array([-1., -.5, 0, .5, 1.]); ln, wt = g.uniform(.010, .019, k), g.uniform(.0030, .0052, k); W_ = np.interp(al, [0, .35, .75, 1], [.6, 1., .6, .04]); cu = g.uniform(-.25, .25, k); st = st - d * (ln * .75)[:, None]      # a lock starts behind its point, so the root line in the middle is covered too
    pt = st[:, None, None] + d[:, None, None] * (al[None, :, None, None] * ln[:, None, None, None]) + e_[:, None, None] * ((W_[None, :, None] * be[None, None] * wt[:, None, None] / 2) + cu[:, None, None] * ln[:, None, None] * al[None, :, None] ** 2)[..., None] + N1[:, None, None] * ((1 - be[None, None] ** 2) * .0016 * W_[None, :, None] + .0014 * np.sin(np.pi * al[None, :, None] * .8) - .0006)[..., None]
    i, j = np.arange(7)[:, None] * 5, np.arange(4)[None]; q_ = tri(np.stack([i + j, i + j + 1, i + 6 + j, i + 5 + j], -1).reshape(-1, 4)); p0 = pt[0].reshape(-1, 3); s_ = np.cross(p0[q_[:, 1]] - p0[q_[:, 0]], p0[q_[:, 2]] - p0[q_[:, 0]]).sum(0) @ N1[0] > 0; q_ = q_ if s_ else q_[:, ::-1]
    HV.append(pt.reshape(-1, 3)); HF.append((q_[None] + np.arange(k)[:, None, None] * 40).reshape(-1, 3) + ho); hv, hf = np.vstack(HV), np.vstack(HF); print('wool: game mesh', len(f), 'triangles, dense', len(hf), 'with', k, 'locks, length', round(float(LEN), 3)); return (hv, hf, wfun(hv)), low
