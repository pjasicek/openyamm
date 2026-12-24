"""Step 1d: vest with collar and lapels, midriff, belt, sash, trousers (detailed mesh) on work/suit.npz. Regions are implicit fields on the form, cut exactly; tubes are grids.
low.py imports this file and builds the game mesh from the same functions. Writes work/garments.npz. Heights in metres, read off references_hd/01_front.png, 02_back.png, 03_left.png, 05_belt.png."""
from limb import *
TEAL, TEALD, LEATHER, TAN, RED, GREY, SKIN, BRASS, STEEL = (.17, .40, .35), (.10, .24, .21), (.36, .22, .13), (.62, .42, .26), (.62, .15, .11), (.62, .61, .62), (.80, .62, .54), (.66, .47, .28), (.72, .73, .76)
rg = np.load(P / 'work/body_rig.npz'); J = {str(n): j for n, j in zip(rg['bn'], rg['J'])}; JT = {str(n): j for n, j in zip(rg['bn'], rg['JT'])}; S_ = Mesh.load(P / 'work/suit.npz'); sv, sF, _ = S_.p['Suit']; sF = np.asarray(sF); fm = np.load(P / 'work/form.npz'); sT = tri(sF); BODY = Tree(sv, sT); m = Mesh(); PI = math.pi
def cloth(p, amp, k=(26, 26, 26), seed=0):
    """low, broad unevenness of worn cloth (sum of sines), metres"""
    r = np.random.default_rng(seed); o = 0
    for i in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin((p @ (d * k)) * r.uniform(.7, 1.9) + r.uniform(0, 6.3)) / 7
    return o * amp
wrap_ = lambda a: (a + PI) % (2 * PI) - PI
gs = lambda x, w: np.exp(-(x / w) ** 2)
# ------------------------------------------------------------------ trunk map
tk = fm['arm'][sT].mean(1) < .45; TR = Trunk(Tree(sv, sT[tk]), z0=.90, z1=1.42, blur=(3, 3), rmax=.18)
for _ in range(3): TR.r = np.maximum(TR.r, gaussian_filter(TR.r, (9, 9), mode=('nearest', 'wrap')) * ss(1.06, 1.14, TR.z)[:, None])
TR.r = gaussian_filter(TR.r, (3, 3), mode=('nearest', 'wrap'))
# ------------------------------------------------------------------ vest
VEE = [(.0005, .90), (.0005, 1.300), (.010, 1.322), (.022, 1.350), (.034, 1.378), (.044, 1.404), (.054, 1.430), (.064, 1.448), (.080, 1.470), (.090, 1.70)]      # edge of the opening: |x|, z
HEM = [(0, 1.146), (.012, 1.131), (.036, 1.094), (.048, 1.0935), (.080, 1.101), (.12, 1.106), (.17, 1.107), (.40, 1.107)]              # hem over metres from the middle, round to the back
AY, AZ, ARY, ARZ = -.014, 1.366, .064, .084                  # armhole seen from the side: an ellipse
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
smin = lambda a, b, k: -smax(-a, -b, k)
def armhole(p, w):
    """> 0 on the trunk side of the armhole"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; x0 = np.interp(z, [1.27, 1.30, 1.36, 1.42, 1.46], [.134, .131, .126, .130, .134]); e = (np.hypot((y - AY) / ARY, (z - AZ) / ARZ) - 1) * .066; d = smax(x0 - x, e, .012); return smin(d, smin(.152 - x, (.60 - w) * .10, .02), .03)
def vest_fields(p, w):
    a, r = TR.local(p); u = np.abs(p[:, 0]); s = np.abs(a) * .125; hem = p[:, 2] - np.interp(np.where(np.abs(a) < .5, u, np.maximum(s, .034)), *np.array(HEM).T); vee = np.where((p[:, 1] < -.02) & (np.abs(a) < 1.5), poly_dist(u, p[:, 2], np.array(VEE)[::-1] * 1.), .05); neck = 1.462 - p[:, 2]; return hem, vee, armhole(p, w), neck, a, s
SEAM_F = [(.082, 1.29), (.074, 1.24), (.068, 1.18), (.069, 1.10)]; SEAM_B = [(.125, 1.33), (.095, 1.29), (.066, 1.24), (.054, 1.18), (.052, 1.10)]
def vest_off(p, f, relief=True):
    hem, vee, arm, neck, a, s = f; z = p[:, 2]; o = .0052 + .0030 * ss(1.24, 1.13, z) + .0015 * ss(.03, 0, hem) + .0078 * ss(1.146, 1.119, z) + .0016 * (p[:, 0] > -.004) * (np.abs(a) < .6) * ss(.05, .0, np.abs(p[:, 0]))     # her left front lies over the right one
    fr = np.abs(a) < 1.45
    for b in (1.276, 1.225, 1.176): r = np.hypot(p[:, 0] - .007, z - b); t = np.arctan2(z - b, np.abs(p[:, 0] - .007)); o = o + fr * .0022 * np.cos(t * 7) * ss(.070, .012, r) * ss(.004, .014, r) * np.cos(t) ** 2          # pulls at the buttons
    o = o + fr * (.0030 * gs(z - (1.205 - .25 * s), .010) * ss(.02, .05, s) * ss(.13, .08, s) - .002 * gs(z - (1.190 - .25 * s), .009) * ss(.02, .05, s) * ss(.13, .08, s))                           # one fold under the bust
    if relief:
        ed = np.minimum(np.minimum(hem, arm), 9); o = o + .0009 * ss(.0125, .0115, ed) - .0011 * gs(ed - .0120, .0011) - .0006 * gs(ed - .0045, .0008) - .0020 * ss(.003, 0, ed)
        for L, sel in ((SEAM_F, fr), (SEAM_B, ~fr)): q = np.where(fr, np.abs(p[:, 0]), np.abs(p[:, 0])); d = np.abs(poly_dist(q, z, L)); o = o - sel * (.0012 * gs(d, .0012) - .0005 * gs(d - .0035, .0015))
        o = o - .0016 * gs(p[:, 0] + .004, .0011) * fr * (z < 1.305) + cloth(p, .0022, (30, 30, 34), 3)
    return o
v3, F3, a3 = cc(sv, sF, 1, fm['arm'][:, None]); n3 = vnorm(v3, tri(F3)); f = vest_fields(v3, a3[:, 0]); g = np.minimum(np.minimum(np.minimum(f[0], f[1]), f[2]), f[3]); k = v3[:, 2] > 1.08; f3 = tri(F3); f3 = f3[k[f3].all(1)]; vv, vf, vn, vw = clip(v3, f3, g, n3, a3); vn = un(vn); vw = vw[:, 0]
import scipy.sparse as sp
def biggest(v, f, *at): e = edges(np.asarray(f)); lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2))[1]; k = np.bincount(lb[f[:, 0]]).argmax(); o = compact(v, f[lb[f[:, 0]] == k], *at); return (o[0], np.array(o[1]), *o[2:])
vv, vf, vn, vw = biggest(vv, vf, vn, vw)
def hug(p): a, r = TR.local(p); return np.maximum(0, TR.R(a, p[:, 2]) - r) * ss(1.40, 1.30, p[:, 2]) * ss(1.6, 1.2, np.abs(a))        # cloth spans the hollow between the breasts
VQ = vv - np.c_[0 * vw, hug(vv), 0 * vw]; VFi = vest_fields(vv, vw); vo = VQ + vn * vest_off(vv, VFi)[:, None]; m.add('Vest', vo, vf, TEAL); vi = VQ + vn * .0015; m.add('Vest.lining', vi, vf[:, ::-1], TEALD)
for i, l in enumerate(border(vf)):
    l = np.array(l); a_, b_ = vo[l], vi[l]; gv, gf = grid(np.stack([a_, (a_ + b_) / 2, b_])); m.add('Vest.rim%d' % i, gv, [x[::-1] for x in gf], TEAL)
VT = Tree(vo, vf)
# ------------------------------------------------------------------ buttons
def dome(c, n, r, h, S=24, R=6):
    x = un(np.cross(n, [0.3, .2, .9])); y = np.cross(n, x); a = np.linspace(0, 2 * PI, S, endpoint=False); rows = [c + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r * q + n * h * z for q, z in ((.9, -.5), (1.0, 0), (.98, .30), (.8, .66), (.45, .92), (.15, 1.0))][:R]; v, f = grid(np.array(rows), cap1=True); return v, outward(v, f)
BTN = []
for z in (1.276, 1.225, 1.176): o = np.array([[.007, -.4, z]]); d, i, _ = VT.ray(o, [0, 1, 0]); c = o[0] + [0, d[0], 0]; _, _, _, _, n = VT.near(c[None]); BTN.append((c, un(n[0] * [.6, 1, .6]))); v, f_ = dome(c, BTN[-1][1], .0082, .0058); m.add('Button%d' % len(BTN), v, f_, BRASS)
# ------------------------------------------------------------------ collar and lapels: thin closed sheets laid over vest and neck
_hd = Mesh.load(P / 'work/head.npz').p['Skin']; NT = Tree(_hd[0], tri(np.asarray(_hd[1]))); SURF = Tree(np.vstack([vo, _hd[0]]), np.vstack([vf, tri(np.asarray(_hd[1])) + len(vo)]))
def lay(q, off):
    """pushes the points of a sheet out until they stand off metres clear of vest and skin (off: per point)"""
    sh = q.shape; q = q.reshape(-1, 3).copy(); off = np.broadcast_to(off, sh[:-1]).ravel()
    for _ in range(4): d, _, c, _, n = SURF.near(q); s_ = np.where(((q - c) * n).sum(1) < 0, -d, d); k = np.clip(off - s_, 0, .05); q += n * k[:, None]
    return q.reshape(sh)
def front(x, z, off): o = np.c_[np.ravel(x), np.full(np.size(x), -.5), np.ravel(z)]; d = SURF.ray(o, [0, 1, 0])[0]; return np.c_[o[:, 0], -.5 + d - off, o[:, 2]].reshape(np.shape(x) + (3,))
def slab(name, q, th, col, relief=None, flip=False, close=True):
    """closed sheet: outer face q (rows, cols, 3), inner face th behind it, edges rounded over"""
    n = vnorm(*grid_t(q)).reshape(q.shape) * (-1 if flip else 1); o = q if relief is None else q + n * relief[..., None]; e = np.minimum.reduce(np.broadcast_arrays(np.arange(q.shape[0])[:, None], np.arange(q.shape[0])[::-1, None], np.arange(q.shape[1])[None], np.arange(q.shape[1])[None, ::-1])); i = q - n * th; o = np.where((e == 0)[..., None], (o + i) / 2 + n * th * .12, o); i = np.where((e == 0)[..., None], o, i); v1, f1 = grid(o, close_u=False); v2, f2 = grid(i, close_u=False); fs = f1 + [[x + len(v1) for x in g[::-1]] for g in f2]; v = np.vstack([v1, v2]); u, inv = np.unique(np.round(v, 7), axis=0, return_inverse=True); inv = inv.ravel(); fs = [[int(inv[x]) for x in g] for g in fs]; m.add(name, u, outward(u, fs), col)
def grid_t(q): v, f_ = grid(q, close_u=False); return v, tri(f_)
LAP_I = np.array([(.0015, 1.302), (.011, 1.324), (.022, 1.350), (.034, 1.378), (.044, 1.404), (.051, 1.430), (.0535, 1.448)]); LAP_O = np.array([(.0060, 1.306), (.0225, 1.337), (.046, 1.366), (.072, 1.389), (.0955, 1.4060), (.1140, 1.4215), (.0800, 1.4480)]); LAP_T = np.array([0, .17, .36, .56, .73, .87, 1.])
def lapel(sx, nt, nw, off=.0042):
    t = np.linspace(0, 1, nt) if np.ndim(nt) == 0 else np.asarray(nt); w = np.linspace(0, 1, nw) if np.ndim(nw) == 0 else np.asarray(nw); I = np.stack([np.interp(t, LAP_T, LAP_I[:, k]) for k in (0, 1)], -1); O_ = np.stack([np.interp(t, LAP_T, LAP_O[:, k]) for k in (0, 1)], -1); q = I[:, None] + (O_ - I)[:, None] * w[None, :, None]; b = .0028 * np.sin(PI * w)[None] * np.minimum(t * 3, 1)[:, None] + .0016 * ss(.75, 0, w)[None]; p = front(sx * q[..., 0], q[..., 1], .0); return lay(p + np.array([0, -1., 0]) * b[..., None], off + b)
COL_F = np.array([(.0530, -.056, 1.436), (.0545, -.036, 1.462), (.0540, -.016, 1.484), (.0500, .008, 1.497), (.0400, .030, 1.504), (.0210, .046, 1.507), (0, .050, 1.508)]); COL_E = np.array([(.1080, -.050, 1.4400), (.0990, -.034, 1.4560), (.0900, -.012, 1.4640), (.0800, .016, 1.4640), (.0620, .044, 1.4580), (.0330, .062, 1.4520), (0, .068, 1.4500)])
COL_F = np.vstack([COL_F[:-1] * [-1, 1, 1], COL_F[::-1]]); COL_E = np.vstack([COL_E[:-1] * [-1, 1, 1], COL_E[::-1]])
def collar(nu, nw, off=.0036, th=.0032):
    """from her right front corner round the back to the left one; w 0 = foot of the stand inside, .3 fold, 1 outer edge"""
    u = np.linspace(0, 1, nu) if np.ndim(nu) == 0 else np.asarray(nu); w = np.linspace(0, 1, nw) if np.ndim(nw) == 0 else np.asarray(nw); F_ = spline(COL_F, 0, u) if False else np.stack([np.interp(u, np.linspace(0, 1, 200), gaussian_filter(spline(COL_F, 200)[:, k], 3)) for k in range(3)], 1); E_ = np.stack([np.interp(u, np.linspace(0, 1, 200), gaussian_filter(spline(COL_E, 200)[:, k], 1.5)) for k in range(3)], 1); q = F_[:, None] + (E_ - F_)[:, None] * w[None, :, None]; b = .0055 * np.sin(PI * np.clip(w, 0, 1)) ** .8; dn = un(np.c_[F_[:, :2] * [1, 1.2], .045 * np.ones(len(F_))]); q = q + dn[:, None] * b[None, :, None]; lim = off + th * 0 + .0020 * ss(.35, 0, w)[None] + 0 * u[:, None]; ov = ss(.10, .04, np.minimum(u, 1 - u))[:, None] * .0034; r = lay(q, lim + ov); r = gaussian_filter(r, (nu / 40 if np.ndim(nu) == 0 else .6, nw / 14 if np.ndim(nw) == 0 else 0, 0), mode='nearest') if np.ndim(nu) == 0 else r; return r
def edge_rel(sh, L0, L1):
    """relief of a topstitched edge on a sheet; L0, L1 sizes in metres"""
    a = np.linspace(0, 1, sh[0])[:, None] * L0; b = np.linspace(0, 1, sh[1])[None] * L1; e = np.minimum(np.minimum(a, L0 - a), L1 - b); return -.0007 * gs(e - .006, .0009) + .0004 * gs(e - .003, .002)
if __name__ == '__main__':
    for sx, k in ((1, 'L'), (-1, 'R')): q = lapel(sx, 90, 40); slab('Lapel.' + k, q, .0032, TEAL, relief=edge_rel(q.shape, .16, .06), flip=sx > 0)
    q = collar(150, 36); slab('Collar', q, .0028, TEAL, relief=edge_rel(q.shape, .34, .06), flip=False)

# ------------------------------------------------------------------ midriff: the skin between the points of the vest and the belt
def ringband(name, z, off, col, S=420, relief=None, zf=lambda a: 0 * a, lip=.0016, back=.0008):
    """a cloth or leather band round the trunk: z (n), off (n) from below up; open edges run back to the form"""
    a = np.linspace(-PI, PI, S, endpoint=False); Z = np.asarray(z)[:, None] + zf(a)[None]; O_ = np.broadcast_to(np.asarray(off)[:, None], Z.shape).copy(); A = np.broadcast_to(a, Z.shape); O_ = O_ if relief is None else O_ + relief(A, Z, O_); p = TR.pt(A, Z, O_); lo = [TR.pt(A[0], Z[0] + .004, back + 0 * a), TR.pt(A[0], Z[0] + .0004, O_[0] - lip)]; hi = [TR.pt(A[-1], Z[-1] - .0004, O_[-1] - lip), TR.pt(A[-1], Z[-1] - .004, back + 0 * a)]; v, f_ = grid(np.concatenate([np.array(lo), p, np.array(hi)])); m.add(name, v, outward(v, f_), col)
# ------------------------------------------------------------------ sash and belt
SZ0, SZ1, BZ0, BZ1 = .998, 1.077, 1.067, 1.117
rng = np.random.default_rng(4); FO = [(rng.uniform(-PI, PI), rng.uniform(.10, .92), rng.uniform(.6, 1.5), rng.uniform(-.22, .22), rng.uniform(.05, .09), rng.uniform(1.6, 3.0)) for _ in range(26)]
def sash_z(a): return -.006 * np.cos(a) * (np.abs(a) < PI / 2) + .004 * np.cos(2 * a)
WR = ((.0062, .55), (.0050, .50), (.0056, .46))                # three rounds of the cloth, one over the other: bulge, place of its crest
def sash_line(i, a):
    """height of the i-th line between the rounds (0 lower edge, 3 upper edge), as a share of the sash; the rounds run a little across and draw together at the knot"""
    a = np.asarray(a, float); k = ss(1.1, .12, np.abs(a)); s = i / 3 + (0 if i in (0, 3) else .085 * np.sin(a + 1.4 + 2.2 * i) + .035 * np.sin(3 * a + 2.6 * i)); m = .40; return s + (m + (s - m) * .72 - s) * k * (1 if i in (1, 2) else .55 if i == 0 else 0)
def sash_pt(a, q, fine=True):
    """q 0..3: round and place in it. -> height, offset"""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float)); i = np.clip(np.floor(q), 0, 2).astype(int); t = q - i; l0 = np.choose(i, [sash_line(j, a) for j in range(3)]); l1 = np.choose(i, [sash_line(j + 1, a) for j in range(3)]); v = l0 + (l1 - l0) * t; z = SZ0 + (SZ1 - SZ0) * v + sash_z(a); h = np.choose(i, [w[0] for w in WR]); c = np.choose(i, [w[1] for w in WR]); u = np.where(t < c, t / c, (1 - t) / (1 - c)); o = .0082 + h * np.sin(PI / 2 * np.clip(u, 0, 1)) ** .75 + .0030 * ss(.6, .15, np.abs(a)) * np.sin(PI * np.clip(v, 0, 1))
    if fine:
        for a0, v0, L_, sl, w_, h_ in FO: da = wrap_(a - a0); t_ = da / L_; env = np.exp(-(t_ * 1.6) ** 4) * ss(.0, .5, np.abs(a)); s_ = (v - v0 - .35 * sl * t_) / (w_ * .8); o = o + .55 * h_ * 1e-3 * env * (np.exp(-s_ * s_) - .5 * np.exp(-(s_ + 1.6) ** 2))
        o = o + .0011 * np.sin(v * 46 + 1.5 * np.sin(2 * a) + 2 * i) * ss(1.5, .2, np.abs(a))
    return z, o
def belt_z(a): return -.004 * np.cos(a) * (np.abs(a) < PI / 2)
BUCK = TR.pt(np.array([0.]), np.array([BZ0 + .010]), np.array([.0215]))[0]      # middle of the ring buckle
def ring_buckle(S=72, K=16, R=.0305, r=.0052):
    a = np.linspace(0, 2 * PI, S, endpoint=False); c = BUCK + np.stack([R * np.cos(a), -.000 + .010 * (np.cos(a) ** 2), R * .98 * np.sin(a)], -1); b = np.linspace(0, 2 * PI, K, endpoint=False); d = np.stack([np.cos(a), 0 * a, np.sin(a)], -1); rows = c[:, None] + r * (np.cos(b)[None, :, None] * d[:, None] + .8 * np.sin(b)[None, :, None] * np.array([0, -1., 0])); v, f_ = grid(rows, close_v=True); return v, outward(v, f_)
# ------------------------------------------------------------------ the two tails of the sash
def tail(pts, wid, col, name, th=.0022, NT_=70, NW=26, relief=True, folds_=3, seed=0, tw=None):
    """a hanging strip along pts (3D, middle line), half widths wid at the same stations, a fold wave across; closed sheet"""
    c = spline(np.array(pts, float), NT_); t = np.linspace(0, 1, NT_); w = np.interp(t, np.linspace(0, 1, len(wid)), wid); T_ = un(np.gradient(c, axis=0)); x = un(np.array([1., 0, 0]) - T_ * T_[:, :1]); n = np.cross(T_, x); n = n * np.sign(-n[:, 1:2]); s = np.linspace(-1, 1, NW); ang = 0 if tw is None else np.interp(t, np.linspace(0, 1, len(tw)), np.radians(tw)); xx = x * np.cos(ang)[:, None] + n * np.sin(ang)[:, None] if tw is not None else x; nn = np.cross(xx, T_); nn = nn * np.sign(-nn[:, 1:2] + 1e-9)
    wave = .0050 * np.sin(s[None] * folds_ * 1.7 + 2.2 * t[:, None] + seed) * np.interp(t, [0, .15, 1], [1.2, 1., .7])[:, None] * (w / max(wid))[:, None]; q = c[:, None] + (w[:, None] * s)[..., None] * xx[:, None] + wave[..., None] * nn[:, None]; return q
hipx = lambda x, z, off: front_of(np.array([x]), np.array([z]), off)[0]
TB = Tree(sv, sT)
def front_of(x, z, off): d = TB.ray(np.c_[x, np.full(len(x), -.5), z], [0, 1, 0])[0]; return np.c_[x, -.5 + d - off, z]
# long tail to her right (-x), short one to her left, as on the sprite and 05_belt.png
TAILS = {'R': dict(pts=[hipx(-.010, 1.022, .017), hipx(-.029, .985, .014), hipx(-.055, .92, .017), hipx(-.079, .84, .021), hipx(-.100, .755, .026), hipx(-.116, .655, .030)], wid=[.012, .019, .026, .030, .028, .0050], tw=[0, 0, 6, 12, 18, 22], seed=0), 'L': dict(pts=[hipx(.010, 1.022, .018), hipx(.021, .990, .015), hipx(.033, .945, .018), hipx(.042, .900, .021), hipx(.054, .840, .025)], wid=[.011, .016, .020, .021, .0045], tw=[0, 0, -6, -12, -16], seed=2)}
KNOT = dict(c=hipx(0, 1.014, .0165), r=(.0225, .0120, .0165))
# ------------------------------------------------------------------ trousers
LEG = {}
for k, sx in (('L', 1), ('R', -1)): hp, kn, an_ = (J[x + '.' + k] for x in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([hp + [0, 0, .03], hp + (kn - hp) * .5, kn, kn + (an_ - kn) * .5, an_], [0, -1, 0], BODY, rmax=.115); LEG[k].sx = sx
G_ = LEG['L']; Lk = float(np.interp(-J['lowerleg01.L'][2], -G_.c[:, 2], G_.L)); CUFZ = .345; Lb = float(np.interp(-CUFZ, -G_.c[:, 2], G_.L))
# angle 0 in front, + toward the outside of her left leg
FT = [(Lk - .075, -60, Lk - .040, 65, .014, 10, 3.0), (Lk - .040, 50, Lk + .000, -85, -.010, 9, 3.6), (Lk - .004, -75, Lk + .018, 75, .012, 9, 3.8), (Lk + .030, 65, Lk + .046, -80, -.010, 8.5, 4.0), (Lk + .058, -80, Lk + .064, 75, .010, 9, 4.0), (Lk + .092, 85, Lk + .100, -70, -.008, 9, 3.6), (Lk + .130, -60, Lk + .140, 100, .008, 10, 3.8), (Lk + .165, 80, Lk + .160, -70, -.006, 9, 3.4),
      (Lk - .030, 120, Lk - .018, 240, .012, 8, 3.8), (Lk - .004, 235, Lk + .004, 110, -.010, 7.5, 4.2), (Lk + .024, 115, Lk + .032, 250, .010, 8, 3.8), (Lk + .058, 245, Lk + .066, 120, -.008, 9, 3.4), (Lk + .100, 110, Lk + .108, 255, .008, 9, 3.4), (Lk + .145, 250, Lk + .145, 125, -.006, 9, 3.4),
      (Lk - .13, 60, Lk - .09, 150, .02, 12, 2.0), (Lk - .17, -20, Lk - .11, -110, .02, 13, 2.0), (Lk - .21, 200, Lk - .18, 300, .02, 12, 2.0)]
p3, P3, at3 = cc(sv, sF, 1, np.c_[fm['arm'], fm['foot']]); n3 = vnorm(p3, tri(P3)); dT = np.minimum(np.minimum(1.030 - p3[:, 2], p3[:, 2] - .285), .4 - at3[:, 0]); tv, tf, tn = clip(p3, tri(P3), dT, n3); tn = un(tn); TROQ = (tv, tn, tf)
CREASE = ((.012, .925, .095, .965, 8, 3.0), (.014, .908, .105, .930, 8, 3.2), (.016, .892, .095, .898, 7, 2.6), (.030, .985, .110, .995, 9, 1.8), (.020, .955, .070, .985, 7, 1.8))
FTL = [(*q[:5], q[5] * 2.1, q[6] * (.2 if q[0] < Lk + .07 else .5)) for q in FT if q[6] >= 3.0]       # the game mesh keeps broad folds only, the narrow ones are for the bake
def bridge(G, a0=-.20, a1=.29):
    """the cloth spans the hollows round the knee instead of following them: upper hull of the radius along the leg minus the radius"""
    i0, i1 = np.searchsorted(G.L, [Lk + a0, Lk + a1]); i1 = min(i1, G.n - 1); x = G.L[i0:i1 + 1]; O = np.zeros_like(G.r)
    for a in range(G.S):
        y = G.r[i0:i1 + 1, a]; h = [0]
        for i in range(1, len(x)):
            while len(h) > 1 and (y[h[-1]] - y[h[-2]]) * (x[i] - x[h[-2]]) <= (y[i] - y[h[-2]]) * (x[h[-1]] - x[h[-2]]): h.pop()
            h.append(i)
        O[i0:i1 + 1, a] = np.interp(x, x[h], y[h]) - y
    return gaussian_filter(np.minimum(O, .030), (2.5, 3), mode=('nearest', 'wrap'))
BR = {k: bridge(G_) for k, G_ in LEG.items()}
def trouser_off(p, relief=True):
    o = .0046 + 0 * p[:, 0]; x_, z = p[:, 0], p[:, 2]
    for k, sx in (('L', 1), ('R', -1)):
        G = LEG[k]; q = np.nonzero(x_ * sx >= 0)[0]; x, a, r = G.local(p[q]); b = a * sx; fade = ss(Lk - .24, Lk - .12, x); zz = z[q]; o[q] += .0030 * ss(.80, .62, zz) - .0010 * ss(.58, .40, zz)
        o[q] += .85 * map_coordinates(np.pad(BR[k], ((0, 0), (0, 1)), mode='wrap'), [np.clip(np.interp(x, G.L, np.arange(G.n)), 0, G.n - 1), (a % (2 * PI)) / (2 * PI) * G.S], order=1)
        o[q] += folds(x, b % (2 * PI), .058, FT if relief else FTL) * fade * (1 if relief else .8)
        for x0, z0, x1, z1, w_, h_ in CREASE: d_ = np.array([x1 - x0, z1 - z0]); L_ = np.hypot(*d_); d_ /= L_; q0, q1 = np.abs(x_[q]) - x0, zz - z0; t = (q0 * d_[0] + q1 * d_[1]) / L_; s_ = (-q0 * d_[1] + q1 * d_[0]) * 1e3; env = np.sin(PI * np.clip(t, 0, 1)) ** .8; o[q] += h_ * 1e-3 * env * (np.exp(-(s_ / w_) ** 2) - .6 * np.exp(-((s_ + 1.7 * w_) / w_) ** 2))
        if relief:
            for deg in (88, -88): d = wrap_(b - np.radians(deg)) * r; o[q] -= (.0011 * gs(d, .0012) - .0005 * gs(d - .004, .002)) * ss(.87, .85, zz) * (1 if deg > 0 else .6)
            d = wrap_(b - np.radians(18)) * r; o[q] -= .0009 * gs(d, .0012) * ss(.995, .96, zz) * ss(.55, .62, zz) * (p[q, 1] < 0)       # the seam over the thigh
    o = o * (1 - ss(.978, 1.003, z)) - .0022 * ss(.978, 1.003, z)                                  # flat under the sash
    if relief: o -= .0011 * gs(x_, .0012) * (z > .90); o += cloth(p, .0018, (26, 26, 26), 21)
    return o
def tuck(p, gap=.004):
    """the leg of the trousers stays inside the cuff"""
    q = p.copy()
    for k, sx in (('L', 1), ('R', -1)): i = np.nonzero((p[:, 0] * sx > 0) & (p[:, 2] < CUFZ + .16))[0]; f_, s_, z = BO.local(k, p[i]); rf, rs_ = BO.cuff_in(z); up = .42 * np.maximum(z - CUFZ - .004, 0); rf, rs_ = rf + up, rs_ + up; r = np.hypot(f_ / (rf - gap), s_ / (rs_ - gap)); t = ss(CUFZ + .15, CUFZ + .09, z); sc = (r - .03 * np.logaddexp(0, (r - 1) / .03)) / np.maximum(r, 1e-6); sc = 1 + (sc - 1) * t; q[i] = BO.world(k, f_ * sc, s_ * sc, z)
    return q
import boots as BO
if __name__ == '__main__':
    ringband('Midriff', np.linspace(1.068, 1.150, 30), np.linspace(.0022, -.0080, 30), SKIN)
    a = np.linspace(-PI, PI, 480, endpoint=False); A, Q_ = np.meshgrid(a, np.linspace(0, 3, 133)); Z_, O_ = sash_pt(A, Q_); p = TR.pt(A, Z_, O_); v, f_ = grid(np.concatenate([[TR.pt(a, Z_[0] + .006, .0006 + 0 * a), TR.pt(a, Z_[0] + .0012, O_[0] - .0032)], p, [TR.pt(a, Z_[-1] - .0010, O_[-1] - .003), TR.pt(a, Z_[-1] - .006, .0006 + 0 * a)]])); m.add('Sash', v, outward(v, f_), RED)
    ringband('Belt', np.linspace(BZ0, BZ1, 40), np.full(40, .0150) - .0020 * np.linspace(0, 1, 40), LEATHER, relief=lambda a, z, o: .0009 * gs(np.minimum(z - belt_z(a) - BZ0, BZ1 - z + belt_z(a)) - .003, .0022) - .0006 * gs(np.minimum(z - belt_z(a) - BZ0, BZ1 - z + belt_z(a)) - .0062, .0008), zf=belt_z)
    v, f_ = ring_buckle(); m.add('Buckle', v, f_, STEEL)
    for k, T_ in TAILS.items(): q = tail(T_['pts'], T_['wid'], RED, k, tw=T_['tw'], seed=T_['seed']); slab('Tail.' + k, q, .0024, RED)
    a = np.linspace(0, 2 * PI, 48, endpoint=False); b = np.linspace(-PI / 2 + .05, PI / 2 - .05, 24); A, B = np.meshgrid(a, b); d = np.stack([np.cos(B) * np.cos(A), np.cos(B) * np.sin(A), np.sin(B)], -1); q = KNOT['c'] + d * KNOT['r'] * (1 + .10 * np.sin(6 * d[..., 0] + 3 * d[..., 2]))[..., None]; v, f_ = grid(q, cap0=True, cap1=True); m.add('Knot', v, outward(v, f_), RED)
    o = trouser_off(tv); tp = tuck(tv + tn * o[:, None]); m.add('Trousers', tp, tf, GREY)
    m.p |= BO.build(m); m.save(P / 'work/garments.npz'); print({n: len(x[1]) for n, x in m.p.items()})
