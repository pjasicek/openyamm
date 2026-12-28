"""Hand-laid sculpting on a dense skin: soft grabs, rounded ridges and creases along paths. All lengths in the calls are centimetres (paths) and millimetres (w, h)."""
from limb import *
from scipy.spatial import cKDTree
class Clay:
    def __init__(s, v, f, J, trunk):
        s.v, s.f, s.J, s.trunk = v.copy(), f, J, trunk; s.E = edges(f); s.arm, s.leg = {}, {}; s.refresh()
        for k in 'LR':
            for D_, a, b, c, rm in ((s.arm, 'upperarm01', 'lowerarm01', 'wrist', .10), (s.leg, 'upperleg01', 'lowerleg01', 'foot', .13)): p0, p1, p2 = (J[x + '.' + k] for x in (a, b, c)); L = Limb([p0, (p0 + p1) / 2, p1, (p1 + p2) / 2, p2], (0, -1, 0), s.T, rmax=rm); L.La, L.Lb = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); L.sg = np.sign(L.b[len(L.b) // 2, 0]) * (1 if k == 'L' else -1); D_[k] = L
    def refresh(s): s.T = Tree(s.v, s.f); s.K = cKDTree(s.v); s.D = np.zeros(len(s.v))
    def bake(s, it=0): s.v = s.v + s.T.vn * s.D[:, None]; s.v = smooth(s.v, s.E, it, .5) if it else s.v; s.refresh()
    def hit(s, o, d):
        o = np.asarray(o, float); t, i, h = s.T.ray([o], d, 4.); return o + t[0] * np.asarray(d, float) if np.isfinite(t[0]) else s.T.near([o + np.asarray(d) * 1.])[2][0]
    def pt(s, k, p, sx):
        """F/B (x, z) seen from the front/back; S (y, z) from her side; A/L (share along the limb 0..2, degrees: 0 front, + outside); P (x, y, z) nearest"""
        if k in 'FB': g = -1 if k == 'F' else 1; return s.hit([p[0] * sx / 100 + 1.7e-4, g, p[1] / 100], (0, -g, 0))
        if k == 'S': return s.hit([sx, p[0] / 100, p[1] / 100], (-sx, 0, 0))
        if k == 'P': return s.T.near([[p[0] * sx / 100, p[1] / 100, p[2] / 100]])[2][0]
        L = (s.arm if k == 'A' else s.leg)['L' if sx > 0 else 'R']; x = np.array([p[0] * L.La if p[0] < 1 else L.La + (p[0] - 1) * L.Lb]); a = np.radians([p[1]]) * L.sg; q = L.point(x, a, L.R(x, a)); return s.T.near(q)[2][0]
    def stroke(s, k, pts, w, h, end=.35, both=True, sharp=False, n=60):
        """h > 0: rounded ridge, h < 0: crease; w half width"""
        for sx in ((1, -1) if both else (1,)):
            p = np.array([s.pt(k, q, sx) for q in pts]); c = spline(p, n) if len(p) > 1 else np.repeat(p, 2, 0); c, nn = s.T.near(c)[2], s.T.near(c)[4]; u = np.linspace(0, 1, len(c)); g = lambda x: np.interp(u, np.linspace(0, 1, np.size(x)), np.atleast_1d(x)) / 1e3; W_, H_ = g(w), g(h); nn = un(gaussian_filter(nn, (3, 0), mode='nearest')) if len(p) > 1 else nn; ids = np.unique(np.concatenate(s.K.query_ball_point(c, W_.max() * 1.8))).astype(int); d = np.linalg.norm(s.v[ids, None] - c[None], axis=2); i = (d / W_).argmin(1); x = d[np.arange(len(ids)), i] / W_[i]; al = (s.T.vn[ids] * nn[i]).sum(1); e = np.minimum(1, np.minimum(u, 1 - u) / max(end, 1e-3)) ** .7 if len(p) > 1 else np.ones(len(u)); r = np.clip(1 - x ** 2, 0, 1) ** 2 if H_.max() > 0 else (np.exp(-np.abs(x) ** 1.3 * 1.6) if sharp else np.exp(-1.4 * x ** 2)) * ss(1.8, 1.2, x); s.D[ids] += r * H_[i] * e[i] * ss(.0, .5, al)
    def grab(s, c, r, d, both=True):
        """moves a soft region: centre, radii, displacement in cm"""
        for sx in ((1, -1) if both else (1,)): q = (s.v - np.array(c) * [sx, 1, 1] / 100) / (np.array(r) / 100 * np.ones(3)); w = np.exp(-(q ** 2).sum(1) * 1.2); s.v = s.v + w[:, None] * np.array(d) * [sx, 1, 1] / 100
    def calm(s, c, r, it, both=True):
        for sx in ((1, -1) if both else (1,)): q = np.linalg.norm((s.v - np.array(c) * [sx, 1, 1] / 100) / (np.array(r) / 100 * np.ones(3)), axis=1); s.v = smooth(s.v, s.E, it, .5, ss(1., .5, q))
