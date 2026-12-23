"""Step 1e: the laced boots: a loft through tilting rings (shin and instep in front, calf, heel and sole behind), laced opening, gold studs, sole and block heel. Writes work/boots.npz. low.py uses the same functions."""
from limb import *
from scipy.interpolate import PchipInterpolator as PC
LEATHER, SOLE, GOLD, LACE_ = (.21, .20, .21), (.10, .10, .11), (.83, .60, .22), (.13, .13, .14)
rg = np.load(P / 'work/body_rig.npz'); J = {str(n): j for n, j in zip(rg['bn'], rg['J'])}; PI = math.pi; TOPZ = .490
# rings: front point (forward, height), back/bottom point, half width, squareness
Q = np.array([[.060, .481, -.066, .497, .0575, 2.1], [.059, .450, -.067, .464, .0565, 2.1], [.055, .40, -.068, .406, .0520, 2.1], [.050, .335, -.058, .335, .0425, 2.1], [.047, .27, -.044, .27, .0360, 2.1], [.047, .215, -.035, .210, .0335, 2.1], [.053, .165, -.034, .158, .0335, 2.1],
     [.066, .130, -.041, .108, .0350, 2.1], [.086, .105, -.050, .072, .0375, 2.2], [.106, .086, -.052, .048, .0390, 2.4], [.124, .072, -.012, .039, .0395, 2.6], [.142, .060, .040, .0215, .0415, 2.8], [.160, .051, .092, .0125, .0445, 2.8], [.178, .043, .138, .0115, .0425, 2.6], [.1925, .0325, .173, .0125, .0325, 2.3], [.2000, .022, .192, .0135, .0165, 2.0]])
U_ = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff((Q[:, :2] + Q[:, 2:4]) / 2, axis=0).T), .004))]; U_ /= U_[-1]; QF = PC(U_, Q)
class Boot:
    def __init__(s, k, sx):
        s.sx = sx; hp, kn, an = (J[x + '.' + k] for x in ('upperleg01', 'lowerleg01', 'foot')); s.kn, s.an = kn, an; toe = J['toe2-1.' + k] - an; s.fw = un(np.array([toe[0] * .55, toe[1], 0])); s.sd = np.array([-s.fw[1], s.fw[0], 0]) * 1.; s.sd = s.sd * np.sign(s.sd[0]) * sx      # side: outward
        s.base = an + s.fw * -.004
    def org(s, z):
        """foot of the frame at a height: follows the shin above the ankle"""
        z = np.asarray(z, float); t = np.clip((z - .125) / (s.kn[2] - s.an[2]), 0, 1)[..., None]; return s.base * [1, 1, 0] + t * (s.kn - s.an) * [1, 1, 0] * ss(0, .08, t)
    def pt(s, u, ph, off=0.):
        """u 0 (top) .. 1 (toe tip), ph angle from the front, + outward"""
        u, ph, off = np.broadcast_arrays(np.asarray(u, float), ph, off); q = QF(np.clip(u, 0, 1)); n = 2 / q[..., 5]; c, w = np.cos(ph), np.sin(ph); c = np.sign(c) * np.abs(c) ** n; w = np.sign(w) * np.abs(w) ** n
        f = (q[..., 0] + q[..., 2]) / 2 + (q[..., 0] - q[..., 2]) / 2 * c; z = (q[..., 1] + q[..., 3]) / 2 + (q[..., 1] - q[..., 3]) / 2 * c; l = np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) / 2; hw = q[..., 4]; side = hw * w
        d1 = np.stack([(q[..., 0] - q[..., 2]) / 2 / l, (q[..., 1] - q[..., 3]) / 2 / l], -1); nx, ny = np.cos(ph) / l, np.sin(ph) / hw; m = np.hypot(nx, ny); f = f + off * nx / m * d1[..., 0]; z = z + off * nx / m * d1[..., 1]; side = side + off * ny / m
        return s.org(z) + f[..., None] * s.fw + side[..., None] * s.sd + z[..., None] * np.array([0, 0, 1.])
def u_of(z): u = np.linspace(0, 1, 2000); return np.interp(-np.asarray(z), -QF(u)[:, 1], u)
UA, UB = 0., float(u_of(.140)); STUDZ = np.linspace(.456, .166, 9)
def phc(u): return np.interp(u, [0, UB, UB + .10], [.36, .27, 0.])          # the lacing sits a little to the outside: one row of studs in front, one along the outer side
def wrap_(a): return (a + PI) % (2 * PI) - PI
def gap(u): return np.interp(u, [0, u_of(.30), UB, UB + .05], [.027, .020, .0135, .0])        # half width of the laced opening, metres
def relief(u, ph, rad):
    """leather over the loft: opening with raised flaps, vamp seam, back seam, ankle creases, top binding"""
    d = np.abs(wrap_(ph - phc(u))) * rad; g = gap(u); on = ss(UB + .035, UB + .01, u); o = -.0022 * ss(g + .001, g - .001, d) * on + .0008 * np.exp(-((d - g - .0022) / .0014) ** 2) * on - .0006 * np.exp(-((d - g - .0050) / .0009) ** 2) * on
    tb = (u * 1.) ; o = o + .0014 * ss(.026, .025, u) - .0009 * np.exp(-((u - .0265) / .0014) ** 2) + .0007 * np.exp(-((u - .0125) / .004) ** 2)
    back = (PI - np.abs(ph)) * rad; o = o - .0009 * np.exp(-(back / .0012) ** 2) * ss(.62, .58, u) + .0007 * np.exp(-((back - .004) / .002) ** 2) * ss(.62, .58, u)
    uv = np.interp(np.abs(ph), [0, .7, 1.4, 2.2], [UB + .035, UB + .04, UB + .15, UB + .33]); o = o - .0009 * ss(uv - .005, uv + .005, u) * (np.abs(ph) < 2.3) + .0010 * np.exp(-((u - uv) / .005) ** 2) * (np.abs(ph) < 2.3) - .0006 * np.exp(-((u - uv + .014) / .004) ** 2) * (np.abs(ph) < 2.3)
    for u0, p0, w, h in ((UB - .012, .9, .010, 1.8), (UB + .012, 1.2, .009, 2.0), (UB - .038, 1.4, .012, 1.5), (UB - .085, 2.2, .013, 1.3), (UB - .055, 2.6, .012, 1.6), (UB + .10, 0., .008, 1.2), (UB + .125, .1, .008, 1.3), (UB + .150, 0., .008, 1.1), (UB + .39, 0, .007, 1.0), (UB + .415, 0, .007, 1.1), (UB + .44, 0, .008, .9)):
        for sg in ((1, -1) if p0 > .3 else (1,)): e = np.exp(-(((ph * sg - p0 + PI) % (2 * PI) - PI) / .55) ** 2); s_ = (u - u0 - .02 * np.sin((ph * sg - p0) * 1.3)) / w; o = o + h * 1e-3 * e * (np.exp(-s_ * s_) - .55 * np.exp(-(s_ - 1.7) ** 2))
    return o
def outline(b, f):
    """half widths (outer, inner) of the sole at forward f"""
    F = [-.0585, -.056, -.045, -.020, .030, .085, .131, .167, .189, .201, .2075]; A = [0, .012, .0255, .0315, .0325, .0440, .0475, .0400, .0275, .0145, 0]; I = [0, .012, .0255, .0305, .0270, .0370, .0430, .0390, .0270, .0145, 0]; return np.interp(f, F, A), np.interp(f, F, I)
def sole_ring(n=48):
    """outline points (forward, side) counter-clockwise from the heel"""
    f = -.0585 + (.2075 + .0585) * (1 - np.cos(np.linspace(0, PI, n // 2 + 1))) / 2; o, i = outline(None, f); return np.vstack([np.c_[f, o], np.c_[f, -i][::-1][1:-1]])
def soletop(f): return np.interp(f, [-.06, -.01, .035, .075, .13, .17, .21], [.0475, .0450, .0310, .0155, .0120, .0130, .0155])
def solebot(f): return np.interp(f, [-.06, -.01, .035, .075, .13, .17, .21], [.0385, .0360, .0220, .0050, .0, .0010, .0045])
def world(b, f, side, z): return b.org(0 * f) + np.asarray(f)[..., None] * b.fw + np.asarray(side)[..., None] * b.sd + np.asarray(z)[..., None] * np.array([0, 0, 1.])
BT = {k: Boot(k, sx) for k, sx in (('L', 1), ('R', -1))}
def dome(c, n, r, h, S=20, R=6):
    x = un(np.cross(n, [0.3, .2, .9])); y = np.cross(n, x); a = np.linspace(0, 2 * PI, S, endpoint=False); rows = [c + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r * q + n * h * z for q, z in ((1.0, -.35), (1.08, 0), (1.0, .28), (.8, .62), (.5, .88), (.2, .99))]; v, f = grid(np.array(rows), cap1=True); return v, outward(v, f)
def flapmid(b, z, sg):
    """a stud's place on the flap: height, side"""
    u = u_of(z); q = QF(u); rad = (q[..., 0] - q[..., 2] + 2 * q[..., 4]) / 4; ph = phc(u) + sg * (gap(u) + .0145) / rad; return u, ph
def tuck(p, gap_=.0045):
    """trouser cloth below the boot's edge stays inside the shaft"""
    q = p.copy()
    for k, b in BT.items():
        i = np.nonzero((p[:, 0] * b.sx > 0) & (p[:, 2] < .512))[0]; d = p[i] - b.org(p[i, 2]); f, s_ = d @ b.fw, d @ b.sd; z = p[i, 2]; u = np.linspace(0, float(u_of(.40)), 200); q_ = QF(u); hz = -(q_[:, 1] + q_[:, 3]) / 2; I = lambda c: np.interp(-z, hz, c); cf, rf, rs_ = I((q_[:, 0] + q_[:, 2]) / 2), I((q_[:, 0] - q_[:, 2]) / 2) - gap_, I(q_[:, 4]) - gap_; ed = .489 - (f - 0) / .126 * .016; r_ = np.hypot((f - cf) / rf, s_ / rs_); t = ss(ed + .012, ed + .001, z); sc = np.where(r_ > 1, 1 / np.maximum(r_, 1), 1); sc = 1 + (sc - 1) * t; q[i] = p[i] + (((f - cf) * (sc - 1))[:, None] * b.fw + (s_ * (sc - 1))[:, None] * b.sd)
    return q
if __name__ == '__main__':
    m = Mesh()
    for k, b in BT.items():
        u = np.linspace(0, 1, 330); ph = np.linspace(-PI, PI, 200, endpoint=False); U, H = np.meshgrid(u, ph, indexing='ij'); q = QF(U); rad = (np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) + 2 * q[..., 4]) / 4; p = b.pt(U, H, relief(U, H, rad))
        top = [b.pt(0, ph, o) + [0, 0, dz] for o, dz in ((-.0040, -.030), (-.0032, -.010), (-.0028, .0002), (-.0010, .0018))]; v, f = grid(np.concatenate([top, p]), cap1=True); m.add('Boot.' + k, v, outward(v, f), LEATHER)
        L = []                                              # laces: a ladder of crosses between the flaps
        zz = np.r_[STUDZ, .146]
        for i in range(9):
            for sg in (1, -1):
                t = np.linspace(0, 1, 22); z = zz[i] + (zz[i + 1] - zz[i]) * t; uu = u_of(z); q = QF(uu); rd = (q[:, 0] - q[:, 2] + 2 * q[:, 4]) / 4; g = gap(uu) + .001; c = b.pt(uu, phc(uu) + sg * (1 - 2 * t) * g / rd, -.0008 + .0014 * (np.sin(PI * t) > .97) * (sg > 0) + .0016 * np.sin(PI * t) * (.6 if sg > 0 else .2)); v, f = tube(c, .0017, 8, up=b.fw, sq=2.1); L.append((v, f))
        o = 0; V, F = [], []
        for v, f in L: V.append(v); F += [[i + o for i in x] for x in f]; o += len(v)
        m.add('Laces.' + k, np.vstack(V), F, LACE_); o = 0; V, F = [], []
        for z in STUDZ:
            for sg in (1, -1): uu, ph_ = flapmid(b, z, sg); c = b.pt(uu, ph_, .0008); n = un(b.pt(uu, ph_, .01) - b.pt(uu, ph_, 0.)); v, f = dome(c, n, .0100, .0054); V.append(v); F += [[i + o for i in x] for x in f]; o += len(v)
        m.add('Studs.' + k, np.vstack(V), F, GOLD)
        r = sole_ring(120); f_, sd = r[:, 0], r[:, 1]; g = lambda s_, z: world(b, f_ * (1 - 0 * s_) + 0, sd, z); sh = lambda d: r - un(np.c_[f_ - .07, sd * 2.5]) * d
        rows = []
        for d, z in ((.020, soletop(f_) + .004), (.0045, soletop(f_) + .0012), (.0008, soletop(f_)), (0, soletop(f_) - .0015), (.0012, soletop(f_) - .0032), (0, soletop(f_) - .005), (0, solebot(f_) + .0012), (.0012, solebot(f_))): q = sh(d); rows.append(world(b, q[:, 0], q[:, 1], z))
        v, f = grid(np.array(rows), cap1=True); m.add('Sole.' + k, v, outward(v, f), SOLE)
        a = np.linspace(-PI / 2 * 1.0, PI / 2, 40); hf = np.r_[-.0265 - .0300 * np.cos(a), np.full(20, -.004)]; hs = np.r_[.0285 * np.sin(a), np.linspace(.0285, -.0285, 22)[1:-1]]; hs[:40] = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75 * .0285; rows = [world(b, hf * s_ + (1 - s_) * -.03, hs * s_, z) for s_, z in ((1.0, soletop(hf) - .004), (.985, .036 - 0 * hf), (.955, .0075 + 0 * hf), (.975, .0070 + 0 * hf), (.975, .001 + 0 * hf), (.955, 0 * hf))]; v, f = grid(np.array(rows), cap1=True); m.add('Heel.' + k, v, outward(v, f), SOLE)
    m.save(P / 'work/boots.npz'); print({n: len(x[1]) for n, x in m.p.items()})
