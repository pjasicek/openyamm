"""Step 2: the mummified head, sculpted with signed distances in head space (metres, origin between the ear holes, face to -y, x>0 his left). Layout measured on the head masters
(1 px = .335 mm) and on the sprite. Writes work/head.npz: 'Head' (skin with neck), 'Eye.L/R', 'Teeth'. Place: PLACE (head space -> rest space). `fine` = 1.1 mm grid."""
import sys
from geo import *
import sdf
from sdf import Field, ell, ball, tube as cone, box, func, half, lattice
H = .0011 if 'fine' in sys.argv else .0018
PIVOT = np.array([0, -.060, 1.868])            # where the ear axis lies in the rest pose
def M(p, k): return [(a * k, *b) for a, *b in p]
rng = np.random.default_rng(4)
EY = np.array([.0415, -.1500, .0185]); ER = .0185
F = Field((-.150, -.262, -.30), (.150, .125, .20), H)
# ---- skull
F.add(ell((0, -.030, .062), (.1010, .116, .117)), k=0).add(ell((0, -.108, .062), (.0900, .098, .108)), k=.04).add(ell((0, .012, .030), (.084, .072, .072)), k=.05)
F.add(ell((0, -.128, .000), (.076, .074, .070)), k=.03)                                  # core of the face
F.add(ell((0, -.170, -.040), (.0500, .043, .036)), k=.022)                               # upper jaw
for k in (1, -1):
    F.groove(ell((k * .108, -.118, .060), (.022, .048, .046)), .0085, .024)             # temple
    F.add(cone(M([(.006, -.2060, .0300), (.024, -.2125, .0325), (.046, -.2065, .0378), (.066, -.1890, .0435), (.0800, -.1630, .0460), (.0850, -.1440, .0360), (.0850, -.1370, .0160)], k), [.0105, .0125, .0120, .0108, .0092, .0078, .0070], 34), k=.014)     # brow: a hard bar, low at the nose, rising outward
    F.add(ell((k * .0150, -.2045, .0480), (.0095, .0085, .0120)), k=.011)               # frown knot
    F.add(cone(M([(.026, -.1960, -.0130), (.048, -.1880, -.0100), (.070, -.1660, -.0040), (.0850, -.1330, .0040), (.0920, -.0900, .0080), (.0920, -.0500, .0100)], k), [.0095, .0125, .0125, .0100, .0080, .0070], 34), k=.016)   # cheekbone and its arch
    F.add(cone(M([(.0820, -.0320, -.0080), (.0780, -.0180, -.0400), (.066, -.0120, -.0620)], k), [.014, .015, .010], 14), k=.02)      # behind the ear, down to the neck
# ---- lower jaw: a bone of its own under tight skin, turned open
for k in (1, -1): F.add(cone(M([(.000, -.1960, -.1230), (.022, -.1930, -.1240), (.046, -.1680, -.1190), (.066, -.1240, -.1070), (.0800, -.0760, -.0860), (.0850, -.0540, -.0580), (.0860, -.0500, -.0200)], k), [.0180, .0178, .0150, .0135, .0135, .0125, .0110], 40), k=.018)
F.add(ell((0, -.1930, -.1280), (.0300, .0230, .0260)), k=.018)                           # bony chin
for k in (1, -1): F.add(ell((k * .0165, -.2040, -.1350), (.0130, .0120, .0120)), k=.014)
F.add(ell((0, -.1700, -.0920), (.0440, .0360, .0180)), k=.016)                           # gum of the lower jaw
F.add(ell((0, -.110, -.080), (.062, .064, .046)), k=.03)                                 # floor of the mouth
# ---- cheeks: hollow, with cords of dried muscle from the cheekbone to the jaw
for k in (1, -1):
    F.cut(ell((k * .0900, -.1300, -.0520), (.0205, .0500, .0330), (0, 0, k * 14)), k=.024)
    F.cut(ell((k * .0700, -.1760, -.0540), (.0140, .0200, .0240)), k=.020)
    for q, r in (([(.0800, -.1400, -.0050), (.0750, -.1300, -.0500), (.0700, -.1230, -.0980)], (.0050, .0040, .0050)), ([(.0880, -.1120, .0000), (.0820, -.1010, -.0450), (.0770, -.0940, -.0900)], (.0056, .0046, .0056)), ([(.0660, -.1650, -.0080), (.0590, -.1660, -.0380), (.0520, -.1690, -.0700), (.0480, -.1700, -.1000)], (.0048, .0038, .0044, .0050)), ([(.0900, -.0800, .0000), (.0870, -.0730, -.0400), (.0830, -.0700, -.0800)], (.0060, .0052, .0060))): F.add(cone(M(q, k), list(r), 24), k=.0085)
# ---- neck: thin, two strong tendons, windpipe; it runs back and down into the chest
NK = [(0, -.036, -.050), (0, -.022, -.110), (0, -.004, -.170), (0, .010, -.260)]
F.add(cone(NK, [.058, .052, .052, .062], 24, ((0, 1, 0), 1.12)), k=.030)
for k in (1, -1): F.add(cone(M([(.074, -.016, -.030), (.060, -.040, -.090), (.036, -.062, -.160), (.018, -.066, -.225), (.012, -.062, -.280)], k), [.0120, .0110, .0100, .0095, .010], 30), k=.012); F.add(cone(M([(.040, .020, -.030), (.030, .030, -.100), (.034, .042, -.180), (.046, .052, -.260)], k), [.014, .014, .015, .018], 24), k=.026)
F.add(cone([(0, -.092, -.100), (0, -.070, -.150), (0, -.052, -.215), (0, -.044, -.280)], [.0110, .0125, .0125, .012], 24), k=.012)
for i in range(6): z = -.120 - i * .022; F.groove(cone([(-.030, -.070 + .0 * i, z), (0, -.088 + i * .006, z - .003), (.030, -.070, z)], .0018, 12), .0018, .004)
# ---- sockets, eyeballs in lids
for k in (1, -1):
    F.cut(ell((k * .0430, -.2020, .0180), (.0310, .0440, .0195), (0, k * -9, 0)), k=.007)
    F.cut(ell((k * .0425, -.1740, .0190), (.0280, .0270, .0190), (0, k * -9, 0)), k=.006)
    c = EY * [k, 1, 1]; lid = None
    def slit(x, y, z, c=c, k=k):
        """the open eye: narrow, lower at the nose, corners pointed"""
        a = (x - c[0]) * k; b = z - c[2] - a * .22; w = np.clip(1 - (a / .0200) ** 2, 0, 1); up, lo = .0132 * w ** .4, .0080 * w ** .6; return np.maximum(np.maximum(np.maximum(b - up, -b - lo), y - c[1] + .004), np.abs(a) - .0190)
    e = ball(c, ER + .0042); q = func(e.lo - .004, e.hi + .004, lambda x, y, z, e=e: e.fn(x, y, z)); F.add(q, k=.006); F.cut(func(c - .024, c + .024, slit), k=.0022); F.cut(ball(c, ER + .0002), k=0)
    F.add(cone([c + [k * a, -math.sqrt(max((ER + .0040) ** 2 - a * a - b * b, 1e-6)), b] for a, b in ((-.0185, .0020), (-.011, .0098), (.000, .0140), (.010, .0150), (.0170, .0110))], [.0010, .0012, .0012, .0012, .0010], 20), k=.004)      # upper rim: one straight line down to the nose
    F.add(cone([c + [k * -.0165, -.0135, -.0085], c + [k * .000, -.0165, -.0140], c + [k * .0170, -.0110, -.0070]], [.0012, .0020, .0012], 16), k=.004)        # one bag
# ---- nose hole: a pear with a thin wall, sharp bone rim
F.add(cone([(0, -.200, .036), (0, -.2060, .022), (0, -.2120, .0150)], [.0095, .0080, .0062], 16, ((1, 0, 0), .8)), k=.010)
for k in (1, -1): F.add(cone(M([(.0040, -.2115, .0140), (.0135, -.2090, -.0020), (.0185, -.2055, -.0190), (.0100, -.2075, -.0275), (0, -.2095, -.0280)], k), [.0048, .0050, .0052, .0046, .0046], 26), k=.0065)
for k in (1, -1): F.cut(ell((k * .0076, -.2130, -.0080), (.0076, .0360, .0172), (0, k * -15, 0)), k=.0022)
F.cut(ell((0, -.2160, .0040), (.0048, .0200, .0085)), k=.002)
# ---- mouth: open, corners down, dry lips drawn in creases over the gums
def mid(a): return -.0665 - .0105 * (np.abs(a) / .044) ** 2.2
def mouth(x, y, z): w = np.clip(1 - (np.abs(x) / .0445) ** 2.6, 0, 1) ** .6; b = z - mid(x); return np.maximum(np.maximum(np.maximum(b - .0125 * w - .0008, -b - .0150 * w - .0008), np.abs(x) - .0440 + .16 * np.maximum(y + .185, 0)), y + .150)
for sg in (1, -1): F.add(cone([(a, -.2120 + .0300 * (abs(a) / .044) ** 2.1 + (0 if sg > 0 else -.0010), mid(a) + sg * (.0160 * max(1 - (abs(a) / .046) ** 2.6, 0) ** .6 + .0022)) for a in np.linspace(-.0445, .0445, 17)], [.0050] + [.0064] * 15 + [.0050], 50), k=.0085)
F.cut(func((-.05, -.27, -.105), (.05, -.140, -.040), mouth), k=.0030)
for i, a in enumerate(np.r_[np.linspace(-.036, .036, 13) + rng.normal(0, .0011, 13)]):          # creases of the lips
    y_ = -.2175 + .0300 * (abs(a) / .044) ** 2.1; t_ = mid(a) + .0140; b_ = mid(a) - .0165; F.groove(cone([(a, y_, t_), (a * 1.06, y_ + .001, t_ + rng.uniform(.012, .019))], [.0011, .0004]), .0030, .0024); F.groove(cone([(a, y_, b_), (a * 1.03, y_ + .001, b_ - rng.uniform(.008, .016))], [.0011, .0004]), .0028, .0024)
# ---- wrinkles, veins, scars: laid by hand, not mirrored
def lift(q, n=40, off=0.):
    """a drawn path goes onto the skin: along the field's gradient"""
    from scipy.ndimage import map_coordinates; c = spline(q, n) if len(q) > 1 else np.asarray(q, float)
    for _ in range(14):
        g = [map_coordinates(F.d, ((c + np.eye(3)[i] * e_ - F.lo) / F.h).T, order=1, mode='nearest') for i in range(3) for e_ in (.0025, -.0025)]; d_ = map_coordinates(F.d, ((c - F.lo) / F.h).T, order=1, mode='nearest'); G_ = un(np.stack([g[0] - g[1], g[2] - g[3], g[4] - g[5]], 1)); c = c - G_ * np.clip(d_ - off, -.012, .012)[:, None] * .8
    return c
def crease(q, w, d, n=24):
    c = lift(q, n); u = np.linspace(0, 1, n); e_ = np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .5; c = c + un(np.random.default_rng(int(abs(c[0]).sum() * 1e5)).normal(size=(1, 3))) * (np.sin(u * 9) * .0008)[:, None]
    for a_ in range(0, n - 1, 6): b_ = min(a_ + 7, n); m_ = e_[a_:b_].mean(); F.groove(cone(c[a_:b_], w * (.45 + .55 * m_)), d * m_, w * 1.9)
def vein(q, r, k=.004, n=26): F.add(cone(lift(q, n, -.0006), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)), k=k)
S = lambda x, z: (x, -.2060 + 1.35 * x * x * 6 + max(z - .070, 0) ** 1.35 * 1.15, z)            # rough front surface of the forehead
for q in ([(-.052, .078), (-.024, .0735), (.004, .0800), (.030, .0745), (.058, .0820)], [(-.060, .0980), (-.030, .0930), (.002, .0990), (.026, .0940)], [(.020, .1130), (.046, .1080), (.066, .1130)], [(-.050, .1190), (-.022, .1145), (.004, .1175)]): crease([S(*p) for p in q], .0016, .0040, 30)
for q in ([(.004, .060), (.0035, .072), (.0055, .083)], [(-.0050, .060), (-.0060, .070), (-.0045, .079)]): crease([S(*p) for p in q], .0015, .0040, 12)
crease([(-.086, -.120, .110), (-.074, -.150, .118), (-.052, -.168, .132), (-.020, -.160, .154)], .0016, .0036, 40); crease([(.092, -.080, .100), (.080, -.110, .126), (.058, -.120, .150), (.030, -.105, .168)], .0016, .0036, 40)
for q, r in (([(.0900, -.1290, .058), (.0850, -.1210, .088), (.0700, -.1180, .118), (.0600, -.0850, .150)], [.0020, .0026, .0022, .0014]), ([(-.0930, -.1200, .048), (-.0890, -.1040, .082), (-.0800, -.0900, .112), (-.0750, -.0600, .134)], [.0020, .0026, .0022, .0014]), ([(-.0890, -.1040, .082), (-.0740, -.1260, .104), (-.0540, -.1420, .124)], [.0020, .0018, .0012])):
    T_ = None; vein(q, r)
for k in (1, -1):
    for a, b, c_ in ((.0, .066, -.176), (.006, .070, -.170), (.013, .073, -.163)): crease(M([(b, c_, .012 - a), (b + .012, c_ + .018, .008 - a * 1.7), (b + .018, c_ + .040, -.002 - a * 2)], k), .0011, .0024, 14)
    crease(M([(.024, -.2050, -.0220), (.034, -.1990, -.0360), (.046, -.1860, -.0540), (.052, -.1760, -.0780)], k), .0022, .0046)        # fold from the nose to the corner of the mouth
    crease(M([(.040, -.1900, -.0900), (.036, -.1960, -.1040), (.030, -.2040, -.1140)], k), .0018, .0036); crease(M([(.020, -.2160, -.1060), (0, -.2180, -.1030), (-.0, -.2180, -.1030)], k), .0020, .0036)
crease([(.030, -.200, -.128), (.012, -.2150, -.1330), (-.004, -.2160, -.1300)], .0013, .0026); crease([(-.036, -.198, -.120), (-.024, -.210, -.139), (-.010, -.214, -.147)], .0013, .0026)
sk = np.clip(1.4 - np.abs(F.d) / .012, 0, 1); rw = np.random.default_rng(21)
for x0, z0, a_, L_ in ((-.040, .135, .1, .05), (.030, .128, -.15, .05), (-.012, .066, .0, .02), (.072, .078, .6, .03), (-.074, .070, -.6, .03), (.050, .094, .1, .03), (-.050, .108, -.05, .035)): crease([(x0 - L_ / 2, -.20 + 4 * x0 * x0, z0 - math.tan(a_) * L_ / 2), (x0, -.205 + 4 * x0 * x0, z0 + .003), (x0 + L_ / 2, -.20 + 4 * x0 * x0, z0 + math.tan(a_) * L_ / 2)], .0011, .0024, 20)
for k in (1, -1):
    for i in range(9): y_ = -.186 + i * .0125 + rw.uniform(-.002, .002); crease([(k * .085, y_, -.012), (k * (.076 + .004 * rw.random()), y_ + .006, -.050), (k * .078, y_ + .014, -.088 + .004 * i)], .0010, .0022, 20)
    for i in range(5): crease([(k * (.012 + .010 * i), -.205, -.108 - .004 * i), (k * (.014 + .011 * i), -.205, -.128), (k * (.010 + .009 * i), -.190, -.150)], .0010, .0020, 16)
F.noise(.0018, .030, 3).noise(.0005, .0095, 5).noise(.0003, .0042, 9)
F.cut(func((-.05, -.27, -.105), (.05, -.140, -.040), mouth), k=.0012)
# ---- ears: pointed, a thin bowl with a rolled rim
OUT = np.array([(-.022, -.034), (-.030, -.010), (-.027, .018), (-.016, .040), (.006, .062), (.034, .086), (.050, .098), (.046, .078), (.038, .048), (.030, .020), (.018, -.008), (.004, -.034), (-.010, -.044)])            # (back, up) of the outline
def ear(k, sc=1.):
    from scipy.interpolate import splprep, splev
    base = np.array([k * .0905, -.0020, .0010]); up = un(np.array([k * .10, .06, 1.])); o1 = np.array([k * .80, -.36, 0]); out = un(o1 - up * (o1 @ up)); bk = np.cross(up, out) * k; bk = bk if bk[1] > 0 else -bk
    o_ = OUT * sc; dens = np.vstack([np.linspace(a, b, 6, endpoint=False) for a, b in zip(o_, np.roll(o_, -1, 0))]); dens = np.stack([sdf_smooth(dens[:, i]) for i in (0, 1)], 1); PL = Poly(dens)
    A_, B_ = dens, np.roll(dens, -1, 0)
    def fn(x, y, z):
        q = np.stack(np.broadcast_arrays(x - base[0], y - base[1], z - base[2]), -1).reshape(-1, 3); u, w, n = q @ bk, q @ up, q @ out; d = np.full(len(q), .05); near = (np.abs(u) < .075) & (w > -.07) & (w < .125) & (np.abs(n) < .06); i = np.flatnonzero(near)
        uw = np.c_[u, w][i]; e = np.full(len(uw), 9.); [e.__setitem__(slice(None), np.minimum(e, np.linalg.norm(uw - a__ - np.clip(((uw - a__) @ (b__ - a__)) / ((b__ - a__) @ (b__ - a__) + 1e-12), 0, 1)[:, None] * (b__ - a__), axis=1))) for a__, b__ in zip(A_, B_)]; ins = PL.has(uw); e = np.where(ins, -e, e); rim = np.clip(-e / .020, 0, 1); hh = .0085 - .0085 * rim * rim * (3 - 2 * rim) + .22 * np.clip(u[i] + .02, 0, 1) * (w[i] < .2) + 1.6 * np.maximum(w[i] - .03, 0) ** 2      # the bowl sinks behind the rim; the back edge stands off the skull
        th = .0026 + .0018 * np.exp(-((-e - .004) / .0035) ** 2); d[i] = sdf_round(e, np.abs(n[i] - hh) - th); return d.reshape(np.broadcast(x, y, z).shape)
    c = base + up * .025; return func(c - .115, c + .115, fn)
def sdf_round(a, b, r=.0022): return np.minimum(np.maximum(a, b) + 0, 0) + 0 if False else np.where((a > -r) & (b > -r), np.hypot(a + r, b + r) - r, np.maximum(a, b))
def sdf_smooth(a): return np.convolve(np.r_[a[-3:], a, a[:3]], np.array([1, 3, 5, 6, 5, 3, 1]) / 24., 'valid')
for k in (1, -1):
    F.add(ear(k, .70), k=.0050); F.add(cone(M([(.0880, -.0220, -.0300), (.0900, -.0100, -.0100), (.0885, -.0040, .0200)], k), [.0060, .0085, .0060], 14), k=.010); F.cut(ell((k * .1000, -.0160, .0000), (.0065, .0060, .0080)), k=.004)      # root, ear hole
    F.add(cone(M([(.0960, -.0260, .0060), (.1010, -.0230, -.0050), (.0980, -.0190, -.0140)], k), [.0030, .0044, .0034], 10), k=.004)
v, f = F.mesh(); f = np.asarray(f)
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as ccmp
e = edges(f); n, lab = ccmp(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v),) * 2), False); g = np.bincount(lab).argmax(); print('pieces', np.sort(np.bincount(lab))[-4:]); f = f[lab[f[:, 0]] == g]; u = np.unique(f); mp = np.full(len(v), -1); mp[u] = np.arange(len(u)); v, f = v[u], mp[f]; f = f[(v[f][:, :, 2] > -.292).all(1)]; u = np.unique(f); mp = np.full(len(v), -1); mp[u] = np.arange(len(u)); v, f = v[u], mp[f]
v = smooth(v, edges(f), 2, .5); o = Mesh(); o.add('Head', v + PIVOT, f, (.55, .57, .50))
def globe(c, r, n=24):
    rows = [[(math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)] for a in np.linspace(.08, 1.9, 14)]; q, g = grid(np.array(rows) * r + c, cap0=True); return q, g if ((q[g[0][0]] - c) @ np.cross(q[g[0][1]] - q[g[0][0]], q[g[0][2]] - q[g[0][0]])) > 0 else [p[::-1] for p in g]
for s, k in (('L', 1), ('R', -1)): q, g = globe(EY * [k, 1, 1], ER); o.add('Eye.' + s, q + PIVOT, outward(q, g), (.86, .88, .80))
TV, TF = [], []; to = 0; teeth = []
def tooth(x, z0, z1, w, t, tip, lean=0.):
    """a worn stump: root in the gum, uneven crown"""
    global to
    y = -.2045 + .0300 * (abs(x) / .044) ** 2.1; a = math.atan2(x, .055); n = np.array([math.sin(a), -math.cos(a), 0]); s = np.array([math.cos(a), math.sin(a), 0]); R_ = []
    for h, m_ in ((0, .80), (.35, 1.), (.75, .98), (.93, .5 + tip * .5), (1., tip * .55)): c = np.array([x, y, z0 + (z1 - z0) * h]) + s * lean * h - n * .0014 * h; R_.append([c + s * math.cos(b) * w * m_ + n * math.sin(b) * t * m_ for b in np.linspace(0, 2 * math.pi, 10, endpoint=False)])
    q, g = grid(R_, cap0=True, cap1=True); g = outward(q, g); TV.append(q); TF.extend([[i + to for i in p] for p in g]); to += len(q); teeth.append((x, y, z0, z1, w, t, tip, lean))
for x, L, w, tip in ((-.0275, .0105, .0036, .8), (-.0185, .0140, .0042, .7), (-.0085, .0120, .0045, .9), (.0060, .0150, .0046, .8), (.0165, .0085, .0042, .95), (.0260, .0125, .0038, .6)): tooth(x, mid(x) - .0205, mid(x) - .0205 + L + .004, w, .0030, tip, rng.uniform(-.0012, .0012))
for x, L, w, tip in ((-.0230, .0110, .0040, .6), (-.0130, .0070, .0044, .9), (.0010, .0095, .0050, .85), (.0215, .0130, .0042, .5)): tooth(x, mid(x) + .0190, mid(x) + .0190 - L - .004, w, .0032, tip, rng.uniform(-.0012, .0012))
o.add('Teeth', np.vstack(TV) + PIVOT, TF, (.80, .76, .60)); o.save(P / 'work/head.npz'); np.savez(P / 'work/head_info.npz', teeth=np.array(teeth), pivot=PIVOT, eye=EY, er=ER)
b = o.p['Head'][0] - PIVOT; print(len(f), 'quads; crown', b[:, 2].max().round(3), 'front', b[:, 1].min().round(3), 'back', b[:, 1].max().round(3), 'half width', b[np.abs(b[:, 1] + .08) < .03, 0].max().round(3), 'ears', b[:, 0].max().round(3))
c = PIVOT + [0, -.06, -.02]
if 'face' in sys.argv: sheet([o.view(a, e_, at=PIVOT + [0, -.10, .01], size=.30, res=900, persp=1.4) for a, e_ in ((0, 0), (35, 0), (-25, 25))], 3, P / 'work/tmp/face.png')
sheet([o.view(a, e_, at=c, size=.44, res=800, persp=1.4) for a, e_ in ((0, 0), (38, 4), (90, 0), (-60, 8), (180, 0), (0, 42))], 3, P / 'work/tmp/head.png')
