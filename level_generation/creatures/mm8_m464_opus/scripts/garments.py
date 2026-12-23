"""Step 1d: the clothes from waist to neck and the trousers, detailed (high mesh), on work/suit.npz. Regions are implicit fields on the form, cut exactly; tubes are grids. Writes work/garments.npz.
Shared with low.py: the functions that place a point (arm(), trunk, jacket field), so that the game mesh sits on the same shapes."""
from limb import *
from boots import tuck
GREEN, BLACK, LEATHER, LACE = (.20, .52, .30), (.17, .17, .19), (.23, .22, .23), (.80, .76, .72)
rg = np.load(P / 'work/body_rig.npz'); J = {str(n): j for n, j in zip(rg['bn'], rg['J'])}; S_ = Mesh.load(P / 'work/suit.npz'); sv, sF, _ = S_.p['Suit']; sF = np.asarray(sF); fm = np.load(P / 'work/form.npz'); sT = tri(sF); BODY = Tree(sv, sT)
m = Mesh(); PI = math.pi
def cloth(p, n, amp, k=(26, 26, 26), seed=0):
    """low, broad unevenness of worn cloth (sum of sines), metres"""
    r = np.random.default_rng(seed); o = 0
    for i in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin((p @ (d * k)) * r.uniform(.7, 1.9) + r.uniform(0, 6.3)) / 7
    return o * amp
# ------------------------------------------------------------------ trunk
tk = (fm['arm'][sT].mean(1) < .45); TR = Trunk(Tree(sv, sT[tk]), z0=.84, z1=1.34, blur=(3, 3), rmax=.165)
# bust: the jacket and the top span the hollow under and between the breasts a little
for _ in range(3): TR.r = np.maximum(TR.r, gaussian_filter(TR.r, (9, 9), mode=('nearest', 'wrap')) * ss(1.02, 1.10, TR.z)[:, None] + TR.r * 0)
TR.r = gaussian_filter(TR.r, (3, 3), mode=('nearest', 'wrap'))
# ------------------------------------------------------------------ jacket: fields on the form
OPEN = [(.030, 1.60), (.030, 1.36), (.031, 1.31), (.036, 1.262), (.048, 1.222), (.066, 1.190), (.090, 1.163), (.120, 1.144), (.160, 1.133), (.22, 1.128), (.30, 1.133), (.37, 1.136), (.60, 1.136)]      # inner edge of the green band: (0.115 |angle|, height)
SH = {k: J['upperarm01.' + k] for k in 'LR'}; EL = {k: J['lowerarm01.' + k] for k in 'LR'}; NECK = np.array([0, -.004, 1.375])
OPEN = [tuple(q) for q in np.vstack([OPEN[:2], spline(np.array(OPEN[2:-1]), 60), OPEN[-1:]])]
TRIM = .031
ARMR = .066                                                  # armhole radius round the arm's axis
def neckline(p):
    """height of the collar seam round the neck"""
    a = np.abs(np.arctan2(p[:, 0], -(p[:, 1] - NECK[1]))); return np.interp(a, np.radians([0, 20, 40, 60, 90, 120, 150, 180]), [1.377, 1.383, 1.396, 1.408, 1.419, 1.413, 1.403, 1.401])
RU = lambda z: np.interp(z, [1.27, 1.36], [.115, .072])            # metres per radian: the chest narrows toward the neck
def fields(p, w):
    a, r = TR.local(p); u = np.abs(a) * RU(p[:, 2]); e = poly_dist(u, p[:, 2], OPEN); mm = 1. ; ax = []
    for k, sx in (('L', 1), ('R', -1)): d = un(EL[k] - SH[k] + np.array([sx * .10, .0, .05])); q = p - SH[k]; t = q @ d; rad = np.linalg.norm(q - t[:, None] * d, axis=1); c_ = .004 + .002 * ss(1.27, 1.40, p[:, 2]) - t; k_ = .022; h_ = np.clip(.5 + .5 * (rad - ARMR - c_) / k_, 0, 1); c_ = c_ * (1 - h_) + (rad - ARMR) * h_ + k_ * h_ * (1 - h_); ax.append(np.where((t > .05) & (w > .5), -.02, np.where(p[:, 0] * sx > .06, c_, .2)))
    up = ss(1.27, 1.40, p[:, 2])            # the band is widest over the shoulder
    c = np.minimum(*ax)
    h = neckline(p) - p[:, 2]; return e, c, h, u, a, up
OFF = .0085
def jacket_off(p, e, c, h, u, a, up, relief=True):
    """how far the jacket stands off the form at a point"""
    o = OFF + .0045 * ss(.10, 0, e) * ss(1.30, 1.18, p[:, 2]) + .003 * ss(1.24, 1.19, p[:, 2]) - .0010 * up * ss(.05, 0, c)                        # it falls open below the bust; the shoulder cap lies down on the sleeve
    if relief:
        pn_ = relief == 'panel'; st = np.exp(-((e - .0040) / .0012) ** 2) + np.exp(-((e - TRIM + .0050) / .0012) ** 2) + np.exp(-((c - .0045) / .0012) ** 2)
        o = o + (0 if pn_ else .0013 - .0006 * st) - (.0012 * np.exp(-((np.abs(a) - PI) * .115 / .0016) ** 2) if pn_ else 0) - .0022 * (ss(.0028, 0, e) + ss(.0028, 0, c))
        o = o + cloth(p, None, .0016, seed=3)
    return o
v3, F3, a3 = cc(sv, sF, 1, fm['arm'][:, None]); n3 = vnorm(v3, tri(F3)); e, c, h, u, a, up = fields(v3, a3[:, 0])
inside = np.minimum(np.minimum(e, c), h); k = v3[:, 2] > 1.05
f3 = tri(F3); f3 = f3[k[f3].all(1)]; jv, jf, jn, jw = clip(v3, f3, inside, n3, a3); jw = jw[:, 0]; e, c, h, u, a, up = fields(jv, jw); jn = un(jn); ja = jacket_off(jv, e, c, h, u, a, up)
hug = lambda p: np.maximum(0, TR.R(TR.local(p)[0], p[:, 2]) - TR.local(p)[1]) * ss(1.35, 1.24, p[:, 2]) * ss(1.6, 1.2, np.abs(TR.local(p)[0])); jv = jv - np.c_[0 * e, hug(jv), 0 * e]; jo = jv + jn * ja[:, None]
td = np.maximum(TRIM - e, .014 + .022 * up - c)               # > 0 on the green bands; the seam is cut exactly, the band stands 1.3 mm higher
def mid4(v, f, *at):
    e_ = np.sort(np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2), 1); q, i = np.unique(e_, axis=0, return_inverse=True); i = i.reshape(-1, 3) + len(v); f2 = np.vstack([np.c_[f[:, 0], i[:, 0], i[:, 2]], np.c_[f[:, 1], i[:, 1], i[:, 0]], np.c_[f[:, 2], i[:, 2], i[:, 1]], i]); return (np.vstack([v, v[q].mean(1)]), f2, *[np.concatenate([a_, a_[q].mean(1)]) for a_ in at])
tv_, tf0, tn_, tw_ = clip(jv, jf, td, jn, jw); tv_, tf0, tn_, tw_ = mid4(tv_, tf0, tn_, tw_[:, 0]); e2, c2, h2, u2, a2, up2 = fields(tv_, tw_); x = tv_ + un(tn_) * jacket_off(tv_, e2, c2, h2, u2, a2, up2, 'trim')[:, None]; m.add('Jacket.trim', x, tf0, GREEN)
pv, pf, pn, pw = clip(jv, jf, -td, jn, jw); e2, c2, h2, u2, a2, up2 = fields(pv, pw[:, 0]); x2 = pv + un(pn) * jacket_off(pv, e2, c2, h2, u2, a2, up2, 'panel')[:, None]; m.add('Jacket.panel', x2, pf, BLACK)
d_ = np.maximum(TRIM - e2, .014 + .022 * up2 - c2); np_ = 0
for l in border(pf):                                          # piping along the seam
    k_ = np.abs(d_[l]) < 1e-4
    if k_.sum() < 40: continue
    if not k_.all(): i0 = int(np.argmin(k_)); l = l[i0:] + l[:i0]; k_ = np.abs(d_[l]) < 1e-4
    l = np.array(l); run = np.split(np.arange(len(l)), np.nonzero(np.diff(k_.astype(int)))[0] + 1)
    for r_ in run:
        if len(r_) < 30 or not k_[r_[0]]: continue
        c_ = pv[l[r_]] + un(pn[l[r_]]) * (jacket_off(pv[l[r_]], e2[l[r_]], c2[l[r_]], h2[l[r_]], u2[l[r_]], a2[l[r_]], up2[l[r_]], 'panel') + .0009)[:, None]; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))]; n_ = int(L_[-1] / .003); t_ = np.linspace(0, L_[-1], n_); c_ = np.stack([gaussian_filter(np.interp(t_, L_, c_[:, i]), 1.) for i in range(3)], 1); q, y = tube(c_, .0013, 8); m.add('Jacket.pipe%d' % np_, q, y, GREEN); np_ += 1
# its lining: edge rolled in, runs back to the form
ld = np.minimum(np.minimum(e, c), 1); li = jv + jn * np.where(ld < .003, ja * .6, np.maximum(ja - .0035 - .10 * np.clip(ld - .003, 0, 1), .001))[:, None]; q = (ld[jf].min(1) < .05); lx, ly = compact(li, jf[q][:, ::-1]); m.add('Jacket.lining', lx, np.array(ly), (.13, .13, .14))
L = border(jf); 
for l in L[:3]:                                               # rim between outside and lining
    if len(l) < 60: continue
    l = np.array(l); r0, r1 = jo[l], li[l]; md = (r0 + r1) / 2 + 0; g = np.stack([r0, md, r1]); gv, gf = grid(g); m.add('Jacket.rim%d' % len(l), gv, [x[::-1] for x in gf], GREEN)
# ------------------------------------------------------------------ standing collar: a grid along the neckline from front corner to front corner
def collar(U, H, off=0.):
    """U 0..1 from her right front corner round the back to the left one, H 0..1 up"""
    U, H = np.broadcast_arrays(np.asarray(U, float), H); a = (U * 2 - 1) * (PI - .34) + PI; q = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); r = np.full(a.shape, .05); z = neckline((np.stack([np.sin(a), -np.cos(a), 0 * a], -1) * .06 + NECK).reshape(-1, 3)).reshape(a.shape)
    d, i, _ = BODY.ray(np.concatenate([(NECK + [0, 0, 0]) * np.ones((a.size, 3)) * [1, 1, 0] + np.c_[0 * a.ravel(), 0 * a.ravel(), z.ravel()]]), q.reshape(-1, 3), .4); r = np.where(np.isfinite(d), d, .062).reshape(a.shape); return a, r, z, q
nu, nh = 221, 34; U, Hh = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-.32, 1, nh)); a1, r1, z1, _ = collar(np.linspace(0, 1, nu), 0.); r1 = gaussian_filter(np.minimum(r1, .068), 5); 
COL = dict(a=a1, r=r1, z=z1)
def CU(n): return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 9), [0, .06, .2, .35, .5, .65, .8, .94, 1])
def colpt(U, H, side):
    """side +1 outer face, -1 inner face"""
    H = np.asarray(H, float); a = np.interp(U, np.linspace(0, 1, nu), a1); r = np.interp(U, np.linspace(0, 1, nu), r1) + .012 * np.maximum(-H, 0); z = np.interp(U, np.linspace(0, 1, nu), z1); fr = np.minimum(U, 1 - U) * 2 * (PI - .34) * .062       # metres from the front corner
    ht = (.037 + .008 * ss(.04, 0, fr) + .006 * np.abs(U * 2 - 1 < 0) * 0) * (1 - .30 * ss(.012, 0, fr) ** 2); lean = -.20 + .26 * ss(.05, 0, fr) ; w = H * ht; rr = r + .0062 + lean * w + .010 * np.sin(PI * np.clip(H, 0, 1)) * .25 + side * .0016 * (1 - ss(.9, 1.0, H) * .6); fr_ = ss(.035, 0, fr) * H * .015
    return np.stack([NECK[0] + np.sin(a) * rr + np.sign(np.sin(a)) * fr_, NECK[1] - np.cos(a) * rr, z - .006 + w + .0], -1), fr, w, ht
po, fr, w, ht = colpt(U, Hh, 1); edge = np.minimum(np.minimum(ht - w, fr), 1.); nn = np.stack([np.sin(np.interp(U, np.linspace(0, 1, nu), a1)), -np.cos(np.interp(U, np.linspace(0, 1, nu), a1)), 0 * U], -1)
po = po + nn * (.0011 * np.exp(-((edge - .0012) / .0014) ** 2) - .0006 * np.exp(-((edge - .0065) / .001) ** 2) + .0010 * np.exp(-((w - .008) / .0016) ** 2) + np.sin(U * 40) * .0003)[..., None]; pi_, *_ = colpt(U, Hh, -1)
gv, gf = grid(po, close_u=False); m.add('Collar', gv, gf, GREEN); gv, gf = grid(pi_, close_u=False); m.add('Collar.in', gv, [q[::-1] for q in gf], (.15, .38, .22))
ring = [(0, j) for j in range(nu)] ; R0 = np.concatenate([po[:, 0], po[-1, 1:], po[::-1, -1][1:]]); R1 = np.concatenate([pi_[:, 0], pi_[-1, 1:], pi_[::-1, -1][1:]]); md = (R0 + R1) / 2 + np.concatenate([un(po[:, 0] - po[:, 3]), un(po[-1, 1:] - po[-4, 1:]), un(po[::-1, -1][1:] - po[::-1, -4][1:])]) * .0012; gv, gf = grid(np.stack([R0, md, R1]), close_u=False); m.add('Collar.rim', gv, gf, GREEN)
# ------------------------------------------------------------------ dark top: scoop, side panels
def top_edge(a): return np.interp(np.abs(a) * .115, [0, .02, .04, .055, .075], [1.342, 1.344, 1.353, 1.372, 1.40])
TOP0 = 1.092
A, V = np.meshgrid(np.linspace(-PI, PI, 420, endpoint=False), np.linspace(0, 1, 170)); zt = np.minimum(top_edge(A), 1.325 + .06 * (np.abs(A) < .6)); Z = TOP0 + .004 * np.cos(2 * A) + V * (np.minimum(zt, 1.36) - TOP0)
def top_off(A, Z, relief=True):
    o = .0032 + 0 * A; ua = .115 * np.abs(A)
    if relief:
        side = ss(.0605, .062, ua) * ss(1.170, 1.150, Z) * ss(2.6, 2.4, np.abs(A)); o = o + .0021 * side - .0008 * np.exp(-((ua - .0665) / .0011) ** 2) * (Z < 1.16) + .0012 * np.exp(-((top_edge(A) - Z - .003) / .0022) ** 2) - .0006 * np.exp(-((top_edge(A) - Z - .0075) / .001) ** 2)
        P3 = np.stack([A * .115, 0 * A, Z], -1); o = o + cloth(P3.reshape(-1, 3), 0, .0012, (30, 1, 40), 5).reshape(A.shape)
        for u0, z0, u1, z1, w_, h_ in ((-.055, 1.150, .035, 1.139, 4.5, 1.5), (-.030, 1.128, .058, 1.122, 4, 1.3), (-.058, 1.115, .010, 1.108, 3.6, 1.2), (.062, 1.205, .020, 1.172, 5.5, 1.3), (-.062, 1.21, -.018, 1.176, 5.5, 1.3), (-.02, 1.262, .03, 1.256, 7, 1.0)):
            d = np.array([u1 - u0, z1 - z0]); L_ = np.hypot(*d); d /= L_; q0 = A * .115 - u0; q1 = Z - z0; t = q0 * d[0] + q1 * d[1]; s_ = -q0 * d[1] + q1 * d[0]; t = np.clip(t / L_, -.2, 1.2); env = np.sin(PI * np.clip(t, 0, 1)) ** .8; o = o + h_ * 1e-3 * env * (np.exp(-(s_ / w_ * 1e3) ** 2) - .5 * np.exp(-((s_ * 1e3 + 1.7 * w_) / w_) ** 2)) * (np.abs(A) < 1.)
    return o
def top_pt(A, Z, off): 
    p = TR.pt(A, np.minimum(Z, 1.335), off); up_ = Z > 1.335
    return np.where(up_[..., None], p + (Z - 1.335)[..., None] * np.array([0, .55, 1.]), p)
def top_field(p, w):
    a, r = TR.local(p); u = np.abs(a) * RU(p[:, 2]); z = p[:, 2]; return np.minimum(np.minimum(z - (TOP0 + .004 * np.cos(2 * a)), top_edge(p[:, 0] / .115) - z + 9 * (np.abs(a) > 1.2)), np.maximum(1.215 - z, .035 - poly_dist(u, z, OPEN)) * 1.) , a
d, a = top_field(v3, a3[:, 0]); d = np.minimum(d, (.42 - a3[:, 0]) * .1); f3 = tri(F3); f3 = f3[(v3[f3][:, :, 2] > 1.06).all(1)]; q, tf_, tn_ = clip(v3, f3, d, n3); tn_ = un(tn_); d, a = top_field(q, 0 * q[:, 0])
hug = lambda p: np.maximum(0, TR.R(TR.local(p)[0], p[:, 2]) - TR.local(p)[1]) * ss(1.35, 1.24, p[:, 2]) * ss(1.6, 1.2, np.abs(TR.local(p)[0]))           # cloth spans the hollow between the breasts
to = q + tn_ * (top_off(np.where(np.abs(a) < 1.2, q[:, 0] / .115, a), q[:, 2]) - .0016 * ss(.0025, 0, d))[:, None]; to[:, 1] -= hug(q); m.add('Top', to, tf_, BLACK); TOPQ = (q, tn_, tf_, np.where(np.abs(a) < 1.2, q[:, 0] / .115, a))
for l in border(tf_):
    if len(l) < 60: continue
    l = np.array(l); g = np.stack([to[l], q[l] + tn_[l] * .0002 + [0, 0, 0], q[l] - tn_[l] * .004]); gv, gf = grid(g); m.add('Top.rim%d' % len(l), gv, [x[::-1] for x in gf], BLACK)
# ------------------------------------------------------------------ waistband
WZ0, WZ1 = 1.012, 1.100
def band(name, z0, z1, off, col, zf=lambda a: 0 * a, of=lambda a, z: 0 * a, n=60, S=420, flare=0., lip=.0015):
    A, V = np.meshgrid(np.linspace(-PI, PI, S, endpoint=False), np.linspace(0, 1, n)); Z = z0 + V * (z1 - z0) + zf(A); o = off + of(A, V) + flare * (1 - V); p = TR.pt(A, Z, o)
    ins = lambda i, dz: TR.pt(A[i], Z[i] + dz, off * 0 + .001 + 0 * A[i]); mid = lambda i, dz: TR.pt(A[i], Z[i] + dz, o[i] - lip)
    gv, gf = grid(np.concatenate([ins(0, .006)[None], mid(0, -.0008)[None], p, mid(-1, .0008)[None], ins(-1, -.004)[None]])); m.add(name, gv, gf, col)
rng = np.random.default_rng(11)
FO = [(rng.uniform(-PI, PI), rng.uniform(.15, .9), rng.uniform(.5, 1.3), rng.uniform(-.25, .25), rng.uniform(.045, .08), rng.uniform(1.0, 2.1)) for _ in range(34)]
def cumm(A, V):
    o = 0 * A - .0012 * (np.exp(-((V - .73) / .015) ** 2)) + .001 * (V > .73)
    for a0, v0, L_, sl, w_, h_ in FO: da = (A - a0 + PI) % (2 * PI) - PI; t = da / L_; env = np.exp(-(t * 1.6) ** 4); s_ = (V - v0 - sl * t) / w_; o = o + h_ * 1e-3 * env * (np.exp(-s_ * s_) - .5 * np.exp(-(s_ + 1.6) ** 2))
    return o
band('Sash', WZ0, WZ1, .0085, GREEN, of=cumm)
band('Sash.lower', 1.008, 1.026, .0095, BLACK, flare=.0035, zf=lambda a: .004 * np.cos(a * 2), n=16)
def tab(name, u0, u1, z0, z1, off, col, slant0=0., slant1=0., thick=.0024, mir=(1, -1), back=False, tilt=0.):
    """a flat patch on the waist: u metres from the middle, edges slanted by slant (u per metre of height)"""
    for sx in mir:
        U, V = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 40)); Z = z0 + V * (z1 - z0) + tilt * (U - .5); a0 = u0 + slant0 * (V - .5) * (z1 - z0); a1_ = u1 + slant1 * (V - .5) * (z1 - z0); x = a0 + U * (a1_ - a0); ang = sx * x / .118; ang = PI - ang if back else ang
        ed_ = np.minimum(np.minimum(U, 1 - U) * (u1 - u0), np.minimum(V, 1 - V) * (z1 - z0)); o = off + thick * (1 - .5 * np.clip(1 - ed_ / .0025, 0, 1) ** 2) - .0007 * np.exp(-((ed_ - .0045) / .0009) ** 2) + .0010 * (1 - V) ** 2 * 2.5 + cloth(np.stack([x, Z, 0 * x], -1).reshape(-1, 3), 0, .0008, (50, 50, 1), int(u0 * 1e4) + back).reshape(x.shape)
        p = TR.pt(ang, Z, o); sk = lambda idx: TR.pt(ang[idx], Z[idx], .004 + 0 * ang[idx]); r = np.concatenate([p[0], p[1:, -1], p[-1, ::-1][1:], p[::-1, 0][1:-1]]); r_ = np.concatenate([sk((0, slice(None))), sk((slice(1, None), -1)), sk((-1, slice(None, None, -1)))[1:], sk((slice(None, None, -1), 0))[1:-1]])
        flip = (sx > 0) == back; gv, gf = grid(p, close_u=False); q, g2 = grid(np.stack([r_, r]), close_u=True); o_ = len(gv); g2 = [[i + o_ for i in x_] for x_ in g2]; gv = np.vstack([gv, q]); gf = gf + g2; m.add(f"{name}.{'L' if sx > 0 else 'R'}{'b' if back else ''}", gv, [x_[::-1] for x_ in gf] if flip else gf, col)
for bk in (False, True):
    tab('TabLow', .056, .118, 1.004, 1.042, .0165, BLACK, back=bk, slant0=.25, slant1=-.35, tilt=.004)
    tab('TabGreen', .086, .128, 1.034, 1.088, .0135, GREEN, back=bk, slant0=-.10, slant1=-.30, tilt=.002)
    tab('TabBlack', .037, .096, 1.030, 1.086, .0165, BLACK, back=bk, slant0=.18, slant1=-.02, tilt=-.003)
# ------------------------------------------------------------------ sleeves
arm_t = Tree(sv, sT)
def make_arm(k, sx):
    sh, el, wr, kn = (J[x + '.' + k] for x in ('upperarm01', 'lowerarm01', 'wrist', 'finger3-1')); u = un(el - sh); full = Tree(*[Mesh.load(P / 'work/body.npz').p['Body'][i] if i == 0 else tri(np.asarray(Mesh.load(P / 'work/body.npz').p['Body'][1])) for i in (0, 1)])
    A = Limb([sh - u * .035, sh + u * .06, sh + (el - sh) * .55, el, el + (wr - el) * .5, wr, wr + (kn - wr) * .35], [0, -1, 0], full, rmax=.066, blur=(5, 5)); A.sx = sx; A.Le = np.linalg.norm(el - sh) + .035; A.Lw = A.Le + np.linalg.norm(wr - el); return A
ARM = {k: make_arm(k, sx) for k, sx in (('L', 1), ('R', -1))}
# folds: x in metres from the shoulder point, angles from the front of the arm, positive toward the outside of her left arm (mirrored on the right)
Le, Lw = ARM['L'].Le, ARM['L'].Lw
FS = [(Le - .055, 175, Le - .030, 330, -.008, 6.5, 3.2), (Le - .036, 200, Le - .010, 385, .006, 6, 3.6), (Le - .012, 170, Le - .006, 330, -.010, 5.5, 3.4), (Le + .010, 205, Le + .012, 400, .007, 6, 3.7), (Le + .034, 185, Le + .022, 345, -.006, 6, 3.0), (Le + .052, 215, Le + .040, 380, .010, 7, 2.6),
      (Le - .080, 40, Le - .045, 170, .012, 8, 2.0), (Le + .075, 60, Le + .040, 170, -.012, 8, 1.8), (Le - .11, 220, Le - .07, 340, .02, 9, 2.0), (.10, 200, .15, 330, .02, 10, 2.2), (.07, 190, .10, 300, .015, 9, 2.4), (Le + .10, 230, Le + .08, 380, .012, 8, 1.7), (Le + .14, 20, Le + .11, 150, .010, 9, 1.4),
      (Lw - .032, 20, Lw - .026, 190, .005, 5.5, 1.9), (Lw - .046, 200, Lw - .036, 350, -.005, 6, 2.0), (Lw - .020, 230, Lw - .017, 400, .004, 4.5, 1.6)]
def sleeve_r(A, x, a, relief=True):
    b = a if A.sx > 0 else -a; r = A.R(x, a); r = r + .0052 + .0022 * ss(.02, .07, x) * ss(Le, Le - .1, x) + .0025 * np.exp(-((x - Le) / .05) ** 2) + .0035 * ss(Lw - .07, Lw + .01, x)
    if relief:
        r = r + folds(x, b % (2 * PI), .04, FS) + cloth(np.stack([x, .04 * np.cos(a), .04 * np.sin(a)], -1).reshape(-1, 3), 0, .0012, (45, 60, 60), 9).reshape(x.shape)
        sm_ = ((b - np.radians(200) + PI) % (2 * PI) - PI) * .04; r = r - .0012 * np.exp(-(sm_ / .0011) ** 2) + .0007 * np.exp(-((sm_ - .003) / .0018) ** 2); d = Lw + .010 - x; r = r + .0008 * ss(.0125, .0115, d) - .0012 * ss(.002, 0, d) - .0006 * np.exp(-((d - .0095) / .0009) ** 2)
    return r
for k, A in ARM.items():
    x = np.linspace(-.012, Lw + .010, 300); an = np.linspace(0, 2 * PI, 180, endpoint=False); X, An = np.meshgrid(x, an, indexing='ij'); p = A.point(X, An, sleeve_r(A, X, An)); xe = np.array([Lw + .0112, Lw + .010, Lw + .0, Lw - .02, Lw - .045]); re = np.array([-.0016, -.0032, -.0034, -.0036, -.006]); X2, A2 = np.meshgrid(xe, an, indexing='ij'); q = A.point(X2, A2, sleeve_r(A, np.minimum(X2, Lw + .01), A2, False) + re[:, None])
    gv, gf = grid(np.concatenate([p, q])); m.add('Sleeve.' + k, gv, outward(gv, gf), LEATHER)
# ------------------------------------------------------------------ trousers
hp, kn, an_ = (J[x + '.L'] for x in ('upperleg01', 'lowerleg01', 'foot'))
LEG = {}
for k, sx in (('L', 1), ('R', -1)):
    hp, kn, an_ = (J[x + '.' + k] for x in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([hp + [0, 0, .03], hp + (kn - hp) * .5, kn, kn + (an_ - kn) * .5, an_], [0, -1, 0], BODY, rmax=.10); LEG[k].sx = sx
G = LEG['L']; Lk = float(np.interp(-kn[2], -G.c[:, 2], G.L)); Lb = float(np.interp(-.488, -G.c[:, 2], G.L))
FT = [(Lk - .070, -60, Lk - .035, 60, .014, 9, 2.6), (Lk - .035, 40, Lk + .004, -85, -.008, 8, 3.2), (Lk + .000, -70, Lk + .020, 70, .012, 8, 3.4), (Lk + .030, 60, Lk + .045, -80, -.008, 7.5, 3.6), (Lk + .055, -80, Lk + .052, 75, .010, 7, 4.0), (Lk + .078, 85, Lk + .074, -70, -.005, 6.5, 3.8), (Lk + .092, -60, Lk + .092, 100, .006, 6, 3.4),
      (Lk - .030, 120, Lk - .020, 240, .012, 7, 3.2), (Lk - .008, 235, Lk + .000, 110, -.010, 6.5, 3.6), (Lk + .018, 115, Lk + .024, 250, .010, 7, 3.4), (Lk + .044, 245, Lk + .048, 120, -.006, 7, 3.4), (Lk + .070, 110, Lk + .072, 255, .008, 6.5, 3.6), (Lk + .090, 250, Lk + .090, 125, -.004, 6, 3.0),
      (Lk - .13, 60, Lk - .09, 150, .02, 11, 1.8), (Lk - .16, -20, Lk - .10, -110, .02, 12, 1.8), (Lk - .20, 200, Lk - .17, 300, .02, 11, 1.8)]
p3, P3, at3 = cc(sv, sF, 1, np.c_[fm['arm'], fm['foot']]); n3 = vnorm(p3, tri(P3)); dT = np.minimum(np.minimum(1.030 - p3[:, 2], p3[:, 2] - .452), .4 - at3[:, 0]); f = tri(P3); tv, tf, tn = clip(p3, f, dT, n3); tn = un(tn); TROQ = (tv, tn, tf)
def trouser_off(p, relief=True):
    o = .0042 + 0 * p[:, 0]; x_, z = p[:, 0], p[:, 2]; out = np.zeros(len(p)); st = np.zeros(len(p))
    for k, sx in (('L', 1), ('R', -1)):
        G = LEG[k]; q = np.nonzero((x_ * sx >= 0))[0]; x, a, r = G.local(p[q]); b = a * sx; fade = ss(Lk - .22, Lk - .12, x); zz = z[q]
        o[q] += .0035 * np.exp(-((x - Lk) / .10) ** 2) + .002 * np.exp(-((x - Lb) / .04) ** 2)
        if relief:
            o[q] += folds(x, b % (2 * PI), .058, FT) * fade
            i_ = ((b - np.radians(92) + PI) % (2 * PI) - PI) * r; o[q] -= .0009 * np.exp(-(i_ / .0011) ** 2) * ss(.87, .85, zz)      # seam on the inner side
            d = ((b - np.radians(-92) + PI) % (2 * PI) - PI) * r; st[q] = np.maximum(st[q], (np.abs(d) < .016))      # place of the embroidery on the outer side; its relief comes from the paint (compose.py)
            # creases from the crotch over the thigh, front and back
            for x0, z0, x1, z1, w_, h_ in ((.012, .895, .085, .930, 7, 2.6), (.014, .880, .095, .900, 7, 2.8), (.016, .868, .085, .872, 6, 2.2), (.030, .955, .100, .968, 8, 1.6), (.020, .925, .060, .950, 6, 1.6)):
                d_ = np.array([x1 - x0, z1 - z0]); L_ = np.hypot(*d_); d_ /= L_; q0, q1 = np.abs(x_[q]) - x0, zz - z0; t = (q0 * d_[0] + q1 * d_[1]) / L_; s_ = (-q0 * d_[1] + q1 * d_[0]) * 1e3; env = np.sin(PI * np.clip(t, 0, 1)) ** .8; fb = 1. ; o[q] += h_ * 1e-3 * env * (np.exp(-(s_ / w_) ** 2) - .6 * np.exp(-((s_ + 1.7 * w_) / w_) ** 2)) * fb
    if relief:
        fr = p[:, 1] < -.02; o -= .0011 * np.exp(-(x_ / .0012) ** 2) * (z > .86) * ss(.995, .99, z); fl = np.where(x_ > 0, np.abs(x_ - np.interp(z, [.895, .905, .93, 1.0], [.0, .012, .019, .020])), 1); o -= .0008 * np.exp(-(fl / .0011) ** 2) * fr * (z > .892); o += .0008 * fr * ((x_ > 0) & (x_ < np.interp(z, [.895, .905, .93, 1.0], [.0, .012, .019, .020])) & (z > .895)) + cloth(p, 0, .0014, (30, 30, 30), 21)
    return o, st
o, st = trouser_off(tv); tp = tuck(tv + tn * o[:, None]); g = st[tf].mean(1) > .5; q, y = compact(tp, tf[~g]); m.add('Trousers', q, np.array(y), GREEN); q, y = compact(tp, tf[g]); m.add('Stripe', q, np.array(y), (.24, .58, .34))
H_ = Mesh.load(P / 'work/head.npz'); kv, kf, _ = H_.p['Skin']; kf = tri(np.asarray(kf)); a, _ = TR.local(kv); u = np.abs(a) * RU(kv[:, 2]); d = np.maximum(kv[:, 2] - neckline(kv) + .02, np.minimum(.02 - poly_dist(u, kv[:, 2], OPEN) * (kv[:, 1] < -.01) - 9 * (kv[:, 1] >= -.01), kv[:, 2] - top_edge(kv[:, 0] / .115) + .012)); q, y = clip(kv, kf, d); H_.p['Skin'] = (q, y, H_.p['Skin'][2]); H_.save(P / 'work/skin.npz')
if __name__ == '__main__': m.save(P / 'work/garments.npz'); print({n: len(x[1]) for n, x in m.p.items()})
