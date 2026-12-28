"""Wool as one thick soft roll, as on the native bitmap (armholes and hem): the game mesh is the roll itself with a softly uneven outline, the dense form the same roll covered with modelled curls.
Replaces fur.py: its strips of pointed tufts read as rows of saw teeth."""
from geo import *
import os
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
def gridf(R, S): i = np.arange(R - 1)[:, None] * S; s = np.arange(S)[None]; t = (s + 1) % S; return np.stack([i + s, i + t, i + S + t, i + S + s], -1).reshape(-1, 4)
def roll(ctrl, surf, wfun, seed, half, high, sink, step, sides, close=True, conform=1., mid=None, curl=.0085, amp=.0034, bump=.10, out=0., thin=None):
    """ctrl: line the roll follows; half: half its width across; high, sink: how far it stands over the line and reaches below; step: length of a ring of the game mesh; sides: corners of its section;
    mid: axis for a cut edge (there the outward direction is radial); curl: radius of a wool curl, amp its height; bump: unevenness of the outline; thin: (z low, z high, share): the roll gets thinner towards the armpit, as on the bitmap"""
    g = np.random.default_rng(seed); m = 'wrap' if close else 'nearest'; c = np.asarray(ctrl, float); c = spline(np.vstack([c, c[:1]]) if close else c, 400); Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; LEN = Ls[-1]; sm = lambda x, s: gaussian_filter1d(x, s, axis=0, mode=m)
    _, _, q, _, n = surf.near(c, 1.); n = un(sm(n, 22)) if mid is None else un((c - mid) * [1, 1, 0]); C0 = (sm(q, 12 if close else 2) if mid is None else c) + n * out; T0 = un(np.gradient(np.vstack([C0[-3:-1], C0, C0[1:3]]), axis=0)[2:-2]) if close else un(np.gradient(C0, axis=0)); n = un(n - T0 * (n * T0).sum(1)[:, None]); B0 = np.cross(T0, n)
    k_ = g.integers(int(LEN / .085), int(LEN / .034) + 2, 9); j_ = g.integers(-2, 3, 9); ph = g.uniform(0, 2 * np.pi, 9); am = g.uniform(.5, 1, 9); am = am / np.sqrt((am ** 2).sum() / 2)
    def at(u, a): u = np.mod(u, LEN) if close else np.clip(u, 0, LEN); return np.stack([np.interp(u, Ls, a[:, k]) for k in range(3)], -1)
    def wavy(u, p): return 1 + bump * sum(a * np.cos(2 * np.pi * k * u / LEN + j * p + h) for a, k, j, h in zip(am, k_, j_, ph))
    def skin(u, p, extra=0.):
        """point of the roll; p: angle round the section, 90 deg = top"""
        u, p = np.broadcast_arrays(np.asarray(u, float), np.asarray(p, float)); cp, sp = np.cos(p), np.sin(p); w = wavy(u, p) * (1 if thin is None else thin[2] + (1 - thin[2]) * ss(thin[0], thin[1], at(u, C0)[..., 2])); e = 1. if close else np.clip(np.minimum(u, LEN - u) / .007, 0, 1) ** .5 * .28 + .72
        lat = np.sign(cp) * np.abs(cp) ** .85 * half * w * e; h = np.where(sp > 0, sp * high * w, sp * sink) * e; N_, B_ = un(at(u, n)), un(at(u, B0)); q_ = at(u, C0) + B_ * lat[..., None]
        if conform: d = surf.ray((q_ + N_ * .05).reshape(-1, 3), -N_.reshape(-1, 3), .12)[0].reshape(lat.shape); s = np.clip(np.where(np.isfinite(d), .05 - d, -.024), -.024, .012); q_ = q_ + N_ * (s * conform * np.clip(1.15 - np.maximum(sp, 0), 0, 1) * np.abs(cp))[..., None]
        o = un(B_ * (cp / half)[..., None] + N_ * (sp / np.where(sp > 0, high, sink))[..., None]); return q_ + N_ * h[..., None] + o * np.asarray(extra)[..., None]
    def mesh(uu, pp, extra=0.):
        v = skin(uu[:, None], pp[None], extra); a, b = v.shape[:2]; f = gridf(a, b); i = np.arange(b); j = (i + 1) % b; V = v.reshape(-1, 3)
        if close: f = np.vstack([f, np.stack([(a - 1) * b + i, (a - 1) * b + j, j, i], 1)])
        t = tri(f)
        if not close: V = np.vstack([V, v[0].mean(0), v[-1].mean(0)]); z = a * b; t = np.vstack([t, np.stack([0 * i + z, j, i], 1), np.stack([0 * i + z + 1, (a - 1) * b + i, (a - 1) * b + j], 1)])
        ce = np.vstack([np.repeat(v.mean(1), b, 0), V[a * b:]]); body = (t < a * b).all(1); nn = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); t = t if (nn[body] * (V[t[body]].mean(1) - ce[t[body, 0]])).sum() > 0 else t[:, ::-1]; return V, t
    r = max(4, int(round(LEN / step))); uu = np.linspace(0, LEN, r, endpoint=False) + (g.uniform(-.16, .16, r) * LEN / r) if close else np.linspace(0, LEN, r + 1); pp = np.pi / 2 + np.linspace(0, 2 * np.pi, sides, endpoint=False) + (np.pi / sides if sides % 2 == 0 else 0); lv, lf = mesh(uu, pp, amp * .55); low = (lv, lf, wfun(lv))
    if os.environ.get('FAST'): print('roll, game mesh only:', len(lf)); return low, low
    per = np.pi * (half + (high + sink) / 2); nu, nt = int(LEN / .0011), int(per / .0011); uu = np.linspace(0, LEN, nu, endpoint=not close); pp = np.linspace(0, 2 * np.pi, nt, endpoint=False); U, S_ = np.meshgrid(uu, pp * per / (2 * np.pi), indexing='ij')
    pts = np.stack([g.uniform(0, LEN, 60000), g.uniform(0, per, 60000)], 1); cell = {}; keep = []                                      # curls sit irregularly, none closer than 1.25 radii to the next
    for q_ in pts:
        a, b = int(q_[0] / curl), int(q_[1] / curl)
        if all((q_[0] - z[0]) ** 2 + (q_[1] - z[1]) ** 2 > (1.25 * curl) ** 2 for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for z in cell.get((a + i, b + j), ())): cell.setdefault((a, b), []).append(q_); keep.append(q_)
    keep = np.array(keep); nc = len(keep); wr = [(0, s) for s in (-per, 0, per)] if not close else [(s, t) for s in (-LEN, 0, LEN) for t in (-per, 0, per)]; allc = np.vstack([keep + w for w in wr]); idx = np.tile(np.arange(nc), len(wr)); R = curl * g.uniform(.85, 1.35, nc); turns = g.uniform(1.1, 1.9, nc) * g.choice([-1, 1], nc); a0 = g.uniform(0, 6.28, nc); el = g.uniform(.7, 1., nc); dr = g.uniform(0, 3.14, nc); hh = g.uniform(.7, 1.25, nc)
    d, ii = cKDTree(allc).query(np.stack([U.ravel(), S_.ravel()], 1), k=4); H = np.full(U.size, -.45)
    for k in range(4):
        z = np.stack([U.ravel(), S_.ravel()], 1) - allc[ii[:, k]]; c_ = idx[ii[:, k]]; x = z[:, 0] * np.cos(dr[c_]) + z[:, 1] * np.sin(dr[c_]); y = (-z[:, 0] * np.sin(dr[c_]) + z[:, 1] * np.cos(dr[c_])) / el[c_]; rr = np.hypot(x, y) / R[c_]; an = np.arctan2(y, x)
        dome = np.sqrt(np.clip(1 - rr ** 2, 0, 1)) * hh[c_]; groove = .5 + .5 * np.cos(2 * np.pi * np.abs(turns[c_]) * 1.5 * rr + np.sign(turns[c_]) * an + a0[c_]); fine = .10 * np.cos(an * 9 + rr * 14 + a0[c_]); H = np.maximum(H, np.where(rr < 1, dome * (.72 + .42 * groove + fine) - .25 * rr ** 2, -.45))
    hv, hf = mesh(uu, pp, (H * amp).reshape(U.shape)); print('roll: game mesh', len(lf), 'dense', len(hf), 'curls', nc, 'length', round(float(LEN), 3)); return (hv, hf, wfun(hv)), low
