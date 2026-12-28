"""Step 1f: the breeches: hips and two legs as one sheet; right leg torn off at mid thigh, left leg down to the knee and open at its outer front, tatters of random length, a few holes.
Pixels: x to his left, y forward, z above the floor (bind pose). Cloth = outer sheet and lining that meet at every edge."""
from geo import *; from sdf import *; import skel
OUT = Parts('cloth'); U = skel.U; HIP, W0 = skel.HIP, skel.WAIST; k0 = lambda n: skel.J[n] / U * [1, -1, 1]; hip, knee, ank = k0('hip'), k0('knee'), k0('ankle'); rng = np.random.default_rng(39)
def leg(z, s): t = (hip[2] - z) / (hip[2] - knee[2]); t2 = np.clip((knee[2] - z) / (knee[2] - ank[2]), 0, 1); a = np.clip(t, -1, 1); return s * (hip[0] + (knee[0] - hip[0]) * a + (ank[0] - knee[0]) * t2), hip[1] + (knee[1] - hip[1]) * a + (ank[1] - knee[1]) * t2
def teeth(n, amp, seed, lo=.25):
    """Hem: random tatters round the leg, as a function of the angle."""
    r = np.random.default_rng(seed); a = np.sort((np.arange(2 * n) + r.uniform(-.38, .38, 2 * n)) / (2 * n) * 2 * math.pi - math.pi); v = np.where(np.arange(2 * n) % 2, r.uniform(.45, 1, 2 * n), r.uniform(-lo, .15, 2 * n)) * amp; return lambda t: np.interp(t, np.r_[a - 2 * math.pi, a, a + 2 * math.pi], np.r_[v, v, v])
_r = np.random.default_rng(77); KZ, KZ2 = [np.sort(np.r_[42, _r.uniform(43, 78, 9), 80]) for _ in (0, 1)]; KA, KB = [_r.uniform(.02, .26, 11) * np.where(np.arange(11) % 2, 1, -.6) for _ in (0, 1)]        # torn edge of the open side
hemR, hemL = teeth(7, 7.0, 4), teeth(6, 7.5, 12)
def shape(detail):
    F = Field((-24, -20, 38), (24, 18, 111), .34 if detail else .5); X, Y, Z = np.meshgrid(*F.ax, indexing='ij'); d = np.full(X.shape, 9., 'f4')
    zz = [79, 84, 90, 96, 101, 104, 111]; a, b, c = np.interp(Z, zz, [13.4, 15.6, 16.6, 16.0, 14.0, 13.2, 12.4]), np.interp(Z, zz, [7, 9.4, 10.6, 11.2, 12.0, 11.4, 10.5]), np.interp(Z, zz, [8, 11.6, 13.2, 13.0, 11.6, 9.6, 8.4]); r = np.where(Y > 0, b, c); q = (np.abs(X / a) ** 2.4 + np.abs(Y / r) ** 2.4) ** (1 / 2.4); d = np.maximum((q - 1) * np.minimum(a, r) * .9, 81.5 - Z).astype('f4')
    for s in (1, -1):
        cx, cy = leg(Z, s); w = np.interp(Z, [42, 50, 62, 74, 86, 94], [6.9, 6.9, 7.3, 7.9, 8.3, 7.0]); f = np.interp(Z, [42, 50, 62, 74, 86, 94], [8.0, 7.8, 8.2, 9.2, 10.4, 9.0]); e = np.maximum((np.sqrt(((X - cx) / w) ** 2 + ((Y - cy) / f) ** 2) - 1) * w, Z - 92); d = smin(d, e.astype('f4'), 3.2)
    ax = [F.ax[0], F.ax[1], F.ax[2] * .33]; d += (.75 * lattice(ax, 4.6, 3) + .42 * lattice(ax, 2.3, 4)).astype('f4')                              # long folds that hang down
    F.d = d
    for q, w, dp in (([(-1, 11.5, 84), (-6, 11, 88), (-11, 9, 90)], 1.0, .7), ([(1, 11.5, 84), (6, 11, 88.5), (12, 9, 96)], 1.0, .7), ([(0, -13.6, 96), (0, -13.4, 88), (0, -11, 81)], 1.0, 1.5), ([(-3, -12, 82), (-8, -12, 80), (-13, -8, 82)], .9, .9), ([(3, -12, 82), (8, -12, 80), (13, -8, 82)], .9, .9), ([(4, 9, 60), (9, 9, 56), (15, 5, 57)], .8, .8), ([(5, -6, 56), (10, -7, 53), (15, -5, 55)], .8, .9)):
        p = tube(q, w, 24); e = p.fn(F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, :]); t = np.clip(1 - np.maximum(e, 0) / 1.6, 0, 1); F.d = (F.d + dp * t * t * (3 - 2 * t)).astype('f4')
    if detail: F.d += (.10 * lattice(F.ax, 1.2, 8)).astype('f4')
    v, f = F.mesh(); f = tri(f); L = v[:, 0] > 0; g = np.where(v[:, 1] > 2, 102.0, 106.4) - v[:, 2]
    for s, hem, base in ((1, hemL, 50.5), (-1, hemR, 70.5)):
        cx, cy = leg(v[:, 2], s); an = np.arctan2((v[:, 0] - cx) * s, v[:, 1] - cy); m = (v[:, 0] * s > 0); extra = np.where(np.abs(an) > 2.2, 1.5, 0) - np.where((an < -.6) & (an > -2.0), 2.0, 0) * (s > 0); gg = v[:, 2] - (base - hem(an) + extra)
        if s > 0:                                              # the open side: a tear from the hem up to 78, at the outer front
            wd = np.interp(v[:, 2], [44, 52, 62, 72, 78.5], [.78, .74, .60, .34, 0]); ed_ = np.where(an > .68, np.interp(v[:, 2], KZ, KA), np.interp(v[:, 2], KZ2, KB)); gg = np.minimum(gg, np.where(v[:, 2] < 78.5, (np.abs(an - .68) - wd - ed_ * np.minimum(1, wd * 4)) * 7.2, 9))
        g = np.where(m, np.minimum(g, gg), g)
    for c, r, sd, side in (((-9.6, 83.5), 1.9, 1., 1), ((-10.4, 88.0), 2.1, 2., -1), ((9.4, 66.0), 1.5, 3., -1)): e = np.hypot((v[:, 0] - c[0]) * 1.15, v[:, 2] - c[1]) - r * (1 + .3 * np.sin(3 * np.arctan2(v[:, 2] - c[1], v[:, 0] - c[0]) + sd)); g = np.minimum(g, np.where(v[:, 1] * side > 3, e, 9))
    return biggest(*clip(v, f, g)), g
W_ = lambda v: np.c_[v[:, 0] * U, -v[:, 1] * U, v[:, 2] * U]; turn = lambda m: (m[0], m[1][:, ::-1])
(hv, hf), _ = shape(True); (lv, lf), _ = shape(False); n = int(dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('n', 520)); sv, sf = thin(lv, lf, n, None, border=5, planar=False); print('borders', [(len(l), sv[l].mean(0).round(1).tolist()) for l in loops(sf)])
b = np.zeros(len(sv), bool); b[np.unique(edges1(sf))] = True; from scipy.sparse import coo_matrix
nm = normals(sv, sf); t = np.where(b, .0, .75); hm, _ = thick(hv, hf, .35); OUT.add('Breeches', turn((W_(hm[0]), hm[1])), turn((W_(sv), sf))); inn = W_(sv - nm * t[:, None]); OUT.add('Lining.breeches', *[(inn, sf)] * 2); OUT.save()
