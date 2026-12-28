"""Step 1c: trunk (chest block, belly barrel, hips), shoulder caps and neck. The trunk is seen from its own upright axis: every direction round it meets the union of muscles once. The chest block ends along the arch of the ribs and slides over the belly barrel, the barrel goes on under it and under the belt."""
from shapes import *
from bones import *
import limbs
DEG = .0029                                                # metres per degree round the trunk, for distances on the skin
class Plate:
    """a flat muscle on the trunk: closed outline of (degrees from the front, height), h how far it stands out, w how far in from the edge it reaches its full height"""
    def __init__(s, h, w, pts, q=.5):
        p = np.array(pts, float); p = np.vstack([p[-1:], p, p[:2]]); o = []
        for i in range(1, len(p) - 2):
            for t in np.linspace(0, 1, 12, endpoint=False): a, b_, c, e = p[i - 1:i + 3]; o.append(.5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - e) * t * t + (3 * b_ - a - 3 * c + e) * t ** 3))
        s.o = np.array(o) * [DEG, 1]; s.h, s.w, s.q = h, w, q
    def __call__(s, g, z):
        x = np.c_[g * DEG, z]; lo, hi = s.o.min(0) - .001, s.o.max(0) + .001; i = np.flatnonzero((x > lo).all(1) & (x < hi).all(1)); r = np.zeros(len(x))
        if len(i):
            q = x[i]; i, q = i[inpoly(q, s.o)], q[inpoly(q, s.o)]; A, B = s.o, np.roll(s.o, -1, 0); d = np.full(len(q), 9.)
            for a, b_ in zip(A, B): e = b_ - a; t = np.clip(((q - a) @ e) / (e @ e + 1e-15), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1))
            r[i] = s.h * (1 - np.clip(1 - d / s.w, 0, 1) ** 2) ** s.q
        return r
def finger(h, w, *pts): return ('f', h, w, np.array(pts, float) * [DEG, 1])
def groove(h, w, *pts): return ('g', h, w, np.array(pts, float) * [DEG, 1])
PROF = np.array([(.88, .156, .116, .122), (.95, .147, .116, .110), (1.00, .142, .116, .107), (1.06, .149, .121, .111), (1.12, .172, .129, .121), (1.17, .192, .135, .131), (1.23, .204, .136, .141), (1.29, .206, .128, .143), (1.34, .174, .108, .132), (1.38, .115, .088, .108), (1.42, .068, .066, .078)])
PLATES = [
    Plate(.034, .060, [(2.5, 1.290), (2.5, 1.215), (7, 1.176), (22, 1.158), (40, 1.160), (56, 1.186), (70, 1.236), (74, 1.285), (60, 1.318), (30, 1.312)], .62),       # chest muscle
    Plate(.0185, .021, [(1.2, 1.134), (1.2, 1.086), (16, 1.083), (33, 1.086), (31, 1.112), (14, 1.137)]), Plate(.0195, .021, [(1.2, 1.077), (1.2, 1.030), (18, 1.026), (38, 1.032), (39, 1.072), (18, 1.079)]),
    Plate(.0190, .021, [(1.2, 1.021), (1.2, .974), (18, .969), (37, .975), (39, 1.018), (18, 1.022)]), Plate(.0140, .030, [(1.2, .964), (1.2, .87), (12, .86), (26, .90), (34, .958), (16, .965)]),
    Plate(.0165, .040, [(46, 1.052), (43, .985), (38, .88), (70, .87), (106, .89), (114, .965), (94, 1.035), (66, 1.060)]),                                         # oblique
    finger(.0110, .0165, (55, 1.143), (70, 1.156), (86, 1.176)), finger(.0110, .0160, (54, 1.112), (70, 1.123), (88, 1.142)), finger(.0105, .0155, (53, 1.083), (69, 1.092), (88, 1.108)), finger(.0090, .0140, (56, 1.056), (70, 1.063), (87, 1.075)),
    Plate(.0320, .070, [(80, 1.265), (86, 1.180), (97, 1.090), (114, 1.010), (136, .965), (150, .985), (156, 1.060), (163, 1.150), (150, 1.205), (128, 1.240), (105, 1.275)], .7),       # broad back muscle
    Plate(.0180, .028, [(157, .88), (153, .97), (156, 1.07), (164, 1.14), (172, 1.10), (174.5, .98), (174, .88)]),                                                     # long muscles beside the spine
    Plate(.0175, .040, [(177, 1.110), (168, 1.180), (156, 1.245), (138, 1.300), (120, 1.335), (128, 1.375), (155, 1.400), (177, 1.41)], .6),                           # trapezius
    Plate(.0230, .040, [(152, 1.250), (150, 1.205), (128, 1.198), (110, 1.225), (108, 1.275), (120, 1.305), (138, 1.290)], .6),                                        # shoulder blade
    Plate(.0120, .025, [(88, 1.300), (86, 1.240), (100, 1.215), (112, 1.232), (108, 1.290)]),
    groove(.0055, .0085, (0, 1.32), (0, 1.15), (0, 1.05), (0, .90)), groove(.0075, .0100, (180, 1.36), (180, 1.20), (180, 1.05), (180, .89)), groove(.0040, .0050, (0, .990),), groove(.0035, .012, (12, 1.330), (45, 1.335), (80, 1.330))]
K_T = .0030
def axis(z): return np.stack([0 * z, np.interp(z, [.90, 1.05, 1.2, 1.34, 1.45], [-.004, -.002, .004, .010, .012]), z], -1)
from scipy.ndimage import gaussian_filter1d
_z = np.linspace(PROF[0, 0], PROF[-1, 0], 300); PF = [gaussian_filter1d(PchipInterpolator(PROF[:, 0], PROF[:, i])(_z), 8, mode='nearest') for i in (1, 2, 3)]
def base(th, z):
    a, f, b = (np.interp(z, _z, p) for p in PF); c, s_ = np.cos(th), np.sin(th); d = np.where(c > 0, f, b); n = 2.25; return ((np.abs(c) / d) ** n + (np.abs(s_) / a) ** n) ** (-1 / n)
def trunk(th, z, off=0., mus=True):
    """th: 0 = front, + = his left"""
    th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float)); g = np.degrees(np.abs((th + math.pi) % TAU - math.pi)).ravel(); zz = z.ravel(); H, G_ = [np.zeros(len(g))], np.zeros(len(g))
    for p in PLATES if mus else ():
        if isinstance(p, Plate): H.append(p(g, zz)); continue
        k, h, w, q = p; q = spline(q, 40 if k == 'f' else 220) if len(q) > 1 else q; x = np.c_[g * DEG, zz]; dd = np.full(len(x), 9.); near = np.flatnonzero((np.abs(x - (q.min(0) + q.max(0)) / 2) < (q.max(0) - q.min(0)) / 2 + 3 * w).all(1)); t = np.zeros(len(x))
        if len(near): D = np.linalg.norm(x[near, None] - q[None], axis=2); dd[near] = D.min(1); t[near] = D.argmin(1) / max(len(q) - 1, 1)
        if k == 'f': H.append(h * np.sqrt(np.clip(1 - (dd / w) ** 2, 0, 1)) * np.clip(1.25 - .7 * t, 0, 1))
        else: G_ -= h * np.exp(-(dd / w) ** 2)
    r = base(th, z) + (soft(np.array(H), K_T) - K_T * math.log(len(H)) * 0 + G_).reshape(th.shape) + off; o = axis(z); d = np.stack([np.sin(th), -np.cos(th), 0 * th], -1); return o + d * r[..., None]
PI = math.pi; C_S = S['shoulder']; R_SH = .0660
ARCH = np.array([(0, 1.150), (14, 1.143), (30, 1.112), (50, 1.068), (72, 1.040), (95, 1.030)]) * [DEG, 1]
def trunk_mesh(C, R):
    """one skin from the belt to the neck: the waist of the statue bends a little, all else is stiff. The edge of the ribs stands out over the belly."""
    th = np.arange(C) / C * TAU; z = np.linspace(.925, 1.396, R)[:, None] * np.ones(C); g = np.degrees(np.abs((th + PI) % TAU - PI)) * DEG; q = spline(ARCH, 200); za = np.interp(g, q[:, 0], q[:, 1]); d = z - za[None]; k = ss(100 * DEG, 74 * DEG, g)[None]; v = trunk(th, z, off=-.012 * ss(.968, .950, z) + k * (.0036 * ss(-.002, .004, d) * ss(.10, .02, d) - .0035 * np.exp(-((d + .004) / .005) ** 2)))
    vv, ff = grid(v); n = len(vv); b = (R - 1) * C; vv = np.vstack([vv, axis(np.array([1.396]))[0], axis(np.array([.925]))[0]]); return vv, np.vstack([pad(ff), pad([(n, b + j, b + (j + 1) % C) for j in range(C)]), pad([(n + 1, (j + 1) % C, j) for j in range(C)])])
# shoulder caps: heads of the shoulder muscle on a ball round the joint
def cap_frame(): a = -unit(np.array([.66, -.02, -.80])); return a
HEADS = None
def cap(C, R):
    """star-shaped round the shoulder; the lower edge ends in a point on the outer side of the arm"""
    U = FR['upper'][1]; ax, fr, ou = U[:, 0], U[:, 1], U[:, 2]; c = C_S; E = [Ell(c, (R_SH,) * 3)]
    def head(ang, along, dist, r, tilt=0):
        d = fr * math.cos(math.radians(ang)) + ou * math.sin(math.radians(ang)); t = np.cross(ax, d); x = unit(ax * math.cos(math.radians(tilt)) + t * math.sin(math.radians(tilt))); t = np.cross(x, d); t = unit(t); n = np.cross(t, x); return Ell(c + d * dist + ax * along, r, R=np.c_[x, n, t])
    E += [head(88, .040, .038, (.088, .049, .036)), head(42, .034, .034, (.082, .046, .033), -13), head(4, .026, .026, (.074, .041, .031), -26), head(134, .034, .034, (.082, .046, .034), 15), head(172, .028, .024, (.072, .041, .031), 28)]
    ph = lambda t: PI - np.interp(np.degrees(np.abs((t - math.radians(88) + PI) % TAU - PI)), [0, 25, 50, 80, 110, 145, 180], [33, 41, 56, 74, 84, 90, 92]) * PI / 180   # polar angle of the lower edge, from the upper pole
    th = np.arange(C) / C * TAU; e = ph(th); e = np.convolve(np.r_[e[-2:], e, e[:2]], np.ones(5) / 5, 'valid'); u = np.linspace(0, 1, R + 1)[1:, None]; p = u * e
    d = lambda p: np.cos(p)[..., None] * -ax + (np.sin(p) * np.cos(th))[..., None] * fr + (np.sin(p) * np.sin(th))[..., None] * ou; D = d(p); r = union(E, np.broadcast_to(c, D.reshape(-1, 3).shape), D.reshape(-1, 3), .0030).reshape(D.shape[:2]); v = c + D * r[..., None]
    # the head of the muscle runs out flat into the arm: cap and arm are one line, only a thin groove stays between them
    q = v - c; sx = q @ ax; rr = q - sx[..., None] * ax; rl = np.linalg.norm(rr, axis=2); at = np.arctan2(rr @ ou, rr @ fr); ra = limbs.UPPER.r(at.ravel(), sx.ravel()).reshape(sx.shape); w = ss(.52, .99, u * np.ones(C)) * ss(-.004, .022, sx); rn = rl + np.minimum(ra + .0012 - rl, 0) * w; v = v + rr / np.maximum(rl, 1e-6)[..., None] * (rn - rl)[..., None]
    lp = []; e_ = v[-1]; q = e_ - c; sx = q @ ax; rr = q - sx[:, None] * ax; at = np.arctan2(rr @ ou, rr @ fr); ra = limbs.UPPER.r(at, sx); r_ = np.linalg.norm(rr, axis=1)
    for k, dx, dr in ((.35, .0035, .0010), (.85, .0030, .0004), (1., -.004, -.0050)): lp.append(c + (sx + dx)[:, None] * ax + rr / r_[:, None] * (r_ + (np.minimum(ra, r_ - .001) + dr - r_) * k)[:, None])
    v = np.concatenate([v, lp]); vv, ff = grid(v); n = len(vv); top = c - ax * union(E, c[None], -ax[None], .003)[0]; vv = np.vstack([vv, top]); return vv, np.vstack([pad(ff), pad([(n, (j + 1) % C, j) for j in range(C)])])
def save(n, D, L_, m='gold', mir=False):
    for s in ((1, -1) if mir else (1,)):
        (v, f), (lv, lf) = [(np.asarray(a), outward(a, b, np.mean(a, 0))) for a, b in (D, L_)]
        if s < 0: v, f = mirror(v, f); lv, lf = mirror(lv, lf)
        Part(n + (('.L' if s > 0 else '.R') if mir else ''), v, f, np.full(len(f), m), lv, lf, np.full(len(lf), m)).save()
    print(n, len(tris(f)[0]), len(tris(lf)[0]))
if __name__ == '__main__':
    save('Trunk', trunk_mesh(260, 280), trunk_mesh(96, 74)); save('ShoulderCap', cap(110, 60), cap(48, 22), mir=True)
