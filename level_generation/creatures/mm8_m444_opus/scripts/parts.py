"""Step 1c: everything with a fixed shape: boots, belt with buckle and pouches, bandolier with three hanging pouches, dagger sheath with its
straps, cuffs, shirt front, collar, neck band, thigh pocket. Every part is one surface function, sampled finely for the detailed model ('X') and
coarsely for the game mesh ('X_low'), so both agree. Boots are thinned by low.py. Needs the simulated cloth. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
from math import pi, sin, cos
KN = J['lowerleg01.L'][0][2]; EX = {}
def mesh_of(n):
    if (P / 'work/folds.npz').exists(): d_ = np.load(P / 'work/folds.npz'); return d_[n + '_v'], [tuple(int(i) for i in f if i >= 0) for f in d_[n + '_f']]
    with bpy.data.libraries.load(str(P / f'work/cloth_{n}.blend')) as (a, b): b.objects = [n]
    m = b.objects[0].data; return np.array([v.co[:] for v in m.vertices]), [tuple(p.vertices) for p in m.polygons]
if (P / 'work/folds.npz').exists():                        # the cloth as folds.py leaves it
    d_ = np.load(P / 'work/folds.npz', allow_pickle=True); CJ, CT = (BVHTree.FromPolygons(d_[k + '_v'].tolist(), [tuple(int(i) for i in f if i >= 0) for f in d_[k + '_f']]) for k in ('jumper', 'trousers'))
else: CJ, CT = (BVHTree.FromPolygons(m[0].tolist(), m[1]) for m in map(mesh_of, ('jumper', 'trousers')))
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def part(name, surf, hi, lo, m, close_u=True, close_v=False, cap0=False, cap1=False, mats=None):
    """surf(p, q) -> (len(p), len(q), 3): p runs along, q round. mats(p) names the material per row."""
    out = []
    for tag, (p, q) in (('', hi), ('_low', lo)):
        p, q = np.asarray(p, float), np.asarray(q, float); v, f = grid(np.asarray(surf(p, q)), close_u, close_v, cap0, cap1); LAST.clear(); o = obj(name + tag, v, f, m)
        if mats:
            names = list(dict.fromkeys(mats(x) for x in p)); o.data.materials.clear(); [o.data.materials.append(mat(n)) for n in names]; S = len(q); k = S if close_u else S - 1; mid = [(p[i] + p[i + 1]) / 2 for i in range(len(p) - 1)]
            for i, pl in enumerate(o.data.polygons): pl.material_index = names.index(mats(mid[min(i // k, len(mid) - 1)] if i < k * len(mid) else p[0] if i < k * len(mid) + S and cap0 else p[-1]))
        out.append(fix(o) if (close_u and ((cap0 and cap1) or close_v)) else o)
    return out
R_ = lambda n: np.linspace(0, 1, n); A_ = lambda n, o=0: np.linspace(0, 1, n, endpoint=False) + o / n
def outward(names, c):
    """Open sheets: normals away from c."""
    for n in names:
        me = bpy.data.objects[n].data; q = np.array([p.center[:] for p in me.polygons]); k = np.array([p.normal[:] for p in me.polygons])
        if ((q - np.asarray(c)) * k).sum() < 0: me.flip_normals(); me.update()
# ------------------------------------------------------------ cuffs: wide turned-up funnels, closed behind the wrist
for s, k in (('.L', 1), ('.R', -1)):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = un(w - e); X = un(np.cross(d, (0, -1, 0))); Y = np.cross(d, X)
    KEY = np.array([(-.098, .0560, 0), (-.103, .0610, .2), (-.099, .0665, .6), (-.075, .0700, 1), (-.040, .0725, 1), (-.004, .0765, 1), (.008, .0785, 1), (.0125, .0770, .9), (.0105, .0735, .8), (-.004, .0700, .7), (-.034, .0655, .5), (-.052, .0560, .3), (-.055, .0240, 0)]); KU = np.r_[0, np.cumsum(np.linalg.norm(np.diff(KEY[:, :2], axis=0), axis=1))]; KU /= KU[-1]
    def cuff(p, q, d=d, X=X, Y=Y, w=w, k=k):
        t, r, m = (np.interp(p, KU, KEY[:, i])[:, None] for i in range(3)); a = 2 * pi * q[None]; wob = m * (.0022 * np.sin(2 * a + k) + .0016 * np.sin(3 * a + 1.7 * k + 30 * t) + .0008 * np.sin(7 * a + 2)); ti = t + m * (.0045 * np.sin(a + .6 * k) + .0015 * np.sin(3 * a + k)); r = r + wob
        return w + ti[..., None] * d + (np.cos(a) * r)[..., None] * X + (np.sin(a) * r * 1.06)[..., None] * Y
    o1, o2 = part('Cuff' + s, cuff, (np.interp(R_(64), R_(13), KU), A_(96)), (KU[[1, 2, 4, 6, 8, 11, 12]], A_(14)), 'dye'); EX['cuff' + s] = (w, d)
    for o in (o1, o2):                                     # normals: the rows run outside, over the lip, back in
        q = np.array([p.center[:] for p in o.data.polygons]); n = np.array([p.normal[:] for p in o.data.polygons]); c = w + np.outer((q - w) @ d, d); r = q - c; m = np.linalg.norm(r, axis=1) > .0715
        if (r * n).sum(1)[m].sum() < 0: o.data.flip_normals()
# ------------------------------------------------------------ belt
S = 240; AX = np.array([0, -.012]); u = np.linspace(0, 2 * pi, S, endpoint=False); BZ = 1.041; HB = .029
def rad(z, src, n=9, reach=.26):
    r = np.empty(S)
    for i, a in enumerate(u):
        dr = Vector((cos(a), sin(a), 0)); c = Vector((*AX, z)); r[i] = max([reach - h[3] for h in (b.ray_cast(c + dr * reach, -dr) for b in src) if h[0]] or [np.nan])
    r = np.where(np.isnan(r), np.nanmean(r), r); F = np.fft.rfft(r); F[n:] = 0; return np.fft.irfft(F, S)
base = np.maximum.reduce([rad(z, (CJ, CT)) for z in (BZ - .025, BZ - .01, BZ + .005, BZ + .018)]) + .0015
slope = (rad(BZ + .02, (CT, CJ)) - rad(BZ - .06, (CT,))) / .08
BP = np.array([(-1, .0005), (-1, .0062), (-.86, .0078), (0, .0082), (.86, .0078), (1, .0062), (1, .0005)]); BU = R_(7)
def belt(p, q):
    h, o_ = (np.interp(p, BU, BP[:, i])[:, None] for i in (0, 1)); a = 2 * pi * q[None]; r = np.interp(a % (2 * pi), u, base, period=2 * pi) + o_ + .0012 * np.sin(3 * a + 1); z = BZ + h * HB + .0025 * np.sin(2 * a + .7); z = z - .004 * np.sin(a - .0)
    return np.stack([AX[0] + np.cos(a) * r, AX[1] + np.sin(a) * r, np.broadcast_to(z, r.shape)], -1)
part('Belt', belt, (R_(43), A_(240)), (BU[[0, 1, 3, 5, 6]], A_(28)), 'leather'); outward(['Belt', 'Belt_low'], (*AX, BZ))
def on_belt(a, z=BZ, off=.008):
    a = a % (2 * pi); r = np.interp(a, u, base, period=2 * pi) + off; n = np.array([cos(a), sin(a), 0]); return np.array([*AX, z]) + n * r, n, np.array([-sin(a), cos(a), 0])
# the buckle: a thick flat oval of steel with its tongue
c, n, t = on_belt(-pi / 2, BZ, .0115); Z = np.array([0, 0, 1.])
def ring(p, q):
    a, b = 2 * pi * p[:, None], 2 * pi * q[None]; ce = c + (np.cos(a) * .0405)[..., None] * t + (np.sin(a) * .0315)[..., None] * Z - (.0055 * np.cos(a) ** 2)[..., None] * n; ra = np.cos(a)[..., None] * t + np.sin(a)[..., None] * Z; cb, sb = np.cos(b), np.sin(b); return ce + (np.sign(cb) * np.abs(cb) ** .7 * .0105)[..., None] * ra + (np.sign(sb) * np.abs(sb) ** .8 * .0058)[..., None] * n
part('Buckle', ring, (A_(80), A_(20)), (A_(14), A_(4, .5)), 'steel', close_v=True)
def tongue(p, q): a = 2 * pi * q[None]; x = (.036 - .076 * p)[:, None]; w = np.interp(p, [0, .06, .9, 1], [.003, .0056, .0044, .0015])[:, None]; return c + x[..., None] * t + (np.cos(a) * w)[..., None] * Z + (np.sin(a) * w * .8 + .0052 + .0015 * np.sin(pi * p)[:, None])[..., None] * n
part('Tongue', tongue, (R_(24), A_(12)), (R_(3), A_(4)), 'steel', cap0=True, cap1=True)
# ------------------------------------------------------------ boxes on the belt
def rbox(name, c, ax, half, m, bev=.25, taper=0.0, hi=(26, 48), flap=None, belly=.06):
    """Rounded box: ax = (right, out, up). p runs from the bottom to the top; q round a rounded rectangle."""
    c = np.asarray(c, float); ax = np.asarray(ax); hx, hy, hz = half; bx = bev * min(hx, hy)
    def sec(q):
        x = np.array([-hx + bx, hx - bx, hx, hx, hx - bx, -hx + bx, -hx, -hx, -hx + bx]); y = np.array([-hy, -hy, -hy + bx, hy - bx, hy, hy, hy - bx, -hy + bx, -hy]); s_ = np.arange(9) / 8; return np.interp(q, s_, x), np.interp(q, s_, y)
    def surf(p, q):
        h = np.interp(p, [0, .001, .12, .5, .88, .999, 1], [-1, -1, -.90, 0, .90, 1, 1])[:, None]; sc_ = (.80 + (.20 + belly) * np.clip(1 - np.abs(h[:, 0]) ** 7, 0, 1) ** .5 * (1 - .25 * h[:, 0] ** 2 * belly / .06))[:, None] * (1 + taper * h); x, y = sec(q); f = 0
        if flap: f = flap[1] * ((h > flap[0]) & (y[None] > 0))
        P_ = c + (x[None] * sc_)[..., None] * ax[0] + (y[None] * sc_ + f)[..., None] * ax[1] + np.broadcast_to(h * hz, (len(p), len(q)))[..., None] * ax[2]; return P_
    part(name, surf, (np.r_[.001, np.linspace(.04, .96, hi[0]), .999], A_(hi[1])), ([.001, .12, .88, .999], np.arange(8) / 8), m, cap0=True, cap1=True)
c, n, t = on_belt(-pi / 2 - .62, BZ - .008, .017); rbox('Case', c, (t, n, un(Z * 1 - n * .06)), (.0205, .0125, .036), 'dark', bev=.35, flap=(.25, .0022))
c, n, t = on_belt(-pi / 2 - 2.05, BZ - .014, .020); up = un(Z + t * .16); rbox('BoxPouch', c, (un(np.cross(n, up)), n, up), (.024, .0165, .043), 'pouch', bev=.3, flap=(.35, .002))
c, n, t = on_belt(-pi / 2 + 1.02, BZ - .040, .019); rbox('HipPouch', c, (t, n, un(Z - n * .10)), (.036, .0195, .056), 'pouch', bev=.55, taper=-.05, flap=(-.05, .0028), belly=.10)
# ------------------------------------------------------------ bandolier: a loop in one plane from his right shoulder to his left hip
SH, HP = np.array([-.138, .010, J['neck01'][0][2] + .02]), np.array([.150, -.01, 1.098]); mid = (SH + HP) / 2; along = un(SH - HP); fwd = un(np.array([-.05, -1, .0]) - along * (np.array([-.05, -1, 0]) @ along)); BN = np.cross(along, fwd)
M = 200; th = np.linspace(0, 2 * pi, M, endpoint=False); rr = np.empty(M)
for i, a in enumerate(th):
    dr = Vector(along * cos(a) + fwd * sin(a)); hits = []
    for off in (-.016, 0, .016):
        h = CJ.ray_cast(Vector(mid + BN * off), dr, .5); hits.append(h[3] if h[0] else np.nan)
    rr[i] = np.nanmax(hits) if not np.all(np.isnan(hits)) else np.nan
print('bandolier rays without cloth', int(np.isnan(rr).sum())); rr = np.where(np.isnan(rr), np.interp(th, th[~np.isnan(rr)], rr[~np.isnan(rr)], period=2 * pi), rr); r0 = rr.copy()
for _ in range(60): rr = np.maximum(rr * .5 + (np.roll(rr, 1) + np.roll(rr, -1)) * .25, r0 - .003)
F = np.fft.rfft(rr); F[22:] = 0; rr = np.fft.irfft(F, M) + .003
def strap_c(a): a = np.asarray(a) % (2 * pi); r = np.interp(a, th, rr, period=2 * pi); return mid + (np.cos(a) * r)[..., None] * along + (np.sin(a) * r)[..., None] * fwd
def strap_frame(a):
    e = .02; T = strap_c(a + e) - strap_c(a - e); T /= np.linalg.norm(T, axis=-1, keepdims=True); C = strap_c(a); N = np.empty_like(C)
    for i, q in enumerate(C.reshape(-1, 3)): h = CJ.find_nearest(Vector(q)); N.reshape(-1, 3)[i] = h[1]
    for _ in range(3): N = (np.roll(N, 1, 0) + N * 2 + np.roll(N, -1, 0))
    N -= T * (N * T).sum(-1, keepdims=True); N /= np.linalg.norm(N, axis=-1, keepdims=True); o_ = C - mid; N *= np.sign((N * o_).sum(-1, keepdims=True)); return C, T, N, np.cross(T, N)
ta = np.linspace(0, 2 * pi, 160, endpoint=False); TC, TT, TN, TB = strap_frame(ta)
def at_strap(a, A): return np.stack([np.interp(a % (2 * pi), ta, A[:, i], period=2 * pi) for i in range(3)], -1)
SP_ = np.array([(-1, -.002), (-1, .0030), (-.88, .0042), (0, .0046), (.88, .0042), (1, .0030), (1, -.002)]); HW = .0195
def strap(p, q): a = 2 * pi * p; C, N, B_ = (at_strap(a, X)[:, None] for X in (TC, TN, TB)); w, h = (np.interp(q, BU, SP_[:, i])[None, :, None] for i in (0, 1)); return C + B_ * w * HW + N * h
part('Bandolier', strap, (A_(300), R_(25)), (A_(30), BU[[0, 1, 5, 6]]), 'leather', close_u=False, close_v=True); outward(['Bandolier', 'Bandolier_low'], mid)
# three drop-shaped pouches on thongs from its lower edge, in front of the belly
low_side = np.sign((TB @ np.array([0, 0, -1.]))[(np.abs(ta - pi / 2)).argmin()]); PJ = []
for i, zt in enumerate((1.318, 1.252, 1.190)):
    fr = np.nonzero((TC[:, 1] < 0) & (np.abs(ta - pi / 2) < 1.45))[0]; j_ = fr[np.abs(TC[fr, 2] - zt).argmin()]; top = TC[j_] + TB[j_] * low_side * HW * .75 + TN[j_] * .005; L = .100 + .004 * (i % 2); RAD = .0205 + .001 * (i == 1); lean = np.array([-.10 + .05 * i, 0, -1.]); pts = []; ts = R_(9)
    for q in ts:
        x = top + lean * L * q; h = CJ.ray_cast(Vector((x[0], x[1] - .25, x[2])), Vector((0, 1, 0)), .5); y = h[0].y if h[0] else x[1]; rq = np.interp(q, [0, .3, .42, .72, .92, 1], [.003, .003, .010, RAD, .012, .002]); pts.append((x[0], min(y - rq * .82 - .001, x[1] + .004), x[2]))
    pts = np.array(pts); c1 = np.polyfit(ts, pts[:, 1], 1); ly = np.polyval(c1, ts); pts[:, 1] = ly - max(0, (ly - pts[:, 1])[3:].max()) * ss(0, .5, ts)
    def drop(p, q, pts=pts, RAD=RAD, i=i):
        a = 2 * pi * q[None]; ce = np.stack([np.interp(p, ts, pts[:, k]) for k in range(3)], -1)[:, None]; r = np.interp(p, [0, .12, .28, .31, .345, .385, .43, .55, .70, .82, .92, .975, 1], [.0032, .0030, .0032, .0078, .0052, .0062, .0115, .0175, RAD, RAD * .98, RAD * .74, RAD * .40, .001])[:, None]; r = r * (1 + (.05 * np.sin(5 * a + i) + .03 * np.sin(9 * a)) * np.interp(p, [.3, .4, .7, 1], [0, 1, .35, 0])[:, None]); return ce + (np.cos(a) * r)[..., None] * np.array([1., 0, 0]) + (np.sin(a) * r * .86)[..., None] * np.array([0, 1., 0])
    part(f'Drop.{i}', drop, (R_(70), A_(32)), ([0, .30, .36, .44, .70, .92, 1], A_(6)), 'pouch', cap0=True, cap1=True); PJ.append(top)
np.save(P / 'work/drop_tops.npy', np.array(PJ))
# ------------------------------------------------------------ the sheath outside his right thigh, its hanging strap and the strap round the leg
hp, kp = J['upperleg01.R'][0], J['lowerleg01.R'][0]; ld = un(kp - hp); out_ = np.array([-1., .12, 0]); out_ = un(out_ - ld * (out_ @ ld)); sd = np.cross(ld, out_)      # sd: sideways along the leg's outside
if sd[1] > 0: sd = -sd                                     # towards the front
def leg_r(t, a, src=CT):
    c = hp + ld * t; dr = out_ * cos(a) + sd * sin(a); h = src.ray_cast(Vector(c), Vector(dr), .17); return h[3] if h[0] else .09
SL = .335; ST = .052; AXS = un(ld + sd * .10)               # the tip points a little forwards
srf = max(leg_r(t, a) for t in np.linspace(ST + .02, ST + SL, 9) for a in (-.25, 0, .25)); O0 = hp + ld * ST - sd * .024 + out_ * (srf + .011); SDS = un(sd - AXS * (sd @ AXS)); OUS = np.cross(AXS, SDS); OUS *= np.sign(OUS @ out_); O0 = O0 + OUS * 0
PW = [(0, .031), (.03, .0325), (.10, .0325), (.105, .0310), (.45, .0290), (.755, .0265), (.76, .0285), (.79, .0280), (.90, .0190), (.965, .0085), (1, .001)]; PT = [(0, .0135), (.10, .0135), (.105, .0118), (.755, .0105), (.76, .0122), (.79, .012), (.90, .0085), (1, .0012)]
def sheath(p, q): a = 2 * pi * q[None]; w, h = (np.interp(p, *zip(*X))[:, None] for X in (PW, PT)); x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .55 * w; y = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .62 * h; return O0 + (p[:, None] * SL)[..., None] * AXS + x[..., None] * SDS + y[..., None] * OUS
part('Sheath', sheath, (np.unique(np.r_[R_(90), .1049, .1051, .7549, .7601]), A_(56)), ([0, .10, .105, .44, .755, .76, .90, 1], (np.array([0, 1.2, 2.8, 4, 5.2, 6.8]) / 8)), 'leather', cap0=True, cap1=True, mats=lambda p: 'dark' if p < .1 else 'steel' if p > .757 else 'leather')
rv = O0 + AXS * SL * .26 + OUS * .0115; tube('Sheath_rivet', [rv, rv + OUS * .0022, rv + OUS * .0030], [.0085, .0080, .004], 'steel', up=SDS, S=20)
def ribbon(name, pts, nrm, hw, th_, hi=80, lo=8, m='leather', closed=False):
    c = np.asarray(pts); N0 = np.asarray(nrm)
    def surf(p, q):
        x = np.stack([np.interp(p, R_(len(c)), c[:, i]) for i in range(3)], -1); n = np.stack([np.interp(p, R_(len(c)), N0[:, i]) for i in range(3)], -1); T = np.gradient(np.stack([np.interp(np.r_[p - 1e-3, p + 1e-3], R_(len(c)), c[:, i], period=1 if closed else None) for i in range(3)], -1).reshape(2, len(p), 3), axis=0)[0]; T /= np.linalg.norm(T, axis=1)[:, None]; n = n - T * (n * T).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(T, n)
        w, h = (np.interp(q, [0, .02, .14, .5, .86, .98, 1], X)[None, :, None] for X in ((-1, -1, -.86, 0, .86, 1, 1), (0, .7, 1, 1.08, 1, .7, 0))); return x[:, None] + b[:, None] * w * hw + n[:, None] * h * th_
    part(name, surf, (A_(hi) if closed else R_(hi), R_(21)), (A_(lo) if closed else R_(lo), [0, .02, .98, 1]), m, close_u=False, close_v=closed)
# hanging strap: from the back of the belt in a curve down to the mouth of the sheath, as in the back view of the sprite
pa, na, _ = on_belt(-pi / 2 - 2.55, BZ - .022, .004); pb = O0 + AXS * .012 - SDS * .016 + OUS * .013; cur = spline([pa, pa * .72 + pb * .28 + [0, .012, -.040], pa * .35 + pb * .65 + [-.004, .012, -.048], pb], 40); ns = []
for i, x in enumerate(cur):                                # it lies on the trousers
    h = CT.find_nearest(Vector(x)); nn = np.array(h[1]); dd = (x - np.array(h[0])) @ nn
    if dd < .0065: cur[i] = x + nn * (.0065 - dd)
    ns.append(nn)
ns = np.array(ns); [ns.__setitem__(slice(1, -1), (ns[:-2] + 2 * ns[1:-1] + ns[2:]) / 4) for _ in range(8)]; [cur.__setitem__(slice(1, -1), (cur[:-2] + 2 * cur[1:-1] + cur[2:]) / 4) for _ in range(6)]; ribbon('HangStrap', cur, ns, .0125, .0036, lo=9); outward(['HangStrap', 'HangStrap_low'], hp * [0, 1, 1])
TS = .232; an = np.linspace(0, 2 * pi, 72, endpoint=False); rl = np.array([max(leg_r(TS + o_, a) for o_ in (-.012, .012)) for a in an]); F = np.fft.rfft(rl); F[8:] = 0; rl = np.fft.irfft(F, 72) + .001; cl_ = np.array([hp + ld * (TS + .010 * sin(a)) + (out_ * cos(a) + sd * sin(a)) * r for a, r in zip(an, rl)])
def thigh(p, q):
    a = 2 * pi * p; r = np.interp(a, an, rl, period=2 * pi); dr = np.cos(a)[:, None] * out_ + np.sin(a)[:, None] * sd; w, h = (np.interp(q, BU, X)[None, :, None] for X in ((-1, -1, -.86, 0, .86, 1, 1), (-.004, .0030, .0040, .0043, .0040, .0030, -.004))); return (hp + ld * TS + (.010 * np.sin(a))[:, None] * ld + r[:, None] * dr)[:, None] + ld * w * .0140 + dr[:, None] * h
part('ThighStrap', thigh, (A_(140), R_(21)), (A_(16), BU[[0, 1, 5, 6]]), 'leather', close_u=False, close_v=True); outward(['ThighStrap', 'ThighStrap_low'], hp + ld * TS)
# ------------------------------------------------------------ bellows pocket on the left thigh
hl, kl = J['upperleg01.L'][0], J['lowerleg01.L'][0]; ll = un(kl - hl); ol = np.array([1., -.10, 0]); ol = un(ol - ll * (ol @ ll)); sl = np.cross(ll, ol)
def patch(name, t0, t1, hw, puff, lo, sag=0.0):
    H = np.array([[0.0] * 25 for _ in range(33)]); tt, xx = np.linspace(t0, t1, 33), np.linspace(-1, 1, 25)
    for i, t in enumerate(tt):
        for j, x in enumerate(xx): a = x * hw / .095; c_ = hl + ll * t; dr = ol * cos(a) + sl * sin(a); h = CT.ray_cast(Vector(c_), Vector(dr), .17); H[i, j] = h[3] if h[0] else .09
    for _ in range(12): H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4; H[:, 1:-1] = (H[:, :-2] + 2 * H[:, 1:-1] + H[:, 2:]) / 4
    def surf(p, q):                                        # q runs across, turning down to the cloth at both ends
        e = np.interp(p, [0, .02, .10, .5, .90, .98, 1], [0, .75, 1, 1 + sag, 1 + .6 * sag, .75, 0])[:, None]; f = np.interp(q, [0, .04, .16, .5, .84, .96, 1], [0, .75, 1, 1.06, 1, .75, 0])[None]; x = np.interp(q, [0, .04, .96, 1], [-1, -.97, .97, 1]); t = t0 + (t1 - t0) * np.interp(p, [0, .02, .98, 1], [0, .012, .988, 1]); h = np.array([np.interp(x, xx, np.array([np.interp(a, tt, H[:, j]) for j in range(25)])) for a in t]); a = x * hw / .095; r = h - .003 + np.minimum(e, f) * (puff + .003) + .0012 * np.sin(9 * p)[:, None] * np.sin(5 * q)[None]
        return (hl + t[:, None] * ll)[:, None] + r[..., None] * (np.cos(a)[:, None] * ol + np.sin(a)[:, None] * sl)[None]
    part(name, surf, (np.unique(np.r_[R_(40), .02, .98]), np.unique(np.r_[R_(34), .04, .96])), lo, 'dye', close_u=False); outward([name, name + '_low'], hl + ll * (t0 + t1) / 2)
patch('Pocket', .075, .262, .054, .0165, ([0, .04, .5, .96, 1], [0, .06, .5, .94, 1]), .35); patch('PocketFlap', .058, .118, .058, .0215, ([0, .1, .97, 1], [0, .06, .94, 1]))
# ------------------------------------------------------------ boots: big rounded toes, laced in front
def boot(s, k):
    kn, an_ = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * pi, S, endpoint=False); yaw = math.atan2(k * .20, 1.0); T_ = .455; fw = np.array([sin(yaw), -cos(yaw), 0.]); sd = np.array([cos(yaw), sin(yaw), 0.]); rows = []; CZ = []; END_ = .425
    ctr = lambda z: kn + (an_ - kn) * min(1, (kn[2] - z) / (kn[2] - an_[2])) + [0, .013, 0]
    for z in np.linspace(T_, .085, 66):
        c = ctr(z); c[2] = z; w = float(np.interp(z, [.085, .115, .15, .20, .27, .34, .40, T_], [.0400, .0455, .0480, .0500, .0560, .0610, .0635, .0640])); dp = w * float(np.interp(z, [.085, .115, .2, .34, .45], [1.0, 1.08, 1.12, 1.10, 1.04])); calf = .006 * np.exp(-((z - .33) / .07) ** 2) * np.clip(-np.sin(u), 0, 1)
        sl_ = ss(.33, .22, z) * ss(.11, .15, z); ph = 2 * pi * (z - .1) / .046; f = sl_ * (.0042 * np.sin(ph + .9 * np.cos(u - .6 * k) + .5 * np.sin(2 * u + 1)) + .0020 * np.sin(ph * 1.7 + 2 * np.cos(u) + k)) * (1 - .6 * np.clip(np.sin(u), 0, 1) ** 4) + .0010 * noise(u, np.full(S, z * 60), 4 + k, 5, 1, 3)
        rows.append(np.stack([np.cos(u) * (w + f), np.sin(u) * (dp + f + calf)], 1)); CZ.append(c)
    Q = np.array(rows); CZ = np.array(CZ); Zs = np.linspace(T_, .085, 66); D_ = Q / np.linalg.norm(Q, axis=2)[..., None]; R_b = np.zeros(Q.shape[:2]); R_t = np.full(Q.shape[:2], 9.)
    for i in range(66):
        for j in range(S):
            dr = Vector(sd * D_[i, j, 0] + fw * D_[i, j, 1])
            if Zs[i] > .13: h = BV.ray_cast(Vector(CZ[i]), dr, .12); R_b[i, j] = h[3] if h[0] else 0
            if Zs[i] > END_: h = CT.ray_cast(Vector(CZ[i]), dr, .16); R_t[i, j] = h[3] - .004 if h[0] else 9
    for _ in range(3): R_b = np.maximum(R_b, (np.roll(R_b, 1, 1) + np.roll(R_b, -1, 1) + R_b) / 3)
    R0 = np.linalg.norm(Q, axis=2); print('boot', s, 'let out for the calf by at most mm', round(1000 * float((R_b + .006 - R0).max()), 1)); d_ = np.maximum(0, R_b + .006 - R0)
    for _ in range(14): d_ = np.maximum(d_, (np.roll(d_, 1, 1) + np.roll(d_, -1, 1) + np.r_[d_[:1], d_[:-1]] + np.r_[d_[1:], d_[-1:]]) / 4)
    R1 = np.minimum(R0 + d_, R_t); v, f = grid((CZ[:, None] + (D_ * R1[..., None])[..., :1] * sd + (D_ * R1[..., None])[..., 1:] * fw)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot')); L = .205; heel = -.078; secs = []
    for x in np.linspace(0, 1, 50):                        # the foot: broad, the toe a round bulge
        y = heel + (L - heel + .012) * x; hw = np.interp(x, [0, .03, .12, .30, .48, .66, .80, .90, .965, 1], [.016, .033, .044, .045, .046, .0545, .0555, .0480, .0300, .006]); top = np.interp(x, [0, .03, .10, .25, .38, .50, .62, .76, .88, .96, 1], [.070, .120, .148, .155, .134, .108, .094, .086, .073, .053, .036]); bot = .021
        a = np.linspace(0, 2 * pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = np.sign(ca) * np.abs(ca) ** .74 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0026 * np.exp(-((x - .56) / .09) ** 2) * np.sin((x - .5) * 135) * np.clip(sa, 0, 1); secs.append(np.array([an_[0], an_[1], 0]) + np.outer(px - .009 * sin(pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot')); LAST.clear()
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .003; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 7; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    out = [(heel - .005 + (L - heel + .022) * x, np.interp(x, [0, .02, .10, .30, .48, .66, .80, .90, .965, 1], [.016, .032, .044, .044, .046, .058, .0595, .0520, .0340, .009]), -.009 * sin(pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, lo, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an_[0], an_[1], 0]) + a * sd + b * fw for a, b in loop])
        for tag, lq, zs in (('', lp, (z0, z0 + .002, z1 - .002, z1)), ('_low', lp[np.unique(np.r_[np.linspace(0, len(r) - 1, lo), len(r) + np.linspace(0, len(r) - 1, lo)].round().astype(int))], (z0, z1))):
            c = lq.mean(0); rows = np.array([np.c_[lq[:, :2], np.full(len(lq), z)] for z in zs]); n_ = len(lq); v = rows.reshape(-1, 3); f = [(i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j) for i in range(len(zs) - 1) for j in range(n_)] + [tuple(range(n_))[::-1], tuple((len(zs) - 1) * n_ + j for j in range(n_))]; fix(obj(name + nm + tag, v, f, 'sole'))
    slab('_sole', .014, .027, lambda x: True, 9); slab('_heel', 0, .015, lambda x: x < .30, 3, .002); slab('_ball', .002, .015, lambda x: x > .42, 5, .003)
    # lacing in front, only on the detailed surface: it is baked and painted
    BT = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); fr = lambda x, z, off: (lambda h: np.array(h[0]) + np.array(h[1]) * off)(BT.ray_cast(Vector(np.array([*ctr(z)[:2], z]) + sd * x + fw * .3), Vector(-fw))); zz = np.linspace(.165, .43, 11)
    for i in range(10):
        for sg in (1, -1): tube(f'{name}_lace{i}{"ab"[sg > 0]}', spline([fr(sg * .015, zz[i], .001), fr(sg * .006, zz[i] * .7 + zz[i + 1] * .3, .0034 + .001 * (sg > 0)), fr(-sg * .006, zz[i] * .3 + zz[i + 1] * .7, .0034 - .001 * (sg < 0)), fr(-sg * .015, zz[i + 1], .001)], 14), .0022, 'cord', up=fw, S=8)
    for x in (.0205, -.0205): tube(f'{name}_lace_edge{"ab"[x > 0]}', np.array([fr(x, z, .0002) for z in np.linspace(.150, .44, 44)]), .0026, 'boot', up=fw, S=8)
    LAST.clear()
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# ------------------------------------------------------------ shirt front in the V, collar, neck band
NK = J['neck01'][0]; NZ = NK[2]
def fy(x, z, src=BV):
    h = src.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return h[0].y if h[0] else np.nan
def shirt(p, q):
    z = NZ - .215 + (.205 * p)[:, None]; w = (np.maximum(0, .205 * p - .030) / .205 * .096 + .024)[:, None]; x = (q[None] * 2 - 1) * w; z = np.broadcast_to(z, x.shape); y = np.array([[fy(a, b) for a, b in zip(r, s_)] for r, s_ in zip(x, z)]); y = np.where(np.isnan(y), np.nanmax(y), y); return np.stack([x, y, z], -1)
g0 = shirt(R_(36), R_(36)); yy = g0[..., 1]
for _ in range(30): yy[1:-1, 1:-1] = np.minimum(yy[1:-1, 1:-1], (yy[:-2, 1:-1] + yy[2:, 1:-1] + yy[1:-1, :-2] + yy[1:-1, 2:]) / 4)
def shirt2(p, q):
    i, j = np.clip(np.searchsorted(R_(36), p, 'right') - 1, 0, 34), np.clip(np.searchsorted(R_(36), q, 'right') - 1, 0, 34); a, b = (p * 35 - i)[:, None, None], (q * 35 - j)[None, :, None]; G = lambda di, dj: g0[np.ix_(i + di, j + dj)]; v = (G(0, 0) * (1 - b) + G(0, 1) * b) * (1 - a) + (G(1, 0) * (1 - b) + G(1, 1) * b) * a
    x = v[..., 0]; pl = np.interp(np.abs(x), [0, .004, .010, .016], [.0045, .0045, .0035, 0]); v[..., 1] += .0110 * ss(.93, 1.0, p)[:, None] + .0085 * ss(.72, 1.0, np.abs(q * 2 - 1))[None] + .006 * ss(.16, .0, p)[:, None]; v[..., 1] -= .0060 + pl + .0022 * np.sin(38 * (x + .3 * v[..., 2])) * np.exp(-(np.abs(x) / .06) ** 2); return v
part('Shirt', shirt2, (R_(60), R_(70)), ([0, .25, .5, .75, .93, 1], [0, .2, .40, .5, .60, .8, 1]), 'dye', close_u=False); outward(['Shirt', 'Shirt_low'], (0, .1, NZ - .1))
def neck_r(z, a):                                          # neck skin: from the axis, angle from the front
    c = Vector((0, float(np.interp(z, [NZ, J['head'][0][2]], [NK[1], J['head'][0][1]])) - .012, z)); dr = Vector((sin(a), -cos(a), 0)); h = BV.ray_cast(c + dr * .115, -dr); return np.array(c), np.array(dr), (.115 - h[3] if h[0] else .06)
def nring(z_of, n=72):
    a = np.linspace(-pi, pi, n, endpoint=False); r = np.array([neck_r(z_of(x), x)[2] for x in a]); F = np.fft.rfft(r); F[7:] = 0; return a, np.fft.irfft(F, n)
ZB = lambda a: NZ + .040 - .026 * cos(a)                   # the band sits higher at the nape
ba, br = nring(ZB)
def bandf(p, q):
    a = 2 * pi * q - pi; r = np.interp(a, ba, br, period=2 * pi); h, o_ = (np.interp(p, [0, .2, .5, .8, 1], X)[:, None] for X in ((-.012, -.010, 0, .010, .011), (.0030, .0052, .0058, .0052, -.002))); C = np.array([neck_r(ZB(x), x)[0] for x in a]); D_ = np.c_[np.sin(a), -np.cos(a), 0 * a]; return C[None] + (r + o_)[..., None] * D_[None] + h[..., None] * np.array([0, 0, 1.])
part('NeckBand', bandf, (R_(20), A_(120)), ([0, .2, .8, 1], A_(16)), 'band'); outward(['NeckBand', 'NeckBand_low'], (0, NK[1], NZ + .03))
tri_ = lambda o: ([v.co[:] for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])
def tree_(parts):
    V_, F_ = [], []
    for a_, b_ in parts: F_ += [tuple(i + len(V_) for i in f) for f in b_]; V_ += a_
    return BVHTree.FromPolygons(V_, F_)
vj, fj = mesh_of('jumper'); CU = tree_([(vj.tolist(), fj), tri_(bpy.data.objects['Bandolier']), tri_(bpy.data.objects['Shirt'])]); down = lambda x, y: next(np.array(h[0]) for h in (CU.ray_cast(Vector((x, y * f, NZ + .10)), Vector((0, 0, -1))) for f in (1, .95, .9, .85, .8, .75, .7, .6)) if h[0] and h[0].z > NZ - .14)
front = lambda x, z: np.array(CU.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]); back_ = lambda x, z: np.array(CU.ray_cast(Vector((x, .6, z)), Vector((0, -1, 0)))[0]); CPN = 73
FOLD = [np.array([0, .050, NZ + .030]), np.array([.046, .038, NZ + .025]), np.array([.069, -.001, NZ + .013]), np.array([.058, -.050, NZ - .016]), front(.026, NZ - .066) + [0, -.007, 0]]      # the line where it turns over
LEAF = {k: [back_(0, NZ - .014), back_(.062, NZ - .010), down(.103, .036), down(.115 if k > 0 else .111, -.012), (down(.108, -.044) + front(.108, NZ - .055)) / 2 if k > 0 else (down(.099, -.044) + front(.099, NZ - .055)) / 2, front(.088, NZ - .104) if k > 0 else front(.071, NZ - .096)] for k in (1, -1)}      # its free edge; his right wing ends beside the strap
half = lambda pts, k: spline(np.array(pts) * [k, 1, 1], 37); TOP = np.vstack([half(FOLD, -1)[::-1], half(FOLD, 1)[1:]]); EDGE = np.vstack([half(LEAF[-1], -1)[::-1], half(LEAF[1], 1)[1:]])
def soften_(A, n):
    for _ in range(n): A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    return A
TOP, EDGE = soften_(TOP, 4), soften_(EDGE, 4); dr_ = EDGE - TOP; NS = np.cross(dr_, np.gradient(TOP, axis=0)); NS /= np.linalg.norm(NS, axis=1)[:, None]; NS *= np.sign((NS * (TOP - [0, .02, NZ - .14])).sum(1))[:, None]; NS = soften_(NS, 12); NS /= np.linalg.norm(NS, axis=1)[:, None]
NT = 13; tt_ = np.linspace(0, 1, NT); LF = TOP[:, None] * (1 - tt_[None, :, None]) + EDGE[:, None] * tt_[None, :, None] + NS[:, None] * (.0085 * np.sin(pi * tt_ ** .7) + .004 * tt_)[None, :, None]; dev = np.zeros((CPN, NT))
for r_ in range(CPN):
    for c_ in range(1, NT): x = LF[r_, c_]; h = CU.ray_cast(Vector(x + NS[r_] * .06), Vector(-NS[r_]), .12); dev[r_, c_] = max(0, (np.array(h[0]) - x) @ NS[r_] + .0045) if h[0] else 0
d2 = dev.copy()
for _ in range(2): d2[1:-1] = np.maximum(d2[1:-1], np.maximum(d2[:-2], d2[2:])); d2[:, 1:-1] = np.maximum(d2[:, 1:-1], np.maximum(d2[:, :-2], d2[:, 2:]) * .9)
for _ in range(5): d2[1:-1] = (d2[:-2] + 2 * d2[1:-1] + d2[2:]) / 4; d2[:, 1:-1] = (d2[:, :-2] + 2 * d2[:, 1:-1] + d2[:, 2:]) / 4
LF += NS[:, None] * np.maximum(d2, dev)[..., None] * np.minimum(1, tt_ * 5)[None, :, None]; print('collar lifted over the cloth by at most mm', round(1000 * float(dev.max()), 1)); CP = []
for r_ in range(CPN):                                      # the stand runs down into the skin of the neck, so nothing shows between them
    A = LF[r_, 0]; inw = un(([0, NK[1] + .005, 0] - A) * [1, 1, 0]); h = BV.ray_cast(Vector(A + [0, 0, -.016] - inw * .01), Vector(inw), .07); CP.append([np.array(h[0]) + inw * .004 if h[0] else A + inw * .012 + [0, 0, -.022], A + inw * .0035 + [0, 0, -.0015], *LF[r_]])
CP = np.array(CP); CP[:, 0] = soften_(CP[:, 0], 4); np.save(P / 'work/collar_foot.npy', CP[:, 0]); NC = CP.shape[1]; print('collar rows', CP.shape)
def collar(p, q):
    """p across his neck from point to point; q: up the stand, over the leaf, round its edge and a little back under it."""
    X = np.array([[[np.interp(t, R_(CPN), CP[:, i, c]) for c in range(3)] for i in range(NC)] for t in p]); sq = np.linspace(0, .93, NC); Y = np.array([[[np.interp(min(t, .93), sq, X[r, :, c]) for c in range(3)] for t in q] for r in range(len(p))])
    for r in range(len(p)):
        inn = un(X[r, -2] - X[r, -1]); n = un([np.interp(p[r], R_(CPN), NS[:, c]) for c in range(3)])
        for j, t in enumerate(q):
            if t > .93: Y[r, j] = X[r, -1] - n * .0040 * min(1, (t - .93) / .035) + inn * .012 * max(0, (t - .965) / .035)
    return Y
part('Collar', collar, (R_(150), np.r_[np.linspace(0, .93, 40), .94, .95, .965, .98, 1]), (R_(21), [.0, .066, .1329, .36, .64, .93, .965]), 'dye', close_u=False); outward(['Collar', 'Collar_low'], (0, .01, NZ - .10))
# the jumper's neck ends under the leaf: what lies inside of its edge goes (high.py)
CT_ = BVHTree.FromObject(bpy.data.objects['Collar'], bpy.context.evaluated_depsgraph_get()); an_ = np.arctan2(TOP[:, 0], -(TOP[:, 1] - .003)); o_ = np.argsort(an_); drop_ = []
for i, f in enumerate(fj):
    c = vj[list(f)].mean(0)
    if c[2] < NZ - .10 or abs(c[0]) > .13: continue
    k = int(np.linalg.norm(EDGE - c, axis=1).argmin()); a = math.atan2(c[0], -(c[1] - .003)); rad_ = math.hypot(c[0], c[1] - .003); inside = rad_ < np.interp(a, an_[o_], np.hypot(TOP[o_, 0], TOP[o_, 1] - .003), period=2 * pi)
    if np.linalg.norm(EDGE[k] - c) > .013 and (CT_.ray_cast(Vector(c - NS[k] * .002), Vector(NS[k]), .05)[0] is not None or (inside and c[2] > NZ - .03)): drop_.append(i)
np.save(P / 'work/jumper_drop.npy', np.array(drop_, int)); print('jumper faces under the collar', len(drop_))
bpy.data.objects.remove(body); print('PARTS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.name.endswith('_low')}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
