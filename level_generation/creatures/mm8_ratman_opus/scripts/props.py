"""Sagging belt with a worn strap end, the pouch on his right hip, and the sword (own node; y along the blade, x across it, edge at +x). props.py belt|sword"""
import sys
from sdf import *
from nb import W, Part, load, pad, tris, Tree, normals, thin
from parts import put, sweep, out, w, join
def belt():
    pt = load('Trousers'); T, src = tris(pt.f); T = T[np.array([str(x) for x in pt.m])[src] == 'pants']; t = Tree(pt.v, T); ax = np.array([0, .122, 0])
    def on(a, z, off): o = ax + [0, 0, z]; d = np.array([np.sin(a), -np.cos(a), 0]); r, i, _ = t.rays(o + d * .5, -d, .5); return o + d * (.5 - r[0] + off) if i[0] >= 0 else o + d * .13
    D_ = np.radians; kz = [(-180, .950), (-150, .915), (-125, .888), (-105, .893), (-80, .925), (-50, .958), (-20, .972), (15, .974), (50, .966), (85, .952), (120, .944), (150, .950), (180, .950)]      # angle seen from above: 0 = front, + = his left
    ve = load('Vest'); vT = tris(ve.lf)[0]; vt = Tree(ve.lv, vT)
    n = 96; a = np.linspace(-np.pi, np.pi, n, False); z = np.interp(np.degrees(a), *zip(*kz)); from scipy.ndimage import gaussian_filter1d; z = gaussian_filter1d(z, 2.2, mode='wrap'); c = np.array([on(x, y, .0032) for x, y in zip(a, z)]); rd = np.linalg.norm((c - ax)[:, :2], axis=1); u_ = (c - ax) * [1, 1, 0] / rd[:, None]
    for dz in (-.013, 0, .013): h_, i_, _ = vt.rays(c + u_ * .3 + [0, 0, dz], -u_, .45); rd = np.where(i_ >= 0, np.minimum(rd, np.linalg.norm((c - ax)[:, :2], axis=1) + .3 - h_ - .0125), rd)      # under the vest, never through it
    c[:, :2] = ax[:2] + u_[:, :2] * rd[:, None]; c = gaussian_filter1d(c, 1.6, axis=0, mode='wrap'); tn = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); nr = unit((c - ax) * [1, 1, 0]); up = unit(np.cross(nr, tn)); up = up * np.sign(up[:, 2:]); nr = np.cross(tn, up); nr = nr * np.sign((nr * (c - ax)).sum(1))[:, None]
    def strap(i, prof): r = np.array([c[i] + up[i] * x + nr[i] * y for x, y in prof]).transpose(1, 0, 2); k = len(prof); m = len(i); v = r.reshape(-1, 3); f = np.array([(q * k + s, q * k + (s + 1) % k, ((q + 1) % m) * k + (s + 1) % k, ((q + 1) % m) * k + s) for q in range(m) for s in range(k)]); return v, out(v, f)
    pd = [(-.0125, -.002), (-.0118, .0018), (-.0095, .0034), (-.0078, .0028), (0, .0036), (.0078, .0028), (.0095, .0034), (.0118, .0018), (.0125, -.002)]; pg = [(-.0125, -.0025), (-.0115, .0034), (.0115, .0034), (.0125, -.0025)]; low = np.arange(0, n, 4); D, G = [strap(np.arange(n), pd)], [strap(low, pg)]
    put('Belt', D, G, 'belt', False)
    # strap end: comes out from under the vest in front on his right and hangs over the thigh
    s = np.linspace(0, 1, 26); cz = .985 - .098 * s; aa = np.radians(-28) + np.radians(5) * np.sin(2.4 * s); q = np.array([on(x, y, .0065 + .010 * np.sin(np.pi * s_) * (1 - s_)) for x, y, s_ in zip(aa, cz, s)]); q = gaussian_filter1d(q, 2, axis=0, mode='nearest'); wd = .0205 * np.where(s > .86, np.sqrt(np.clip(1 - ((s - .86) / .14) ** 2, .06, 1)), 1.); side = unit(np.array([1., .5, 0]) * [1, 1, 0]); no = np.array([-.47, -.88, 0.]); i = [0, 9, 18, 23, 25]; put('StrapEnd', [sweep(q, no, wd, .0026 + 0 * s, .0022 + 0 * s, 18, tip=True, pw=4)], [sweep(q[i], no, wd[i], .0030 + 0 * s[i], .0026 + 0 * s[i], 4, tip=True, phase=.5, pw=8)], 'strap', False)
    # pouch
    an = np.radians(-118); z0 = .853; o = on(an, z0, 0.); nn = unit((o - ax) * [1, 1, 0]); th = np.radians(-9); e1 = np.cross([0, 0, 1.], nn); e2 = np.array([0, 0, 1.]); e1, e2 = e1 * np.cos(th) + e2 * np.sin(th), e2 * np.cos(th) - e1 * np.sin(th); e2 = unit(e2 + nn * .10); e1 = unit(np.cross(e2, nn)); nn = np.cross(e1, e2); nn = nn if nn @ (o - ax) > 0 else -nn; o = o + nn * .016; R_ = np.stack([e1, e2, nn])
    def rbox(q, c_, h, r): d = np.abs(q - c_) - (np.array(h) - r); return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - r
    def pouch(p, fine=True):
        q = (p - o) @ R_.T; x, y, z = q.T; bag = rbox(np.c_[x / (1 + .10 * ss(.03, -.06, y)), y, z - .008 * ss(.02, -.05, y)], [0, -.004, 0], [.052, .058, .019], .014); wr = .0016 * np.sin(x * 130 + 40 * y + 2) * ss(.0, -.03, y) if fine else 0
        flap = np.maximum(rbox(q, [0, .018, .0085], [.0565, .042, .0165], .0080), -(y + .016 - .013 * (x / .055) ** 2 * -1 - .010 * 0)); rim = .0014 * np.exp(-((y + .010 - .013 * (x / .055) ** 2) / .0022) ** 2) if fine else 0
        d = smin(bag - wr, flap - rim, .0015); return d
    b0, b1 = o - .11, o + .11; v, f = surface(pouch, b0, b1, .0024); v = relax(v, f, 1); vc, fc = surface(lambda p: pouch(p, False), b0, b1, .006); us, t_, _ = thin(vc, pad(fc), 190); put('Pouch', [(v, pad(f))], [(vc[us], np.c_[t_, np.full(len(t_), -1)])], 'pouch', False)
    c0 = o + R_.T @ np.array([.002, -.004, .0265]); th_ = np.linspace(0, 1, 9); 
    def stud(S, k): r = .0125; s_ = np.linspace(0, 1, k); return sweep(np.array([c0 + nn * (.0065 * np.sin(x * np.pi / 2) - .001) for x in s_]), e2, r * np.cos(s_ * np.pi / 2) + 1e-4, r * np.cos(s_ * np.pi / 2) + 1e-4, r * np.cos(s_ * np.pi / 2) + 1e-4, S, tip=True)
    put('Stud', [stud(24, 9)], [stud(7, 3)], 'stud', False)
def sword():
    """grip centre in the origin; blade 62 cm, broad, back straight, edge running up to the back near the point"""
    L0, L1 = .068, .690; n = 60; s = np.r_[np.linspace(0, .80, 30, False), np.linspace(.80, 1, 30)]; y = L0 + (L1 - L0) * s; back = -.0225 + .0035 * ss(.75, 1, s); edge = .0245 + .0050 * np.sin(np.pi * np.clip(s / .85, 0, 1)) ** 2; u = np.clip((s - .78) / .22, 0, 1); edge = edge * (1 - u ** 2.4) + (back + .0012) * u ** 2.4
    rng = np.random.default_rng(2); nick = np.zeros(n)
    for c, d, w_ in ((.17, .0020, .010), (.41, .0026, .012), (.58, .0016, .008), (.71, .0022, .010)): nick += d * np.exp(-((s - c) / w_) ** 2)
    edge = edge - nick; W_ = edge - back; tb = .0040 * (1 - .45 * s)
    def rows(k, prof): return np.array([[back[i] + W_[i] * a, y[i], b * tb[i]] for i in k for a, b in prof]), len(prof)
    pd = [(0, .80), (.04, 1.), (.20, 1.0), (.40, .92), (.66, .72), (.90, .22), (1., .03), (1., -.03), (.90, -.22), (.66, -.72), (.40, -.92), (.20, -1.), (.04, -1.), (0, -.80)]; pg = [(0, .9), (.62, .80), (1., 0), (.62, -.80), (0, -.9)]
    def grid(k, prof): v, K = rows(k, prof); m = len(k); f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(m - 1) for j in range(K)]; tip = np.array([[back[-1], L1 + .002, 0]]); v = np.vstack([v, tip]); f += [((m - 1) * K + j, (m - 1) * K + (j + 1) % K, len(v) - 1, -1) for j in range(K)]; return v, out(v, np.array(f))
    kd = np.arange(n); kg = [0, 16, 29, 38, 45, 51, 55, 58]; put('SwBlade', [grid(kd, pd)], [grid(kg, pg)], 'blade', False)
    def lathe(prof, S, sq): v, F = [], []; m = len(prof); [v.append([np.sin(a) * r * sq, yy, np.cos(a) * r]) for yy, r in prof for a in np.arange(S) / S * 2 * np.pi]; F = [(i * S + j, i * S + (j + 1) % S, (i + 1) * S + (j + 1) % S, (i + 1) * S + j) for i in range(m - 1) for j in range(S)]; v += [[0, prof[0][0], 0], [0, prof[-1][0], 0]]; F += [((j + 1) % S, j, m * S, -1) for j in range(S)] + [((m - 1) * S + j, (m - 1) * S + (j + 1) % S, m * S + 1, -1) for j in range(S)]; v = np.array(v, float); return v, out(v, np.array(F))
    yy = np.linspace(-.060, .056, 90); wrap = .0012 * np.abs(np.sin((yy + .06) / .0115 * np.pi)) ** .7; gr = .0135 + .0018 * np.sin((yy + .06) / .116 * np.pi) + wrap; put('SwGrip', [lathe(list(zip(yy, gr)), 24, 1.18)], [lathe([(-.060, .0142), (0, .0160), (.056, .0142)], 7, 1.18)], 'grip', False)
    put('SwCollar', [lathe([(.054, .0165), (.0555, .0200), (.0585, .0215), (.0640, .0218), (.0675, .0200), (.0695, .0170)], 28, 1.35)], [lathe([(.054, .0190), (.0600, .0218), (.0695, .0180)], 7, 1.35)], 'collar', False)
    a = np.linspace(.12, np.pi - .30, 18); pm = [(-.081 - .0205 * np.cos(x), .0215 * np.sin(x)) for x in a]; pm = [(yy_, r) for yy_, r in pm]; put('SwPommel', [lathe(pm, 26, 1.)], [lathe([(-.1010, .0060), (-.0930, .0185), (-.0790, .0218), (-.0660, .0165), (-.0600, .0110)], 7, 1.)], 'pommel', False)
if __name__ == '__main__': [globals()[x]() for x in sys.argv[1:]]
