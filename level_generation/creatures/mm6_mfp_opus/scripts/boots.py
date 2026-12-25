"""Step 1d: high boots with pointed toe and thin heel, and the gold chevron bands at the knee. Shaft measured on the leg, foot from hand-set rings. Writes work/boots.npz; low.py uses the same functions."""
from suit import *
from scipy.interpolate import PchipInterpolator as PC
LEATHER, SOLE, GOLD = (.17, .165, .175), (.10, .10, .11), (.80, .58, .24)
# foot rings: front/top point (forward, height), back/bottom point, half width, side shift, squareness
FOOT = np.array([[.0385, .176, -.0315, .170, .0265, .000, 2.0], [.040, .158, -.0385, .147, .0285, .000, 2.0], [.0455, .139, -.0560, .124, .0310, .001, 2.0], [.0545, .117, -.0660, .101, .0330, .002, 2.0], [.0645, .096, -.0520, .080, .0340, .003, 2.1], [.0745, .079, -.0150, .0610, .0335, .004, 2.2],
    [.0850, .064, .0180, .0415, .0350, .006, 2.4], [.0960, .0525, .0450, .0205, .0395, .008, 2.7], [.1090, .0435, .0700, .0055, .0430, .009, 2.8], [.1260, .0355, .0980, .0012, .0410, .008, 2.7], [.1440, .0280, .1280, .0008, .0310, .005, 2.5], [.1600, .0205, .1510, .0015, .0190, .002, 2.3], [.1715, .0120, .1690, .0050, .0065, .001, 2.1]])
class Boot:
    def __init__(s, k, sx):
        s.k, s.sx = k, sx; kn, an = J['lowerleg01.' + k], J['foot.' + k]; s.kn, s.an = kn, an; toe = J['toe2-1.' + k] - an; s.fw = un(np.array([toe[0] * .8, toe[1], 0])); s.sd = np.array([-s.fw[1], s.fw[0], 0]); s.sd = s.sd * np.sign(s.sd[0]) * sx
        zz = np.linspace(.655, .185, 24); m = (bv[:, 0] * sx > 0) & (ba[:, 2] > .5); rows = []
        for z in zz:
            q = bv[m & (np.abs(bv[:, 2] - z) < .008)]; d = q - s.org(z); f, l = d @ s.fw, d @ s.sd; o = .0040 + .0010 * ss(.45, .30, z); rows.append([f.max() + o, z, f.min() - o, z, (l.max() - l.min()) / 2 + o, (l.max() + l.min()) / 2, 2.0])
        R = np.array(rows); R[:, [0, 2, 4, 5]] = gaussian_filter(R[:, [0, 2, 4, 5]], (1.2, 0), mode='nearest'); s.Q = np.vstack([R, FOOT]); u = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff((s.Q[:, :2] + s.Q[:, 2:4]) / 2, axis=0).T), .004))]; s.U = u / u[-1]; s.QF = PC(s.U, s.Q); s.usole = s.U[24 + 7]
    def org(s, z):
        z = np.asarray(z, float); t = np.clip((z - s.an[2] - .02) / (s.kn[2] - s.an[2]), 0, 1.3)[..., None]; return s.an * [1, 1, 0] + t * (s.kn - s.an) * [1, 1, 0] * ss(0, .1, t)
    def u(s, z): q = np.linspace(0, 1, 3000); return np.interp(-np.asarray(z, float), -s.QF(q)[:, 1], q)
    def pt(s, u, ph, off=0.):
        """u 0 (top) .. 1 (toe tip), ph angle from the front, + outward"""
        u, ph, off = np.broadcast_arrays(np.asarray(u, float), ph, off); q = s.QF(np.clip(u, 0, 1)); n = 2 / q[..., 6]; c, w = np.cos(ph), np.sin(ph); c = np.sign(c) * np.abs(c) ** n; w = np.sign(w) * np.abs(w) ** n
        f = (q[..., 0] + q[..., 2]) / 2 + (q[..., 0] - q[..., 2]) / 2 * c; z = (q[..., 1] + q[..., 3]) / 2 + (q[..., 1] - q[..., 3]) / 2 * c; l = np.maximum(np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) / 2, 1e-4); hw = q[..., 4]; side = q[..., 5] + hw * w
        dx, dz = (q[..., 0] - q[..., 2]) / 2 / l, (q[..., 1] - q[..., 3]) / 2 / l; nx, ny = np.cos(ph) / l, np.sin(ph) / np.maximum(hw, 1e-4); m = np.hypot(nx, ny); f = f + off * nx / m * dx; z = z + off * nx / m * dz; side = side + off * ny / m
        return s.org(z) + f[..., None] * s.fw + side[..., None] * s.sd + np.maximum(z, 0)[..., None] * np.array([0, 0, 1.])
    def zf(s, z, ph, off): return s.pt(s.u(z), ph, off)
def wrapa(a): return (a + PI) % (2 * PI) - PI
def chev(ph): return np.interp(np.abs(wrapa(ph)), [0, .5, 1.2, 2.2, PI], [.640, .612, .586, .576, .578])      # middle of the gold band: a point in front; behind it stays above the hollow of the knee
def topz(ph): return chev(ph)                                             # the boot ends under the band
def relief(b, u, ph, z):
    rad = .042; o = 0 * u; back = (PI - np.abs(wrapa(ph))) * rad; low = u < b.usole
    o = o + (.0010 * np.exp(-((back - .0032) / .0016) ** 2) - .0010 * np.exp(-(back / .0011) ** 2)) * low
    ln = np.abs(wrapa(ph)); fl = z - np.interp(ln, [0, .45, .9, 1.4], [.475, .515, .552, .60]); o = o + (.0009 * np.sqrt(np.clip(1 - (fl / .0016) ** 2, 0, 1)) - .0006 * np.exp(-((np.abs(fl) - .0026) / .001) ** 2)) * (ln < 1.3)      # the pointed knee piece
    for z0, p0, w, h, tl in ((.205, .6, .009, 1.9, .010), (.186, -.4, .008, 2.2, -.012), (.168, .3, .0075, 2.2, .010), (.152, -.2, .0070, 2.0, -.006), (.224, 2.4, .010, 1.7, .012), (.196, -2.4, .009, 2.0, .010), (.172, 2.8, .008, 1.8, -.008), (.250, -1.2, .011, 1.2, .014), (.50, 2.7, .008, 1.7, .008), (.522, -2.8, .008, 1.7, -.006), (.482, -2.5, .008, 1.4, .008), (.455, 1.4, .011, 1.1, .014), (.43, -1.2, .012, .9, -.014), (.236, .2, .010, 1.3, -.008), (.140, 2.9, .007, 1.6, .006), (.505, 1.9, .009, 1.3, -.010), (.470, 2.9, .009, 1.5, .006)):
        e = np.exp(-(wrapa(ph - p0) / .75) ** 2); s_ = (z - z0 - tl * np.sin(wrapa(ph - p0))) / w; o = o + 1.55 * h * 1e-3 * e * (np.exp(-s_ * s_) - .55 * np.exp(-(s_ - 1.7) ** 2))
    return o
def shaft(b, us, ph, off, fine):
    """rows of the boot: from the rim under the gold band to the toe; every column starts at its own height"""
    u0 = b.u(topz(ph)); U = u0[None] + (1 - u0[None]) * us[:, None]; H = np.broadcast_to(ph, U.shape); z = b.pt(U, H)[..., 2]; return b.pt(U, H, off + (relief(b, U, H, z) if fine else 0))
def band(b, n, hw=.0165, th=.0045):
    """gold chevron: a closed ring, its profile (height over the middle, offset)"""
    ph = np.linspace(-PI, PI, n, endpoint=False); c = chev(ph); h = np.interp(np.abs(ph), [0, .6, PI], [1.12, .95, .85]); return ph, c, h * hw, th
def heel(b, S, rows=9):
    """thin heel, leaning a little forward: rings from the seat down to the tip"""
    t = np.linspace(0, 1, rows); cz = np.r_[.112, .100 * (1 - t[1:])]; r = np.interp(t, [0, .12, .3, .6, .93, 1], [.0215, .0222, .0150, .0085, .0066, .0070]); cf = np.interp(t, [0, .3, 1], [-.0370, -.0480, -.0530]); a = np.linspace(0, 2 * PI, S, endpoint=False); out = []
    for z, q, c in zip(cz, r, cf):
        f = np.cos(a) * q; f = np.where(f > 0, f * .75, f); p = np.c_[c + f, np.sin(a) * q * .92]; zz = np.full(S, z)
        if z > .05: zz = np.minimum(z, np.interp(p[:, 0], [-.066, -.040, -.010], [.100, .072, .055]) + (.020 if z == cz[0] else .003))       # the first ring lies inside the boot
        out.append(b.org(zz) + p[:, :1] * b.fw + (p[:, 1:] + .001) * b.sd + zz[:, None] * np.array([0, 0, 1.]))
    return np.array(out)
BTS = {k: Boot(k, sx) for k, sx in (('L', 1), ('R', -1))}
if __name__ == '__main__':
    m = Mesh()
    for k, b in BTS.items():
        ph = np.linspace(-PI, PI, 200, endpoint=False); us = np.linspace(0, 1, 340); p = shaft(b, us, ph, .0, True); top = shaft(b, us[:1], ph, -.004, False); v, f = grid(np.concatenate([top + [0, 0, -.02], top, p]), cap1=True); f = outward(v, f); lab = [np.mean(q) for q in f]; m.add('Boot.' + k, v, f, LEATHER)
        ph, c, h, th = band(b, 240); prof = [(-1, -.001), (-1, th * .75), (-.93, th), (-.62, th), (-.56, th * .62), (-.44, th * .62), (-.38, th), (.38, th), (.44, th * .62), (.56, th * .62), (.62, th), (.93, th), (1, th * .75), (1, -.001)]; rows = np.array([b.zf(c + h * y, ph, o) for y, o in prof]); v, f = grid(rows); m.add('Band.' + k, v, outward(v, f), GOLD)
        v, f = grid(heel(b, 28, 40), cap0=False, cap1=True); m.add('Heel.' + k, v, outward(v, f), SOLE)
    m.save(P / 'work/boots.npz'); print({n: len(x[1]) for n, x in m.p.items()})
