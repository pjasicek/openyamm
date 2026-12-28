"""Claude round, step 2: everything he wears, fitted by rays to the new skin. build(res) -> pieces; res 0 = game mesh, 1 = detailed source for the bake.
The leather vest is cut from the skin itself (vest()), so it can never stand off or sink in; belt, wraps and plates measure the section of the body below them."""
from geo import *
from headform import headform
from scipy.ndimage import gaussian_filter1d as gf
LEG = {s: ST[(S['leg'][ST] > .5).all(1) & (SV[ST, 0] * s > 0).all(1)] for s in (-1, 1)}
TRUNK = ST[(S['arm'][ST] < .3).all(1)]
ARMT = {s: ST[(S['arm'][ST] > .55).all(1) & (SV[ST, 0] * s > 0).all(1)] for s in (-1, 1)}
class Limb:
    """cross-sections of a limb: polar(level) gives centre and radius by angle (0 = front, 90 = his left)"""
    def __init__(s, o, R, tri, n=36): s.o, s.R, s.tri, s.n = A(o, float), R, tri, n; s.c = {}
    def polar(s, q, sig=1.0):
        k = round(float(q), 1)
        if k not in s.c:
            an = np.arange(s.n) * 2 * np.pi / s.n; d = np.c_[np.sin(an), 0 * an, np.cos(an)] @ s.R.T; o = s.o + s.R @ A([0, -q, 0])
            for _ in range(2):
                r = rays(np.tile(o, (s.n, 1)), d, s.tri); bad = np.isnan(r); r[bad] = np.nanmedian(r); r = np.minimum(r, 1.6 * np.median(r)); pts = o + d * r[:, None]; o = (pts.max(0) + pts.min(0)) / 2 if _ == 0 else o
            s.c[k] = (o, r)
        o, r = s.c[k]; return o, gf(r, sig, mode='wrap') if sig else r
    def at(s, q, a, sig=1.0):
        """point and outward direction on the skin at level q, angle a (radians)"""
        o, r = s.polar(q, sig); a = np.asarray(a, float); rr = np.interp(np.mod(a, 2 * np.pi), np.arange(s.n + 1) * 2 * np.pi / s.n, np.r_[r, r[0]]); d = np.stack([np.sin(a), 0 * a, np.cos(a)], -1) @ s.R.T; return o, rr, d
def leg(s): b = 'B_L_' if s > 0 else 'B_R_'; return Limb(B[b + 'Calf'], np.eye(3), LEG[s])
def arm(s): b = 'B_L_' if s > 0 else 'B_R_'; return Limb(B[b + 'UpperArm'], Rz(s * SPREAD), ARMT[s])
# ------------------------------------------------------------------------------------------------ vest
def polyline(px, py, pts):
    """signed distance (positive inside) to a band of changing half-width along a polyline [(x, y, half)...]"""
    best = np.full(len(px), -1e3)
    for (x0, y0, h0), (x1, y1, h1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy), 0, 1); best = np.maximum(best, h0 + t * (h1 - h0) - np.hypot(px - x0 - t * dx, py - y0 - t * dy))
    return best
def smax(a, b, k=14.): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
_near = cKDTree(SV)
def skin_near(p, k=5): d, i = _near.query(p, k); q = 1 / np.maximum(d, 3) ** 2; q /= q.sum(1, keepdims=True); n = unit(np.einsum('ij,ijk->ik', q, SN[i])); s = np.einsum('ij,ijk->ik', q, SV[i]); return p - n * ((p - s) * n).sum(1)[:, None], n
XC = 1022.                                                                           # height of the crossing on the breast bone
def harness_path():
    """middle line of one strap on the skin, 3D: shoulder, breast, crossing on the breast bone, round the other side's ribs, crossing on the spine. u = distance from the middle plane; the second strap is its mirror"""
    m = c1([(850, -10), (1000, -8), (1200, 8), (1300, 40), (1400, 70)]); tri = TRUNK; hit = lambda o, d: A(o) + A(d) * rays(A([o]), A([d], float), tri)[0]
    fr = lambda u, y: hit([u, y, float(m(y))], [0, 0, 1]); bk = lambda u, y: hit([u, y, float(m(y))], [0, 0, -1]); sd_ = lambda th, y: hit([0, y, float(m(y))], [np.sin(np.radians(th)), 0, np.cos(np.radians(th))])
    up = [hit([u, 1230., z], [0, 1, 0]) for u, z in ((163, 28), (166, 62), (168, 96))]
    pts = [bk(0, 1140), bk(34, 1168), bk(76, 1222), bk(118, 1282)] + up + [fr(158, 1305), fr(132, 1255), fr(110, 1180), fr(88, 1132), fr(54, 1080), fr(0, XC)]          # straight from shoulder to crossing when he throws the head back (Hit f17), so also under the chin
    low = [fr(0, XC), fr(72, 990), fr(128, 968), sd_(66, 980), sd_(90, 1003), sd_(115, 1022), bk(118, 1042), bk(58, 1092), bk(0, 1140)]          # it touches the belt at the flank (nb1, sa4)
    o = []
    for q in (pts, low):
        q = A(q); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = PchipInterpolator(t, q)(np.linspace(0, t[-1], 260)); o.append(skin_near(x)[0])
    return o
def harness_field():
    """signed distance to the edge of the two straps, measured in space along the body and not in a front view: they keep their width over the shoulder and round the ribs"""
    f = np.full(len(SV), -1e3); up, low = harness_path()
    for s_ in (-1, 1):
        for q, h in ((up, 46.), (low, 45.)): f = np.maximum(f, h - cKDTree(q * [s_, 1, 1]).query(SV)[0])
    return np.minimum(np.minimum(f, 60 * (.3 - S['hk'])), 90 * (.62 - S['arm']))
def cut(v, f, W, field, at=0.):
    """the part of a triangle mesh with field > at; new points on the crossing edges"""
    F = field - at; inside = F > 0; n = inside[f].sum(1); faces = f[n == 3].tolist(); new = {}; V, WW, FF = [v], [W], [field]
    def pt(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: t = F[k[0]] / (F[k[0]] - F[k[1]]); t = min(max(t, .04), .96); new[k] = len(v) + len(new); V.append((v[k[0]] * (1 - t) + v[k[1]] * t)[None]); WW.append((W[k[0]] * (1 - t) + W[k[1]] * t)[None]); FF.append([at])
        return new[k]
    for tri in f[(n > 0) & (n < 3)]:
        p = []
        for a, b in zip(tri, np.roll(tri, -1)):
            if inside[a]: p.append(a)
            if inside[a] != inside[b]: p.append(pt(a, b))
        faces += [p[:3]] + ([[p[0], p[2], p[3]]] if len(p) == 4 else [])
    f2 = A(faces); V = np.vstack(V); WW = np.vstack(WW); FF = np.concatenate(FF); u, f2 = np.unique(f2.ravel(), return_inverse=True); return V[u], f2.reshape(-1, 3), WW[u], FF[u]
def rim(f):
    e = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); _, i, c = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True); return e[i[c == 1]]
def smooth_field(F, n=6):
    from scipy.sparse import coo_matrix
    i, j = ST.ravel(), np.roll(ST, 1, 1).ravel(); i, j = np.r_[i, j], np.r_[j, i]; M = coo_matrix((1 / np.bincount(i, minlength=len(SV))[i], (i, j)), shape=(len(SV),) * 2).tocsr()
    for _ in range(n): F = .5 * F + .5 * (M @ F)
    return F
VF = smooth_field(harness_field(), 3)
VEST_T = 9.
def vest_patch():
    """outer face of the vest as an open sheet over the skin (for the decimation), with its thickness already in it"""
    v, f, W, F = cut(SV, ST, SWD, VF); n = vnormals(v, f); from scipy.sparse import coo_matrix
    i, j = np.r_[f.ravel(), np.roll(f, 1, 1).ravel()], np.r_[np.roll(f, 1, 1).ravel(), f.ravel()]; M = coo_matrix((1 / np.bincount(i, minlength=len(v))[i], (i, j)), shape=(len(v),) * 2).tocsr(); edge = np.zeros(len(v), bool); edge[rim(f).ravel()] = True
    o = v + n * VEST_T; base = o.copy()
    for _ in range(8): o = np.where(edge[:, None], o, .5 * o + .5 * (M @ o))                       # leather bridges the small furrows
    lift = ((o - v) * n).sum(1); o += n * np.clip(7.5 - lift, 0, None)[:, None]; roll = np.clip(F / 18, 0, 1); o -= n * (5.5 * (1 - roll) ** 2)[:, None]      # rounded towards the edge
    return o, f, W, F
def vest_walls(v, f):
    """the cut edge: from the outer sheet down into the skin"""
    e = rim(f); ids = np.unique(e); k = {a: len(v) + i for i, a in enumerate(ids)}; p, q = skin_near(v[ids]); down = p - q * 5.; w = []
    for a, b in e: w += [(b, a, k[a]), (b, k[a], k[b])]
    return np.vstack([v, down]), np.vstack([f, A(w)]), ids
# ------------------------------------------------------------------------------------------------ belt
import cloth
trunk = Limb([0, 0, 0], np.eye(3), TRUNK, 48)
def belt_edge(a): c = (1 - np.cos(a)) / 2; return 858 + 26 * c + 5 * np.sin(2 * a + .7), 934 + 88 * c + 5 * np.sin(3 * a + 1.1)
_blt = {}
def belt_r(a, y):
    """radius of the belt's outer face: the skin with its furrows bridged"""
    k = int(round(y / 12.)) * 12
    def lay(k):
        if k not in _blt:
            r = np.full(48, 0.); an = np.arange(48) * np.pi / 24; o = np.tile([0, k, 0.], (48, 1)); t = rays(o, np.c_[np.sin(an), 0 * an, np.cos(an)], TRUNK); ov = vest_over(k, an); t = np.where(np.isnan(t), np.nanmedian(t), t); t = np.maximum(t, ov); q = gf(np.maximum(t, gf(t, 2.6, mode='wrap')), 1.2, mode='wrap'); _blt[k] = np.maximum(q, t) 
        return _blt[k]
    y0 = np.floor(y / 12.) * 12; f = (y - y0) / 12.; q0, q1 = lay(int(y0)), lay(int(y0) + 12); an = np.arange(49) * np.pi / 24; i = lambda q: np.interp(a % (2 * np.pi), an, np.r_[q, q[0]]); return i(q0) * (1 - f) + i(q1) * f
def vest_over(y, an):
    """where the vest runs under the belt it is thicker there"""
    o = np.tile([0, y, 0.], (len(an), 1)); r = rays(o, np.c_[np.sin(an), 0 * an, np.cos(an)], TRUNK); r = np.where(np.isnan(r), 200, r); p = o + np.c_[np.sin(an), 0 * an, np.cos(an)] * r[:, None]; q = _near.query(p)[1]; return r + VEST_T * smooth(-6, 6, VF[q])
def beltw(v):
    """the lower edge goes with the hips, as the skirt under it does; nothing of the thighs"""
    w = skinweights(v, 10, S['arm'] < .3, 'trunk'); w[:, [ix['B_R_Thigh'], ix['B_L_Thigh']]] = 0; w /= w.sum(1, keepdims=True); t = np.clip((v[:, 1] - 870) / 560, 0, 1); q = np.zeros_like(w); q[:, ix['B_Pelvis']] = 1 - t; q[:, ix['B_Spine']] = t; return .2 * w * t[:, None] + q * (1 - .2 * t[:, None])
def skirt_r(a, y):
    """radius of the mail just under the belt"""
    a = float(a) % (2 * np.pi); t = np.clip((a - cloth.A0) / (2 * np.pi - 2 * cloth.A0), 0, 1); q = cloth.rest('B', np.full(9, t), np.linspace(0, .3, 9)); return np.interp(-y, -q[:, 1], np.hypot(q[:, 0], q[:, 2]))
def belt(n=28, rows=((0, -14), (.02, 5), (.10, 11), (.5, 12), (.90, 11), (.98, 5), (1, -14))):
    rings = []
    for t, lift in rows:
        ring = []
        for a in np.arange(n) * 2 * np.pi / n: lo, hi = belt_edge(a); y = lo + t * (hi - lo); r = belt_r(a, y) + lift - (42 * np.exp(-((a - np.pi) / .42) ** 2) if lift < 0 else 0); q_ = smooth(.45, .04, t) * smooth(25, 45, np.degrees(np.arccos(np.cos(a)))) * (lift > 0); r = r * (1 - q_) + min(r, skirt_r(a, y) + 11) * q_; ring.append([r * np.sin(a), y, r * np.cos(a)])
        rings.append(ring)
    return loft('Belt', 'Leather', rings, beltw)
# ------------------------------------------------------------------------------------------------ wraps of pelt
def pelt(name, limb, bonew, levels, n, lift, s, res, seed, squash=None, rag=.20):
    """overlapping bands of hide wound round the limb: each starts tight under the one above and ends in uneven tufts"""
    rng = np.random.default_rng(seed); out = []
    for k, (q0, q1, tilt) in enumerate(levels):
        an = np.arange(n) * 2 * np.pi / n + (k % 2) * np.pi / n; ph = rng.uniform(0, 6.3); big = np.interp(np.arange(n), np.arange(0, n + 3, 3), rng.uniform(-1, 1, len(np.arange(0, n + 3, 3)))); L = q1 - q0
        tuft = np.where(np.arange(n) % 2 == 0, 1., -.55) * rng.uniform(.6, 1.15, n); rings = []
        for t, h in ((-.06, -9), (.03, lift * .62), (.38, lift * 1.02), (.74, lift * 1.22), (1., lift * 1.05), (.80, -3)) if res else ((-.05, -8), (.05, lift * .75), (.66, lift * 1.2), (1., lift * 1.05), (.80, -3)):
            ring = []
            for j, a in enumerate(an):
                sl = tilt * np.sin(a - ph); q = q0 + t * L + sl; edge = smooth(.5, 1, t)
                if t == 1.: q += L * (rag * tuft[j] + .6 * rag * big[j])
                elif t == .80: q += L * .05 * big[j]
                elif t < .1: q += L * .5 * rag * big[j]
                o, r, d = limb.at(q, a); hh = h + (3.2 * np.sin(3 * a + ph) + 2.2 * big[j]) * min(1, t * 3) * (h > 0) + (5.5 * tuft[j] * edge if t == 1. else 0)
                if squash is not None: hh *= squash(a) if h > 0 else 1
                ring.append(o + d * (r + hh))
            rings.append(ring)
        pc = loft(name, 'Fur', rings, bonew); col = np.repeat(np.arange(len(rings) - 1), 2 * n) * 0 + np.tile(np.repeat(np.arange(n), 2), len(rings) - 1); pale = np.sin(2 * np.pi * (np.arange(n) / n * 2 + k * .37 + seed * .21)) + .5 * np.sin(2 * np.pi * np.arange(n) / n * 5 + seed) > (.35 if k % 2 else .15); pc.fmat = np.where(pale[col], 'Hide', 'Fur'); out.append(pc)
    return out
def cord(name, limb, bonew, q, tilt, ph, lift, n, rad, sides=4, squash=None):
    pts = []
    for a in np.arange(n) * 2 * np.pi / n: o, r, d = limb.at(q + tilt * np.sin(a - ph), a); pts.append(o + d * (r + lift * (squash(a) if squash is not None else 1)))
    return tube(name, 'Cord', pts, rad, bonew, sides, loop=True)
def boneshard(name, limb, bonew, q, a, ang, length, rad, lift, n=5):
    o, r, d = limb.at(q, a); down = limb.R @ A([0, -1., 0]); side = np.cross(d, down); t = np.cos(ang) * side + np.sin(ang) * down; c = o + d * (r + lift); pts = [c + t * x * length - d * (x * x * length * .55) for x in (-.5, -.36, 0, .36, .5)]; return tube(name, 'Bone', pts, [rad * 1.25, rad * 1.1, rad * .72, rad, rad * 1.3], bonew, n, up=d)
# ------------------------------------------------------------------------------------------------ plates
def plate(name, limb, bonew, a0, shape, lift, cols, ridge, thick=8., levels=None):
    """a curved leaf of steel: shape rows (level, half width in mm, extra lift); front face, back face and edge"""
    F, K = [], []
    for q, hw, ex in shape:
        rf, rk = [], []
        o, r0, _ = limb.at(q, a0, 2.5) if levels is None else limb.at(min(max(q, levels[0]), levels[1]), a0, 2.5); shift = limb.R @ A([0, -1., 0]) * (q - (q if levels is None else min(max(q, levels[0]), levels[1]))); o = o + shift; rad = r0 + lift + ex; rloc = gf(limb.polar(q if levels is None else min(max(q, levels[0]), levels[1]))[1], 2.6, mode='wrap')
        for t in np.linspace(-1, 1, cols):
            a = a0 + t * hw / max(rad * 1.12, 60); d = limb.R @ A([np.sin(a), 0, np.cos(a)]); rl = np.interp(a % (2 * np.pi), np.arange(limb.n + 1) * 2 * np.pi / limb.n, np.r_[rloc, rloc[0]]); rr = .35 * rad + .65 * (rl + lift + ex) + ridge * (1 - abs(t)) ** 1.6 - ridge * .3 * abs(t); rf.append(o + d * rr); rk.append(o + d * (rr - thick - ridge * .55 * (1 - abs(t))))
        F.append(rf); K.append(rk)
    rings = [f + k[::-1] for f, k in zip(F, K)]; pc = loft(name, 'Steel', rings, bonew, True, True); pc.front = A(F); return pc
def studs(name, mat, pts, dirs, r, W, n=5):
    o = []
    for p, d in zip(pts, dirs):
        u = unit(np.cross(d, X + .3 * Y)); w = np.cross(d, u); an = np.arange(n) * 2 * np.pi / n; ring = np.outer(np.cos(an), u) + np.outer(np.sin(an), w); o.append(loft(name, mat, [p + ring * r - d * 3, p + ring * r * .78 + d * r * .42], W, False, True, None) if n > 5 else loft(name, mat, [p + ring * r - d * 3], W, False, True, None)); q = o[-1]; q.v[-1] += d * r * (.28 if n > 5 else .95)
        t = q.v[q.f]
        if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d).sum() < 0: q.f = q.f[:, ::-1]      # an open cone has no volume to tell its outward side: the direction of the stud does
    return o
# ------------------------------------------------------------------------------------------------ head
HEAD = B['B_Head']
def hmap(x, y, z):
    """a place on the old head (offset from its joint) on the new one"""
    return headform(HEAD + A([x * .84, 45 + (y - 45) * (1.13 if y < 45 else 1.), z * .85]))
RIM, CZ, HX, HZ, TOP = 1412., 264., 111., 138., 150.; DX = 2.5                       # DX > 2: from the front the dome is rounder than an ellipse
def dome(y, a, off=0.):
    """helmet shell: a round cap, 222 x 276 mm at the rim, top 150 mm above it"""
    k = np.clip((y - RIM) / TOP, 0, 1); s = np.sqrt(1 - k * k); return A([(HX * (1 - k ** DX) ** (1 / DX) + off) * np.sin(a), y, CZ + (HZ * s + off) * np.cos(a)])
def rimy(a): return 11 * np.cos(a)                                                  # higher over the brows, lower in the nape
def crest_path(m):
    b = np.linspace(0, np.pi, m); path = [[0, RIM + TOP * np.sin(q), CZ + HZ * np.cos(q)] for q in b]
    return A([[0, RIM - 56, CZ + HZ + 13], [0, RIM - 30, CZ + HZ + 9]] + path[:-1] + [[0, RIM - 14, CZ - HZ]])
def cross_path(m):
    """the band from ear to ear over the crown, just behind the horns"""
    b = np.linspace(0, np.pi, m); z = CZ + 12; k = np.sqrt(1 - ((z - CZ) / HZ) ** 2); path = [[HX * k * np.sign(np.cos(q)) * abs(np.cos(q)) ** (2 / DX), RIM + TOP * k * np.sin(q) ** (2 / DX), z] for q in b]; path[0][1] = path[-1][1] = RIM + 6; return A(path)
def strap_of(path, W, hi, side):
    """a flat iron strap along a path on the dome: half width W, height hi; side = its direction across"""
    c = []
    for i, q in enumerate(path):
        t = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]); nn = unit(np.cross(t, side)); nn = nn if nn @ (q - A([0, 1440, CZ])) > 0 else -nn; w = np.interp(i, range(len(path)), np.broadcast_to(W, len(path))); h = np.interp(i, range(len(path)), np.broadcast_to(hi, len(path)))
        c.append([q + side * a_ * w + nn * b_ for a_, b_ in ((-1, -9), (-1, h * .6), (-.8, h), (.8, h), (1, h * .6), (1, -9))])
    return c
def helmet(res):
    n = 40 if res else 20; an = np.arange(n) * 2 * np.pi / n; h = 'B_Head'; o = []
    lv = [(40, -70), (40, -12), (2, -8), (-5, -2), (-5, 5), (0, 7), (23, 6), (27, 1)] + [(y, 0) for y in ((50, 74, 96, 114, 128, 138, 146) if res else (62, 96, 122, 141))]
    rows = [[dome(max(RIM + y, RIM), a, off) + Y * (min(y, 0) + rimy(a) * (y < 30)) for a in an] for y, off in lv]
    pc = loft('Helmet', 'Steel', rows, h, True, True); f = pc.f; pc.v[-1] = [0, RIM + TOP + 1, CZ]; pc.fmat = np.where(np.arange(len(f)) < 2 * n * 7, 'Iron', 'Steel'); o.append(pc)
    # crest: one strap of iron from the nose over the top to the neck; a second, broad one from ear to ear with big pale studs
    m = 34 if res else 15; path = crest_path(m); W = np.full(len(path), 17.); W[:4] = [8, 12, 19, 18]; hi = np.full(len(path), 7.); hi[:2] = [5, 6]; o.append(loft('Crest', 'Iron', strap_of(path, W, hi, X), h, True, True))
    m = 34 if res else 13; path = cross_path(m); o.append(loft('Cross band', 'Iron', strap_of(path, 21., 5., Z), h, True, True))
    for s in (-1, 1):                                                              # long thin horns, out of the dome in front of the cross band, down past the brow
        pts = [(66, 1506, 326), (96, 1524, 336), (128, 1514, 349), (150, 1484, 360), (159, 1446, 368), (157, 1406, 373), (149, 1370, 377), (140, 1344, 380)]
        pts = A([[s * x, y, z] for x, y, z in pts], float); r = [16.5, 16, 14.5, 12.5, 10, 7.5, 4.5, 1.2]
        if res: q = np.linspace(0, 7, 22); pts = np.stack([PchipInterpolator(range(8), pts[:, k])(q) for k in range(3)], 1); r = list(PchipInterpolator(range(8), r)(q)); r = [x * (1 + .05 * np.sin(i * 2.4)) for i, x in enumerate(r)]
        o.append(tube('Horn', 'Horn', pts, r, h, 16 if res else 7, Y)); d = unit(pts[3 if res else 1] - pts[0]); o.append(tube('Horn base', 'Iron', [pts[0] + d * 2, pts[0] + d * 17, pts[0] + d * 22], [21, 20.5, 17], h, 16 if res else 8, Y))
    q = np.radians([26, 52, 112, 138, 160]); q = np.r_[q, -q]; o += studs('Rim stud', 'Brass', [dome(RIM + 11, a, 6) + Y * rimy(a) for a in q], [unit(A([np.sin(a), 0, np.cos(a)])) for a in q], 6, h, 8 if res else 4)
    c = A([0, 1425, CZ + 12.]); path = cross_path(61); k = [4, 11, 18, 25, 35, 42, 49, 56]; o += studs('Band stud', 'Brass', [path[i] + unit(path[i] - c) * 4.5 for i in k], [unit(path[i] - c) for i in k], 11, h, 9 if res else 6)
    c = A([0, 1440, CZ]); path = crest_path(34); k = (5, 11, 26, 32); o += studs('Crest stud', 'Brass', [path[i] + unit(path[i] - c) * 6 for i in k], [unit(path[i] - c) for i in k], 8, h, 8 if res else 4)
    return o
def face(res):
    o = []
    for s in (-1, 1):
        n = 12 if res else 6; an = np.arange(n) * 2 * np.pi / n; rows = [[hmap(s * 48 + a_ * np.cos(t), -4 + b_ * np.sin(t), 119 + z) for t in an] for a_, b_, z in ((19, 11, -4), (8.5, 8.5, 5), (4, 5, 7))]; e = loft('Eyes', 'White', rows, 'B_Head', False, True, None); q = e.v[e.f]; 
        if (fnormals(e.v, e.f)[:, 2]).sum() < 0: e.f = e.f[:, ::-1]
        e.fmat = np.array(['White'] * (2 * n) + ['Amber'] * (2 * n) + ['Dark'] * n); o.append(e)
        pts = [(43, -110, 148), (45, -99, 166), (47, -89, 171), (46.5, -77 + 1.5 * s, 171), (44.5, -67 + 3 * s, 169)]; r = [8.5, 11, 9.5, 6.5, 1.8]
        if not res: pts, r = [pts[0], pts[1], pts[2], pts[4]], [9, 12, 10.5, 2]
        o.append(tube('Tusk', 'Horn', [hmap(s * x, y, z) for x, y, z in pts], A(r) * .60, 'Jaw', 12 if res else 6))
    return o
# ------------------------------------------------------------------------------------------------ all pieces but skin and vest
import cloth
def sheet(sh, part, mat, nc, nr, thick, lift, c0=0., c1_=1., f1=None, f0=0., hemw=0.):
    """cloth with two faces and a closed edge, hung on the net of joints"""
    T = np.linspace(c0, c1_, nc); G = np.array([[(t, f0 + (f - f0 * f) * (1. if f1 is None else f1(t))) for t in T] for f in np.linspace(0, 1, nr)]); t, f = G[..., 0].ravel(), G[..., 1].ravel(); a = cloth.rest(sh, t, f, lift + thick / 2); b = cloth.rest(sh, t, f, lift - thick / 2); lip = smooth(.72, 1, np.repeat(np.linspace(0, 1, nr), nc))[:, None]; a = a + (b + 2.5 * unit(a - b) - a) * lip      # the edge thins out: laid on, no hard lip
    e = np.zeros((nr, nc), bool); e[-1] = e[:, 0] = e[:, -1] = True; e = e.ravel(); n = nr * nc; F = grid(nr, nc, False); v = np.vstack([a, b]); W = np.vstack([cloth.weights(sh, t, np.minimum(f, 1))] * 2); q = v[F]; out = q.mean(1) * [1, 0, 1]
    if (fnormals(v, F) * out).sum() < 0: F = F[:, ::-1]
    ids = np.arange(n).reshape(nr, nc); loop_ = np.r_[ids[:, 0], ids[-1, 1:], ids[:-1, -1][::-1]]; w = []
    for p, q_ in zip(loop_, loop_[1:]): w += [(p, q_, q_ + n), (p, q_ + n, p + n)]
    w = A(w); m = fnormals(v, w); c = v[w].mean(1); mid = v.mean(0); down = A([0, -1., 0]); k = 2 * (nr - 1)
    if (m[k:k + 2 * (nc - 1)] @ down).sum() < 0: w = w[:, ::-1]
    pc = Piece(part, mat, v, np.vstack([F, F[:, ::-1] + n, w]), W); fm = np.array([mat] * len(pc.f), dtype='U12')
    if hemw: row = np.repeat(np.arange(nr - 1), 2 * (nc - 1)); last = (row + .5) / (nr - 1) > (.8 if sh == 'B' else .667); fm[:len(F)][last] = 'Leather'; fm[len(F):2 * len(F)] = 'Leather'; fm[2 * len(F):] = 'Leather'
    pc.fmat = fm; return pc
RAG = c1([(0, .52), (.06, .78), (.12, .93), (.19, 1.02), (.26, 1.05), (.33, .96), (.39, .86), (.46, .93), (.52, .89), (.58, .76), (.65, .72), (.71, .79), (.77, .73), (.84, .62), (.91, .66), (.96, .56), (1, .42)])
def rag_hem(t): """long over his right thigh, slanting up to the left one: four soft tongues of different length, no saw (sa0, nd0)"""; return RAG(t) + .012 * np.sin(47 * t + 1.) + .010 * np.sin(83 * t)
def buckle(res):
    def on(a, y, l): r = belt_r(np.array(a), y) + l; return A([r * np.sin(a), y, r * np.cos(a)])
    n = 28 if res else 14; an = np.arange(n) * 2 * np.pi / n; W = lambda v: np.tile(beltw(A([[0, 898., 215.]])), (len(v), 1)); ring = [on(68 * np.cos(t) / 215, 905 + 34 * np.sin(t), 25) for t in an]
    disc = [[on(k * 61 * np.cos(t) / 215, 905 + k * 28 * np.sin(t), l) for t in an] for k, l in ((1, 16), (.86, 26), (.45, 30))]          # clear of the loincloth that slides under it
    d = loft('Buckle', 'Iron', disc, W, False, True, None)
    if fnormals(d.v, d.f)[:, 2].sum() < 0: d.f = d.f[:, ::-1]
    return [tube('Buckle', 'Steel', ring, 11, W, 8 if res else 5, Z, True), d]
def limbw(v, b):
    """skin weights without the next bone up: what is tied round the shin does not bend with the thigh"""
    w = skinweights(v, 8); k = v[:, 1] < 470; w[np.ix_(k, [ix[b + 'Thigh']])] = 0; return w / np.maximum(w.sum(1, keepdims=True), 1e-9)
def rigidw(names):
    """one weight for a whole plate, shared by the named joints only: a plate that takes a little of the thigh or the foot swings off the shin"""
    def f(v): w = skinweights(v, 6).mean(0); m = np.zeros(NJ); m[[ix[k] for k in names]] = 1; w = w * m; return np.tile(w / w.sum(), (len(v), 1))
    return f
SPIKES = ((1356., (.80, .60, .05), 122, 15.), (1286., (.70, .42, .56), 116, 15.), (1162., (.20, -.30, .93), 112, 14.))          # height on his left strap, direction, length, radius
def spikes(res):
    """three long iron spikes in a row on his left strap, from the collar to the breast, each on a small washer and carried by the skin below it"""
    o = []; m = np.nonzero((SV[:, 0] > 60) & (SV[:, 2] > 20))[0]
    for y, d, L, R in SPIKES:
        i = m[np.argmax(VF[m] - 1.5 * abs(SV[m, 1] - y))]; c, n = SV[i], SN[i]; close = np.linalg.norm(SV - c, axis=1) < 38; w0 = SWD[close].mean(0); W = lambda v, w0=w0: np.tile(w0, (len(v), 1)); t = unit(unit(A(d)) + .35 * n); b = c + n * (VEST_T - 1); bend = A([0, 6., 0])
        o.append(tube('Spike base', 'Iron', [b - n * 4, b + n * 5, b + n * 8] if res else [b - n * 4, b + n * 7], [R * 1.75, R * 1.75, R * 1.2] if res else [R * 1.8, R * 1.4], W, 14 if res else 6))
        o.append(tube('Spike', 'Iron', [b, b + t * L * .25, b + t * L * .5, b + t * L * .8 + bend * .5, b + t * L + bend] if res else [b, b + t * L * .5, b + t * L + bend], [R, R * .86, R * .64, R * .32, 1.2] if res else [R * 1.1, R * .66, 1.4], W, 12 if res else 6))
    return o
def vest_studs(res):
    """eight large gold studs in pairs: one on each strap above the crossing, two at its top, two at its bottom, one on each lower strap (sprite nb0, nd0, wc0, fc0)"""
    o = []; m = np.nonzero((SV[:, 2] > 0) & (S['arm'] < .3) & (S['hk'] < .2))[0]
    for u, y in ((82, 1118), (37, 1050), (29, 1000), (102, 980)):
        for s in (-1, 1): i = m[np.argmin(np.hypot(SV[m, 0] - s * u, SV[m, 1] - y))]; w = SWD[i]; o += studs('Vest stud', 'Brass', [SV[i] + SN[i] * (VEST_T - 1)], [SN[i]], 16, lambda v, w=w: np.tile(w, (len(v), 1)), 12 if res else 7)
    return o
def build(res=0):
    hi = bool(res); o = helmet(hi) + face(hi) + buckle(hi) + spikes(hi) + vest_studs(hi); o.append(belt(72 if hi else 26, ((0, -14), (.01, 9), (.05, 12), (.12, 10), (.15, 12), (.5, 13), (.85, 12), (.88, 9), (.95, 10), (.99, 5), (1, -14)) if hi else ((0, -14), (.03, 11), (.5, 14), (.97, 9), (1, -14))))
    o.append(sheet('B', 'Skirt', 'Mail', 68 if hi else 21, 24 if hi else 6, 6.5, 0, hemw=1)); o.append(sheet('F', 'Rag', 'Green', 67 if hi else 23, 20 if hi else 5, 5.5, 10, .0, 1., rag_hem))
    if hi: o += scales()
    for s in (-1, 1):
        b = 'B_L_' if s > 0 else 'B_R_'; L, M = leg(s), arm(s); q = lambda y, L=L: L.o[1] - y; sd = 'L' if s > 0 else 'R'; skw = lambda v: limbw(v, b); n = 40 if hi else 14
        o += pelt('Shin pelt', L, skw, [(q(398), q(262), 9)], n, 15, s, hi, 5 + s, rag=.30) + pelt('Shin pelt', L, skw, [(q(300), q(208), 8)], n, 23, s, hi, 25 + s, rag=.30) + pelt('Shin pelt', L, skw, [(q(232), q(138), 9)], n, 32 if s < 0 else 28, s, hi, 35 + s, rag=.30)
        o += pelt('Bicep pelt', M, skw, [(112, 186, 13), (158, 232, 11), (204, 262, 8)], n, 19, s, hi, 11 + s, rag=.34)
        for y, t, p in ((344, 11, .4), (272, 11, 2.2), (204, 9, 1.)): o.append(cord('Shin cord', L, skw, q(y), t, p, 19 if y > 300 else 26 if y > 250 else 31, 30 if hi else 10, 5.5, 8 if hi else 3))
        o.append(cord('Bicep cord', M, skw, 172, 11, .7, 22, 30 if hi else 10, 5, 8 if hi else 3))
        for y, a, g_ in ((330, 1.9, .5), (238, 2.7, -.6)): o.append(boneshard('Shin bone', L, skw, q(y), a * s, g_ * s, 92, 9.5, 23, 9 if hi else 5))
        o.append(boneshard('Bicep bone', M, skw, 206, 1.35 * s, .5 * s, 84, 9, 27, 9 if hi else 5))
        # cloth round the forearm, cords over it
        rows = []; nn = 40 if hi else 12
        for t, h in ((-.03, -7), (.0, 6), (.25, 7), (.5, 5), (.75, 7), (1, 6), (1.03, -7)):
            if not hi and t in (.25, .75): continue
            ring = []
            for a in np.arange(nn) * 2 * np.pi / nn: c, r, d = M.at(436 + 132 * t + 3 * np.sin(3 * a), a); ring.append(c + d * (r + h + (1.6 * np.sin(26 * t + 2 * a) if hi and 0 < t < 1 else 0)))
            rows.append(ring)
        o.append(loft('Wrap', 'Green', rows, skw))
        for y, t, p in ((474, 7, .4), (532, 7, 2.2)): o.append(cord('Wrap cord', M, skw, y, t, p, 9, 30 if hi else 9, 4.5, 8 if hi else 3))
        # plates
        sh = [(q(148), 10, 28), (q(182), 34, 28), (q(250), 58, 20), (q(330), 72, 8), (q(400), 66, 5), (q(450), 46, 7), (q(492), 23, 10), (q(515), 4, 12)]
        fine_ = lambda S_, k=24: [tuple(PchipInterpolator(range(len(S_)), A(S_, float)[:, c])(x) for c in range(3)) for x in np.linspace(0, len(S_) - 1, k)]
        g0 = plate('Greave', L, rigidw([b + 'Calf']), s * np.radians(12), fine_(sh) if hi else sh, 10, 19 if hi else 5, 13, 8., (q(440), q(170))); o.append(g0)
        ch = [(320, 30, 9), (336, 66, 8), (385, 92, 7), (450, 90, 6), (520, 72, 6), (566, 36, 6)]
        g1 = plate('Cuff', M, rigidw([b + 'Forearm', b + 'ForearmTwist']), s * np.radians(84), fine_(ch) if hi else ch, 9, 25 if hi else 7, 3, 6., (350, 560)); o.append(g1)
        for g_, ks in ((g0, (.36, .62)), (g1, (.30, .66))):
            F = g_.front
            for k in ks:
                for t in (.14, .86):
                    i, j = k * (len(F) - 1), t * (F.shape[1] - 1); a_, b_ = int(i), int(j); u, w = i - a_, j - b_; p = (F[a_, b_] * (1 - u) + F[a_ + 1, b_] * u) * (1 - w) + (F[a_, b_ + 1] * (1 - u) + F[a_ + 1, b_ + 1] * u) * w; d = unit(np.cross(F[a_ + 1, b_] - F[a_, b_], F[a_, b_ + 1] - F[a_, b_])); lm = L if g_ is g0 else M; ax = lm.R @ A([0, 1., 0]); q_ = p - lm.o; q_ = q_ - ax * (q_ @ ax); d = d if d @ q_ > 0 or g_ is g0 and d[2] > 0 else -d      # away from the axis of the limb, not from its origin
                    W0 = g_.W[0]; o += studs('Plate stud', 'Brass', [p], [d], 7, lambda v, W0=W0: np.tile(W0, (len(v), 1)), 8 if hi else 4)
        toes = SV[S['parts'] == 'Toes' + sd]
        for i, x in enumerate((-58, -11, 23, 54, 81)):
            t = toes[abs(toes[:, 0] - s * (135 + x)) < 8 - i * .6]; tip = t[:, 2].max(); n_ = 12 if hi else 5; an = np.arange(n_) * 2 * np.pi / n_; r = 13.5 - i * 1.6; z0 = tip - 15 + i * .5; hy = lambda z, t=t: np.max(t[abs(t[:, 2] - z) < 5][:, 1]); y0, dy = hy(z0 - 4), np.clip((hy(z0 + 3) - hy(z0 - 15)) / 18, -.9, 0)
            o.append(loft('Nails' + sd, 'Tooth', [[[s * (135 + x) + r * k * np.cos(a), y0 + dy * ((18 - i) * k * np.sin(a) + 4) + h, z0 + (18 - i) * k * np.sin(a)] for a in an] for k, h in ((1, -6), (.95, .8), (.5, 2.6))], b + 'Toe0', True, True))
    return o
def scales():
    """rows of overlapping scales on the mail"""
    o = []; an = np.arange(8) * np.pi / 4
    for sh, rows, cols, f1 in (('B', 18, 92, .81),):                       # half the size of the first round (merged_1.md point 16)
        for i in range(rows):
            for j in range(cols):
                t = (j + .5 + .5 * (i % 2)) / (cols + .5); f0 = .02 + i * (f1 - .02) / rows; dt, df = .56 / cols, 1.35 * (f1 - .02) / rows; rings = []
                for f, w, l in ((0, .8, 2), (.55, 1, 4), (.86, .72, 5.2), (1, .2, 5.6)):
                    tt = np.clip(t + w * dt * np.array([-1, -.5, 0, .5, 1, .5, 0, -.5]), 0, 1); ff = np.full(8, min(f0 + f * df, .97)); ll = l + np.array([0, 1.5, 2, 1.5, 0, -2, -2, -2]); rings.append(cloth.rest(sh, tt, ff, 3.2 + ll))
                t_ = np.tile(np.clip(t + 0 * an, 0, 1), 4); f_ = np.repeat([min(f0 + f * df, .97) for f in (0, .55, .86, 1)], 8); o.append(loft('Scale', 'Mail', rings, cloth.weights(sh, t_, f_), True, True))
                k = o[-1]; k.W = k.W if len(k.W) == len(k.v) else np.vstack([k.W, k.W[:len(k.v) - len(k.W)]])
    return o
def collect(ps):
    d = join(ps); d['mat'] = np.concatenate([getattr(p, 'fmat', np.array([p.mat] * len(p.f), dtype='U12')) for p in ps]); return d
def skin_part(hidden=True):
    v, f = SV, ST; W = SWD; mat = np.full(len(f), 'Skin', dtype='U12'); c = v[f].mean(1); x, y, z = c.T; g_ = S['arm'][f].max(1) < .2; loin = g_ & (y < 905) & (y > 690 + np.clip(abs(x) - 60, 0, 200) * .5)
    keep = np.ones(len(f), bool)
    if hidden:                                                                       # what no view can reach: skull under the helmet, body under vest and belt
        keep &= ~((z > 100) & (g_ | (S['hk'][f].min(1) > .5)) & (y > 1438 + 11 * np.clip((z - CZ) / HZ, -1, 1)) & (np.hypot(x / HX, (z - CZ) / HZ) < 1.06)); keep &= ~(VF[f].min(1) > 16); a = np.arctan2(x, z) % (2 * np.pi); lo, hi = belt_edge(a); back = smooth(95, 115, np.degrees(np.arccos(np.cos(a)))); keep &= ~(g_ & (y > lo + 8 + 26 * back) & (y < hi - 34) & (back < .3))          # behind nothing is cut: the bare back shows down into the belt, and from below one looked in through the cut
    ap = np.arctan2(v[:, 0], v[:, 2]); bk = smooth(80, 110, np.degrees(np.arccos(np.cos(ap)))) * (S['arm'] < .2); v = v - SN * (17 * bk * smooth(800, 850, v[:, 1]) * smooth(985, 950, v[:, 1]))[:, None]      # the seat lies deeper where the skirt comes out from under the belt
    sink = np.zeros(len(v))                                                          # skin under wraps and pelts lies deeper: the reduced bands cut corners by several mm
    for s in (-1, 1):
        M = arm(s); q = -((SV - M.o) @ M.R)[:, 1]; on = (S['arm'] > .55) * (SV[:, 0] * s > 0)
        for q0, q1, h in ((438, 566, 8.), (122, 246, 8.)): sink = np.maximum(sink, h * on * smooth(q0, q0 + 14, q) * smooth(q1, q1 - 14, q))
        y_ = SV[:, 1]; sink = np.maximum(sink, 8. * (S['leg'] > .5) * (SV[:, 0] * s > 0) * smooth(396, 380, y_) * smooth(156, 176, y_))
    ap_ = np.degrees(np.arccos(np.cos(ap))); sink = np.maximum(sink, 10. * smooth(10, 24, ap_) * (S['arm'] < .2) * smooth(598, 636, SV[:, 1]) * smooth(880, 850, SV[:, 1]))          # the hip under the skirt
    sink = np.maximum(sink, 9. * smooth(3, 13, VF))                                  # and under the vest, from just inside its edge
    v = v - SN * sink[:, None]
    hem_ = 628 + 26 * smooth(110, 180, abs(SV[:, 0])) + 10 * np.sin(SV[:, 0] * .06) + 7 * np.sin(SV[:, 2] * .09); br = (S['arm'] < .2) * smooth(-3, 3, SV[:, 1] - hem_) * smooth(850, 810, SV[:, 1]); v = v + SN * (6 * br)[:, None]      # short dark breeches: a step of 6 mm at the hem
    mat[(br[f].min(1) > .5) | (g_ & (y > 800) & (y < 905))] = 'Breeches'
    return v, f[keep], W, mat[keep]
def whole(res=0):
    v, f, W, mat = skin_part(not res); u, f = np.unique(f.ravel(), return_inverse=True); f = f.reshape(-1, 3); sk = dict(vb=v[u], f=f, W=W[u], parts=S['parts'][u].astype('U24'), mat=mat); vo, vf, vW, F = vest_patch(); vv, vf2, ids = vest_walls(vo, vf); vest = dict(vb=vv, f=vf2, W=np.vstack([vW, vW[ids]]), parts=np.full(len(vv), 'Vest', dtype='U24'), mat=np.full(len(vf2), 'Strap', dtype='U12')); return sk, vest, collect(build(res))
def merge(ds):
    n = 0; o = {k: [] for k in ('vb', 'f', 'j', 'w', 'parts', 'mat')}
    for d in ds:
        if 'j' not in d: d['j'], d['w'] = pack(d['W'])
        for k in o: o[k].append(d[k] + n if k == 'f' else d[k])
        n += len(d['vb'])
    return {k: np.concatenate(v) for k, v in o.items()}
if __name__ == '__main__':
    import sys
    for res, name in ((0, 'raw'), (1, 'high')) if len(sys.argv) < 2 else ((int(sys.argv[1]), ('raw', 'high')[int(sys.argv[1])]),):
        sk, ve, ge = whole(res); d = merge([sk, ve, ge]); print(name, 'skin', len(sk['f']), 'vest', len(ve['f']), 'gear', len(ge['f'])); np.savez(P / f'work/c/{name}.npz', **d)
        if not res: [print('  %-14s %5d' % (p, (ge['parts'][ge['f'][:, 0]] == p).sum())) for p in np.unique(ge['parts'])]; np.savez(P / 'work/c/pieces.npz', **{f'{n}_{k}': v for n, q in (('skin', sk), ('vest', ve), ('gear', ge)) for k, v in q.items()})
