"""Flared cuffs and strapped ankle shoes (references_hd/05_boots.png): the shoe is a loft through tilting rings (shin and instep in front, calf, heel and sole behind). Used by garments.py and low.py."""
from limb import *
from scipy.interpolate import PchipInterpolator as PC
TAN, DARK, SOLE, BRASS, RIM = (.62, .42, .26), (.33, .20, .12), (.20, .14, .10), (.62, .48, .28), (.50, .33, .20)
rg = np.load(P / 'work/body_rig.npz'); J = {str(n): j for n, j in zip(rg['bn'], rg['J'])}; PI = math.pi
# rings: front point (forward, height), back/bottom point, half width, squareness
Q = np.array([[.0530, .300, -.0560, .300, .0520, 2.1], [.0525, .262, -.0530, .262, .0490, 2.1], [.0515, .225, -.0480, .225, .0450, 2.1], [.0510, .190, -.0440, .188, .0415, 2.1], [.0545, .160, -.0430, .150, .0400, 2.1], [.0680, .132, -.0475, .108, .0400, 2.1], [.0880, .1085, -.0545, .072, .0405, 2.2], [.108, .0900, -.0560, .048, .0415, 2.4], [.126, .0770, -.0120, .037, .0425, 2.6],
     [.144, .0680, .0400, .0225, .0440, 2.7], [.162, .0610, .0920, .0140, .0465, 2.7], [.180, .0555, .1380, .0130, .0450, 2.5], [.1965, .0470, .1760, .0140, .0370, 2.3], [.2070, .0350, .1980, .0170, .0200, 2.0], [.2090, .0290, .2070, .0215, .0070, 2.0]])
U_ = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff((Q[:, :2] + Q[:, 2:4]) / 2, axis=0).T), .004))]; U_ /= U_[-1]; QF = PC(U_, Q)
class Boot:
    def __init__(s, k, sx):
        s.sx = sx; kn, an = (J[x + '.' + k] for x in ('lowerleg01', 'foot')); s.kn, s.an = kn, an; toe = J['toe2-1.' + k] - an; s.fw = un(np.array([toe[0] * .55, toe[1], 0])); s.sd = np.array([-s.fw[1], s.fw[0], 0]); s.sd = s.sd * np.sign(s.sd[0]) * sx; s.base = an + s.fw * -.004      # sd: outward
    def org(s, z):
        """middle of the leg at a height: follows the shin above the ankle"""
        z = np.asarray(z, float); t = np.clip((z - .125) / (s.kn[2] - s.an[2]), 0, 1)[..., None]; return s.base * [1, 1, 0] + t * (s.kn - s.an) * [1, 1, 0] * ss(0, .08, t)
    def pt(s, u, ph, off=0.):
        """u 0 (top) .. 1 (toe tip), ph angle from the front, + outward"""
        u, ph, off = np.broadcast_arrays(np.asarray(u, float), ph, off); q = QF(np.clip(u, 0, 1)); n = 2 / q[..., 5]; c, w = np.cos(ph), np.sin(ph); c = np.sign(c) * np.abs(c) ** n; w = np.sign(w) * np.abs(w) ** n
        f = (q[..., 0] + q[..., 2]) / 2 + (q[..., 0] - q[..., 2]) / 2 * c; z = (q[..., 1] + q[..., 3]) / 2 + (q[..., 1] - q[..., 3]) / 2 * c; l = np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) / 2; hw = q[..., 4]; side = hw * w
        d1 = np.stack([(q[..., 0] - q[..., 2]) / 2 / l, (q[..., 1] - q[..., 3]) / 2 / l], -1); nx, ny = np.cos(ph) / l, np.sin(ph) / hw; k = np.hypot(nx, ny); f = f + off * nx / k * d1[..., 0]; z = z + off * nx / k * d1[..., 1]; side = side + off * ny / k
        return s.org(z) + f[..., None] * s.fw + side[..., None] * s.sd + z[..., None] * np.array([0, 0, 1.])
BT = {k: Boot(k, sx) for k, sx in (('L', 1), ('R', -1))}
def local(k, p): b = BT[k]; d = p - b.org(p[..., 2]); return d @ b.fw, d @ b.sd, p[..., 2]
def world(k, f, side, z): b = BT[k]; f, side, z = np.broadcast_arrays(np.asarray(f, float), side, z); return b.org(z) + f[..., None] * b.fw + side[..., None] * b.sd + z[..., None] * np.array([0, 0, 1.])
def u_of(z): u = np.linspace(0, 1, 2000); return np.interp(-np.asarray(z), -QF(u)[:, 1], u)
# ---- cuff: outside profile from the top hem down to the rolled lower rim; z, half depth, half width
CZ = np.array([.345, .335, .310, .280, .250, .225, .208, .200]); CF = np.array([.0655, .0660, .0675, .0702, .0738, .0776, .0808, .0822]); CS = np.array([.0600, .0605, .0620, .0647, .0683, .0720, .0752, .0766]); CC = -.004
def cuff(z): i = np.argsort(CZ); return np.interp(z, CZ[i], CF[i]), np.interp(z, CZ[i], CS[i])
def cuff_in(z): a, b = cuff(np.minimum(z, .345)); return a - .0045, b - .0045
def cuff_z(ph): return .0045 * np.cos(ph) - .004 * np.sin(ph) ** 2                        # hangs a little lower at the sides
def cuff_pt(k, z, ph, off=0., wob=1.):
    z, ph, off = np.broadcast_arrays(np.asarray(z, float), ph, off); a, b = cuff(z); lo = ss(.30, .20, z) * wob; w = lo * (.0036 * np.cos(3 * ph + .8) + .0022 * np.cos(5 * ph + 2.1)); return world(k, CC * 0 - .004 + (a + off + w) * np.cos(ph), (b + off + w) * np.sin(ph), z + cuff_z(ph) * (.3 + .7 * lo))
STRAP = ((u_of(.150), .0), )
def strap_u(ph): return np.interp(np.abs(ph), [0, .8, 1.6, 2.3], [float(u_of(.128)), float(u_of(.120)), float(u_of(.094)), float(u_of(.080))])      # from the instep down to the back of the sole
def relief(u, ph, rad):
    """leather over the loft: toe cap seam, back seam, side seam, creases at ankle and instep"""
    o = 0 * u; UB = float(u_of(.140)); tc = .80 + .035 * np.abs(np.sin(ph)); o = o + .0009 * ss(tc - .004, tc + .004, u) - .0007 * gs_(u - tc - .012, .004) - .0010 * gs_(u - tc, .004); back = (PI - np.abs(ph)) * rad; o = o - .0009 * gs_(back, .0013) * ss(.62, .58, u)
    d = (np.abs(ph) - 1.9) * rad; o = o - (.0009 * gs_(d, .0012) - .0005 * gs_(d - .004, .0016)) * ss(UB + .22, UB + .12, u)
    for u0, p0, w, h in ((UB - .012, .9, .012, 2.4), (UB + .015, 1.3, .011, 2.4), (UB - .045, 1.4, .014, 2.4), (UB - .095, 2.2, .015, 2.2), (UB - .070, 2.7, .014, 2.2), (UB - .125, .6, .014, 2.4), (UB - .165, 1.6, .015, 2.0), (UB + .43, 0., .010, 1.2), (UB + .46, .2, .010, 1.3)):
        for sg in ((1, -1) if p0 > .3 else (1,)): e = np.exp(-(((ph * sg - p0 + PI) % (2 * PI) - PI) / .62) ** 2); s_ = (u - u0 - .025 * np.sin((ph * sg - p0) * 1.3)) / w; o = o + h * 1e-3 * e * (np.exp(-s_ * s_) - .55 * np.exp(-(s_ - 1.7) ** 2))
    return o
gs_ = lambda x, w: np.exp(-(x / w) ** 2)
def outline(f): F = [-.0610, -.0585, -.047, -.020, .030, .085, .131, .170, .194, .208, .2145]; A = [0, .012, .0275, .0345, .0355, .0465, .0495, .0425, .0305, .0160, 0]; I = [0, .012, .0275, .0335, .0300, .0395, .0450, .0410, .0295, .0160, 0]; return np.interp(f, F, A), np.interp(f, F, I)
def sole_ring(n=48): f = -.0610 + (.2145 + .0610) * (1 - np.cos(np.linspace(0, PI, n // 2 + 1))) / 2; o, i = outline(f); return np.vstack([np.c_[f, o], np.c_[f, -i][::-1][1:-1]])
def soletop(f): return np.interp(f, [-.06, -.01, .035, .075, .13, .18, .215], [.0455, .0430, .0310, .0175, .0145, .0160, .0195])
def solebot(f): return np.interp(f, [-.06, -.01, .035, .075, .13, .18, .215], [.0350, .0330, .0215, .0055, .0, .0015, .0070])
HF = np.array([-.0590, -.0545, -.0370, -.004, -.004, -.0370, -.0545]); HS = np.array([0, .0190, .0305, .0315, -.0305, -.0300, -.0190])
def strap_rows(k, nph, u0=0., hw=.0095, th=.0030, r=1.95):
    """the strap over the instep: bands of points round it from one side of the sole to the other; section: skin, edge, face, edge, skin"""
    b = BT[k]; ph = np.linspace(-r, r, nph); uc = strap_u(ph); du = hw / LU; return [b.pt(uc + s_ * du, ph, o) for s_, o in ((-1.05, -.001), (-1, th * .9), (0, th * 1.15), (1, th * .9), (1.05, -.001))], ph, uc
LU = float(np.maximum(np.hypot(*np.diff((Q[:, :2] + Q[:, 2:4]) / 2, axis=0).T), .004).sum())
def build(m):
    o = {}; M = Mesh()
    for k, b in BT.items():
        u = np.linspace(0, 1, 330); ph = np.linspace(-PI, PI, 200, endpoint=False); U, H = np.meshgrid(u, ph, indexing='ij'); q = QF(U); rad = (np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) + 2 * q[..., 4]) / 4; p = b.pt(U, H, relief(U, H, rad)); v, f = grid(p, cap0=True, cap1=True); M.add('Shoe.' + k, v, outward(v, f), TAN)
        rows, ph_, uc = strap_rows(k, 90); v, f = grid(np.array(rows).transpose(1, 0, 2), close_u=False); M.add('Strap.' + k, v, f, DARK)
        z = np.linspace(.342, .206, 90); a = np.linspace(0, 2 * PI, 180, endpoint=False); Z, A = np.meshgrid(z, a, indexing='ij'); th = np.linspace(-PI / 2, PI / 2 + 1.2, 16); body = cuff_pt(k, Z, A, cl(Z, A)); rim = [cuff_pt(k, .206 - .006 * np.sin(t) - .004, a, .0000 + .0052 * np.cos(t)) for t in np.linspace(-1.0, 2.6, 14)]; top = [cuff_pt(k, .342 + .0045 * np.sin(t), a, -.002 + .0042 * np.cos(t)) for t in np.linspace(3.0, -.3, 10)]; inn = [cuff_pt(k, zz, a, -.0045) for zz in (.30, .325)]; low = [cuff_pt(k, zz, a, -.0055) for zz in np.linspace(.212, .30, 12)]
        v, f = grid(np.concatenate([np.array(inn), np.array(top), body, np.array(rim), np.array(low)]), close_v=True); M.add('Cuff.' + k, v, outward(v, f), DARK)
        r = sole_ring(120); f_, sd = r[:, 0], r[:, 1]; sh = lambda d: r - un(np.c_[f_ - .07, sd * 2.5]) * d; rows = [world(k, *sh(d).T, zz) for d, zz in ((.020, soletop(f_) + .004), (.0030, soletop(f_) + .0010), (.0, soletop(f_) - .001), (0, solebot(f_) + .0012), (.0012, solebot(f_)))]; v, f = grid(np.array(rows), cap1=True); M.add('Sole.' + k, v, outward(v, f), SOLE)
        hf = np.interp(np.linspace(0, 7, 70, endpoint=False), np.arange(8), np.r_[HF, HF[0]]); hs = np.interp(np.linspace(0, 7, 70, endpoint=False), np.arange(8), np.r_[HS, HS[0]]); rows = [world(k, hf * s_ + (1 - s_) * -.03, hs * s_, zz) for s_, zz in ((1., solebot(hf) + .002), (.985, .020 + 0 * hf), (.98, .001 + 0 * hf), (.96, 0 * hf))]; v, f = grid(np.array(rows), cap0=True, cap1=True); M.add('Heel.' + k, v, outward(v, f), SOLE)
        # square buckle on the outer side of the strap
        c, n, x, y = buckle_frame(k); w, h_, r_ = .0125, .0120, .0017; pts = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [w, h_]; loop = np.vstack([pts[i] + (pts[(i + 1) % 4] - pts[i]) * np.linspace(.12, .88, 8)[:, None] for i in range(4)]); cc_ = c + loop[:, :1] * x + loop[:, 1:] * y; v, f = tube(cc_, r_, 8, up=n, closed=True, caps=False); M.add('ShoeBuckle.' + k, v, f, BRASS)
    return M.p
def cl(Z, A): r = np.random.default_rng(3); o = 0 * Z; return o + .0010 * np.sin(A * 4 + Z * 60) * np.sin(Z * 45 + A) + .0008 * np.sin(A * 7 - Z * 90)
def buckle_frame(k):
    b = BT[k]; ph = 1.25; u = float(strap_u(np.array(ph))); c = b.pt(u, ph, .0046); n = un(b.pt(u, ph, .02) - b.pt(u, ph, 0.)); e = b.pt(float(strap_u(np.array(ph + .15))), ph + .15, .0046) - c; x = un(e - n * (e @ n)); return c, n, x, np.cross(n, x)
