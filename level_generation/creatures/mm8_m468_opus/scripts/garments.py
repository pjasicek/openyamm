"""Step 3a: vest and trousers as detailed torn shells, from the cage of the body. The sheet starts as the skin itself, is relaxed and pushed out until it clears the body, gets hand-laid folds and wear, and is cut along ragged lines.
Writes work/garments.npz: Vest, VestIn (lining and rim), Trousers, TrousersIn, Belt, and work/garments_w.npz (bone weights of MakeHuman's rig at every point, `loose`: how far a point belongs to the hanging back piece)."""
from tear import *
from scipy.spatial import cKDTree
b = Mesh.load(P / 'work/body.npz'); r_ = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); v0, f0, _ = b.p['Body']; v, f, W = cc(v0, f0, 2, r_['W']); f = np.asarray(f); S = Mesh.load(P / 'work/skin.npz', ['Skin']).p['Skin']; SK = Tree(S[0], tri(S[1])); g = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
HIDE, LIN, CLOTH, LEATHER, BONE = (.30, .13, .08), (.20, .09, .06), (.10, .30, .12), (.17, .10, .07), (.80, .72, .55); rng = np.random.default_rng(3)
def noise(p, s, seed=0):
    """smooth random field on points, feature size s (metres), about -1..1"""
    q = np.random.default_rng(seed); k = q.normal(0, 1 / s, (24, 3)); a = q.uniform(0, 6.283, 24); return np.sin(p @ k.T + a).sum(1) / 5.
def clear(p, e, gap, it=6, mask=None):
    """pushes a sheet out until it stands `gap` metres off the skin, then relaxes what that disturbed"""
    for _ in range(it):
        d = SK.signed(p); n_ = SK.near(p)[4]; need = np.maximum(gap - d, 0); p = p + n_ * need[:, None]; p = smooth(p, e, 2, .5) if _ < it - 1 else p
    return p
def keep(m, *at): fk = f[m[f].all(1)]; return compact(v, fk, *at)
class Sheet:
    def __init__(s, v, f): s.v, s.f = v, tri(f); s.up(); s.d = np.zeros(len(v))
    def up(s): s.n = vnorm(s.v, s.f); s.K = cKDTree(s.v)
    def fold(s, pts, w, h, valley=.7, side=None):
        """a fold: rounded ridge along the path, a valley beside it; points anywhere near the sheet"""
        c = spline(np.array(pts, float), 40); c = s.v[s.K.query(c)[1]]; c = spline(c[[0, 8, 16, 24, 32, 39]], 60); u = np.linspace(0, 1, 60); w, h = w / 1e3, h / 1e3; ids = np.unique(np.concatenate([np.asarray(q, int) for q in s.K.query_ball_point(c, 3.6 * w)])); d = np.linalg.norm(s.v[ids, None] - c[None], axis=2); i = d.argmin(1); x = d[np.arange(len(ids)), i]; t = un(np.gradient(c, axis=0)); sg = np.sign((np.cross(s.n[ids], t[i]) * (s.v[ids] - c[i])).sum(1)) * (1 if side is None else side); x = x * sg; en = np.sin(math.pi * np.clip(u * .92 + .04, 0, 1))[i] ** .8; wl = w * (.55 + .5 * en); s.d[ids] += h * en * (np.exp(-np.abs(x / wl) ** 1.6) - valley * np.exp(-((x - 1.75 * wl) / (1.05 * wl)) ** 2))
    def press(s, relax=1): s.v = s.v + s.n * smooth(s.d[:, None], edges(s.f), relax, .5); s.d[:] = 0; s.up()
def ray_front(sh, x, z, back=False): t = Tree(sh.v, sh.f); y = 1. if back else -1.; r = t.ray([[x, y, z]], (0, -y, 0), 3.)[0][0]; return np.array([x, y - y * r, z]) if np.isfinite(r) else np.array([x, y * .1, z])
M = Mesh(); out = {}
# ============================================================ vest: front pieces and back piece, joined over the shoulders only
aw = g('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); hw = W[:, bn.index('neck02'):].sum(1) + g('neck01') * .5; reg = (v[:, 2] > .97) & (hw < .55) & (np.abs(v[:, 0]) < .40) & (g('lowerarm', 'wrist', 'finger', 'metacarpal') < .02); vv, ff, wv = keep(reg, W); ff = np.asarray(ff); e = edges(ff); x, y, z = vv.T; rest = vv.copy()
spot = np.exp(-(np.hypot(np.abs(vv[:, 0]) - .105, vv[:, 2] - 1.355) / .042) ** 4) * (vv[:, 1] < -.04); p = smooth(smooth(vv, e, 60, .5), e, 500, .5, spot); p = clear(p, e, .0125, 6); 
# hull over the ribs: hangs straight from the chest to the waist in front
low = ss(1.36, 1.14, z); fr = ss(.02, -.06, y); yc = np.interp(z, [1.05, 1.36], [-.152, -.166]); p[:, 1] = np.where(fr > 0, p[:, 1] * (1 - fr * low * .75) + np.minimum(p[:, 1], yc - .012 * np.cos(x / .12) + .55 * x ** 2 / .12) * fr * low * .75, p[:, 1]); p = clear(p, e, .011, 3); p = smooth(p, e, 200, .5, spot)
sh = Sheet(p, ff); th = np.arctan2(x, -(y + .01))
# the back piece leaves the body below the shoulder blades and stands off more and more; its middle most
bk = ss(-.015, .035, y); loose = bk * ss(1.47, 1.12, z) * (1 - ss(.20, .27, np.abs(x))); hang = np.clip(1.47 - z, 0, 1); sh.v[:, 1] += bk * (.02 * ss(1.47, 1.30, z) + .15 * hang ** 1.4) * (1 - .35 * (x / .2) ** 2); sh.v[:, 0] *= 1 + .10 * loose; sh.up()
for k in (1, -1):                                             # folds of a stiff hide: pulled from the shoulders, long hanging ones behind
    for q, w, h in ((((.175, 1.52), (.140, 1.42), (.115, 1.30)), 13, 8), (((.150, 1.50), (.105, 1.36), (.090, 1.20)), 11, 6), (((.100, 1.30), (.085, 1.20), (.075, 1.10)), 11, 6), (((.150, 1.33), (.135, 1.22), (.128, 1.12)), 12, 7)): sh.fold([ray_front(sh, k * a, c) for a, c in q], w, h)
    for q, w, h in ((((.180, 1.51), (.130, 1.42), (.090, 1.30)), 14, 9), (((.040, 1.47), (.050, 1.32), (.040, 1.12)), 15, 11), (((.110, 1.42), (.115, 1.28), (.105, 1.08)), 15, 12), (((.165, 1.38), (.170, 1.25), (.165, 1.10)), 13, 10), (((.075, 1.36), (.082, 1.22), (.072, 1.06)), 10, 7)): sh.fold([ray_front(sh, k * a + .008 * rng.normal(), c, True) for a, c in q], w, h * rng.uniform(.85, 1.15))
sh.d += .0030 * noise(rest, .030, 1) + .0014 * noise(rest, .011, 2) + .0007 * noise(rest, .005, 3) + .0036 * np.abs(noise(rest * [1, 1, .22], .010, 4)) - .0012; sh.press(1); sh.v = clear(sh.v, e, .0075, 1)
# outlines, on the rest shape: s > 0 is hide
ax = np.abs(x); front = y < .005; Ln = x > 0; cut = []
op = np.interp(z, [1.06, 1.15, 1.25, 1.35, 1.45, 1.52, 1.56, 1.60], [.074, .067, .058, .057, .068, .088, .100, .110]) + np.where(Ln, shag(z, 3, .010, .026, .5), shag(z, 8, .010, .026, .5)); cut.append(np.where(front & (z < 1.60), ax - op, 1.))
cut.append(np.where(z > 1.48, np.maximum(np.hypot(x, y - .030) - .100 - .006 * np.sin(9 * th), np.where(front, -1., 1.560 + 2.6 * x * x - .10 * x + shag(x + .6, 47, .003, .008) - z)), 1.))
awk = wv[:, [i for i, n in enumerate(bn) if 'upperarm' in n]].sum(1); ta = np.abs(np.degrees(np.arctan2(x, -(y + .02)))); fl = np.interp(z, [1.05, 1.2, 1.33, 1.40, 1.45], [74, 74, 74, 74, 90]); rag = np.where(Ln, shag(z + .3, 13, .009, .028), shag(z + .3, 18, .009, .028)); inf = (fl - ta) * .0026 + rag; bl = np.interp(z, [1.05, 1.2, 1.33, 1.40, 1.45], [126, 124, 120, 114, 92]); inb = (ta - bl) * .0026 + np.where(Ln, shag(z + .7, 23, .009, .032), shag(z + .7, 28, .009, .032)); cut.append(np.where((z < 1.45) & (awk < .3), np.maximum(inf, inb), 1.)); front = np.where(z < 1.45, ta < 92, front)
awk = wv[:, [i for i, n in enumerate(bn) if 'upperarm' in n]].sum(1); arm_t = np.ones(len(vv))                                      # shoulder caps end a hand's breadth down the upper arm
for s_, k in (('L', 1), ('R', -1)): a, e1 = J['upperarm01.' + s_], J['lowerarm01.' + s_]; u = un(e1 - a); m = (x * k > 0) & (awk > .3); q = vv[m] - a; t = q @ u; r = q - np.outer(t, u); ph = np.arctan2(r[:, 1], (r @ np.cross(u, [0, 1, 0])) * -k); arm_t[m] = .082 + shag(ph * .055 + .5, 33 if k > 0 else 37, .009, .030, .5) - t; 
under_ = ss(1.45, 1.40, z); cut.append(arm_t)
for s_, k in (('L', 1), ('R', -1)): a, e1 = J['upperarm01.' + s_], J['lowerarm01.' + s_]; u = un(e1 - a); q = vv - a; t = q @ u; up_ = q @ un(np.array([0, 0, 1.]) - u * u[2]); cut.append(np.where((x * k > 0) & (t > -.03) & (ax > .185) & (z > 1.36), up_ + .030 - .35 * np.maximum(t, 0) + shag(y + .5, 41, .003, .006), 1.))        # open below the arm
hemf = np.interp(x, [-.16, -.12, -.09, -.05, .05, .08, .11, .14, .16], [1.122, 1.106, 1.094, 1.116, 1.098, 1.084, 1.094, 1.108, 1.126]) + .096 + shag(x + .4, 41, .008, .022); cut.append(np.where(front, z - hemf, 1.))
hemb = np.interp(x, [-.18, -.13, -.09, -.05, -.01, .03, .07, .12, .17], [1.080, 1.048, 1.086, 1.096, 1.054, 1.040, 1.070, 1.036, 1.080]) + .014 + shag(x + .9, 43, .012, .042); cut.append(np.where(~front, z - hemb, 1.))
nv = vnorm(vv, tri(ff))
for c, sd, k, r0, r1, sq, ro in (((-.205, -.04, 1.528), 7, 5, .003, .0085, 3.2, .7), ((.215, -.04, 1.522), 8, 5, .003, .0085, 3.0, -.6), ((-.112, -.15, 1.300), 6, 6, .005, .013, 1.3, -.3), ((.070, .10, 1.330), 9, 6, .005, .014, 1.5, .3), ((-.095, .10, 1.225), 12, 6, .005, .012, 1.4, .2)): cut.append(hole(vv, nv, np.array(c), sd, k, r0, r1, sq, ro))
s = np.min(cut, axis=0); o, fo, wo, lo = clip(sh.v, tri(ff), s, wv, loose); o, fo, wo, lo = biggest(o, fo, wo, lo); d = edge_distance(o, fo, .03); n = vnorm(o, fo); o = o + n * ((.0035 * np.exp(-d / .010) * (.4 + noise(o, .03, 9)))[:, None])      # edges curl a little
V, F, K, wo, lo = shell(o, fo, .0065 + .0012 * noise(o, .02, 5), wo, lo); vm, fm = compact(V, F[K == 0]); M.add('Vest', V, F[K == 0], HIDE); M.add('VestIn', V, F[K > 0], LIN); out['Vest'] = (wo, lo); print('vest', len(F), 'pieces ok, z', V[:, 2].min().round(3), V[:, 2].max().round(3))
# ============================================================ trousers
KL = {s_: J['lowerleg01.' + s_] for s_ in 'LR'}; lwz = v[:, 2]; reg = (v[:, 2] < 1.20) & (v[:, 2] > .28) & (aw < .01); vv, ff, wv = keep(reg, W); ff = np.asarray(ff); e = edges(ff); x, y, z = vv.T; rest = vv.copy(); seat = np.exp(-(x / .040) ** 4) * ss(-.02, .02, y) * ss(.84, .88, z); p = smooth(smooth(vv, e, 120, .5), e, 700, .5, seat)
cr = np.exp(-(x / .045) ** 2) * ss(.99, .90, z); p = clear(p, e, .010, 5); sh = Sheet(p, ff)
for s_, k in (('L', 1), ('R', -1)):                          # below the knee the legs are loose tubes, wider than the calf
    a, c_ = KL[s_], J['foot.' + s_]; m = x * k > 0; hp = J['upperleg01.' + s_]; tt = (a[2] - z[m]) / (a[2] - c_[2]); th_ = (z[m] - a[2]) / (hp[2] - a[2]); ax_ = np.where((z[m] < a[2])[:, None], a + np.outer(tt, c_ - a), a + np.outer(th_, hp - a)); ax_ = ax_ + [0, .012, 0]; dd = (sh.v[m] - ax_) * [1, 1, 0]; r = np.linalg.norm(dd, axis=1) + 1e-9; w = ss(a[2] + .44, a[2] + .12, z[m]); want = np.maximum(r, np.interp(z[m], [a[2] - .15, a[2], a[2] + .20], [.096, .088, .101])); sh.v[m] = sh.v[m] + dd / r[:, None] * ((want - r) * w)[:, None]
    hipw = ss(.55, .85, z[m]) * ss(1.06, .98, z[m]); sh.v[m] += sh.n[m] * (.010 * hipw)[:, None]
sh.up()
for k, s_ in ((1, 'L'), (-1, 'R')):                           # pull folds at crotch and hip, bunching above and behind the knee, drags over the shin
    kz = KL[s_][2]
    for q, w, h in ((((.012, .915), (.075, .945), (.135, .985)), 13, 8), (((.010, .895), (.045, .815), (.060, .72)), 12, 7), (((.014, .905), (.075, .865), (.120, .79)), 12, 7), (((.016, .885), (.080, .900), (.150, .925)), 13, 8), (((.022, .850), (.085, .840), (.150, .860)), 12, 6.5), (((.10, .75), (.145, .70), (.185, .66)), 13, 6), (((.090, kz + .10), (.140, kz + .075), (.205, kz + .095)), 14, 3.5), (((.100, kz - .045), (.155, kz - .065), (.215, kz - .035)), 13, 3), (((.055, 1.045), (.075, .99), (.080, .93)), 10, 6), (((.120, 1.05), (.130, .99), (.125, .92)), 11, 6), (((.060, .96), (.095, .80), (.130, kz + .14)), 15, 8), (((.150, .98), (.165, .82), (.160, kz + .12)), 14, 8), (((.090, .72), (.115, .62), (.150, kz + .03)), 13, 7)): sh.fold([ray_front(sh, k * a, c) for a, c in q], w * 1.1, h * 1.95 * rng.uniform(.85, 1.15))
    for q, w, h in ((((.018, .885), (.080, .865), (.140, .895)), 14, 9), (((.060, kz + .115), (.115, kz + .10), (.185, kz + .16)), 13, 8), (((.070, kz + .035), (.120, kz + .085), (.190, kz + .20)), 12, 7), (((.020, .905), (.060, .955), (.075, 1.02)), 12, 7), (((.020, .845), (.085, .820), (.150, .835)), 13, 8), (((.095, kz + .06), (.150, kz + .035), (.210, kz + .055)), 11, 8), (((.095, kz + .015), (.150, kz - .008), (.215, kz + .012)), 11, 9), (((.100, kz - .035), (.155, kz - .055), (.215, kz - .025)), 11, 8), (((.060, 1.04), (.075, .98), (.070, .93)), 11, 7), (((.120, 1.04), (.125, .97), (.110, .92)), 11, 6), (((.080, .80), (.120, .70), (.160, kz + .12)), 14, 8)): sh.fold([ray_front(sh, k * a, c, True) for a, c in q], w * 1.1, h * 1.95 * rng.uniform(.85, 1.15))
t_ = np.arctan2(x, -(y + .01)); sh.d += ss(.955, 1.04, z) * (.0032 * np.sin(24 * t_ + 1.7 * np.sin(3 * t_)) + .002 * np.sin(15 * t_ + 1)) + .0034 * noise(rest, .035, 21) + .0012 * noise(rest, .012, 22); sh.press(1); sh.v = clear(sh.v, e, .0055, 2); d_ = SK.signed(sh.v); sh.v = sh.v - SK.near(sh.v)[4] * (np.maximum(d_ - .0065, 0) * ss(1.038, 1.072, z))[:, None]      # the belt draws the top close
cut = []; nv = vnorm(vv, tri(ff))
for s_, k, seed, base in (('L', 1, 51, -.118), ('R', -1, 57, -.080)):
    a, c_ = KL[s_], J['foot.' + s_]; ctr = a + np.outer((a[2] - z) / (a[2] - c_[2]), c_ - a); ph = np.degrees(np.arctan2((x - ctr[:, 0]) * k, -(y - ctr[:, 1])))      # 0 = front, + = outside
    pts = [(-180, .012), (-150, -.024), (-125, .020), (-98, -.012), (-70, .022), (-45, -.020), (-20, .012), (8, -.030), (34, .010), (56, -.026), (84, .010), (112, -.034), (140, .014), (160, -.012), (180, .012)]
    if k < 0: pts = [(-180, .015), (-150, -.02), (-125, .02), (-95, .0), (-65, .018), (-45, .010), (-28, .012), (18, .004), (30, -.050), (48, -.085), (70, -.060), (90, -.075), (115, -.020), (145, .010), (180, .015)]
    cut.append(np.where((x * k > 0) & (z < .70), z - (a[2] + base) - np.interp(ph, *zip(*pts)) - fray(np.radians(ph + 180) * .085, seed, .008, .026), 1.))
    if k < 0: sl = np.abs((ph - 8) * .0013 + .004 * np.sin(z * 90)) - np.interp(z, [a[2] - .10, a[2] + .02, a[2] + .062], [.026, .015, -.004]) - fray(z + .2, 71, .002, .005) * .8; cut.append(np.where((x * k > 0) & (z < a[2] + .09) & (np.abs(ph) < 80), sl, 1.))                                          # the right leg is slit in front up over the knee
cut.append(1.102 - z)
for c, sd, k, r0, r1, sq, ro in (((KL['L'][0] + .080, .025, KL['L'][2] + .185), 61, 5, .026, .040, 1.6, .15),): cut.append(hole(vv, nv, np.array(c), sd, k, r0, r1, sq, ro))
o, fo, wo = clip(sh.v, tri(ff), np.min(cut, axis=0), wv); o, fo, wo = biggest(o, fo, wo); d = edge_distance(o, fo, .03); n = vnorm(o, fo); o = o + n * ((.0045 * np.exp(-d / .012) * (.35 + noise(o, .03, 29)) * (o[:, 2] < 1.0))[:, None]); V, F, K, wo = shell(o, fo, .0028, wo); M.add('Trousers', V, F[K == 0], CLOTH); M.add('TrousersIn', V, F[K > 0], tuple(q * .7 for q in CLOTH)); out['Trousers'] = (wo, np.zeros(len(V))); print('trousers', len(F), V[:, 2].min().round(3))
# ============================================================ belt: a dark strap round the top of the trousers, its ends open in front
TB = Tree(M.p['Trousers'][0], M.p['Trousers'][1]); bv = M.p['Trousers'][0]; bv = bv[np.abs(bv[:, 2] - 1.075) < .02]; YB = (bv[:, 1].min() + bv[:, 1].max()) / 2
def round_(T_, z_):
    """metres from the middle of the belt to the surface, all round, at heights z_"""
    r = T_.ray(np.stack([0 * a, 0 * a + YB, z_], -1), np.stack([np.sin(a), -np.cos(a), 0 * a], -1), .3)[0]; r = np.where(np.isfinite(r), r, 0.); r[-1] = r[0]; return r
zc = lambda a: 1.082 + .006 * np.cos(a) + .003 * np.sin(2 * a + 1); a = np.linspace(0, 2 * math.pi, 181); hh = .028 + .002 * np.sin(5 * a) + .0015 * np.sin(10 * a + 2)
prof = np.array([(-1, .001), (-1, .0055), (-.93, .0075), (-.4, .0085), (0, .0080), (.4, .0085), (.93, .0075), (1, .0055), (1, .0005), (.5, .0002), (0, .0002), (-.5, .0002)]); smo = lambda r: gaussian_filter(r, 5, mode='wrap')
def lean(s_):
    """what lies under the strap at this height: trousers, above them his skin; so it leans in with the waist"""
    z_ = zc(a) + s_ * hh; return smo(np.maximum(round_(TB, np.minimum(z_, 1.094)), round_(SK, z_) + .004)) + .001
Y = YB * np.ones(len(a)); sv = np.linspace(-1, 1, 5); RS = np.array([lean(s_) for s_ in sv]); RS[0] = np.maximum(RS[0], RS[1] - .004); at_s = lambda s_: np.array([np.interp(s_, sv, RS[:, i]) for i in range(len(a))]); r0 = at_s(0); yc = Y
rows = np.stack([np.stack([np.sin(a) * (at_s(s_) + t), yc - np.cos(a) * (at_s(s_) + t), zc(a) + s_ * hh], -1) for s_, t in prof], 1)[:-1]; V, F = grid(np.concatenate([rows, rows[:1]]), cap0=False, cap1=False); V, F = cc(V, outward(V, F), 1); M.add('Belt', V + vnorm(V, tri(F)) * (.0007 * noise(V, .012, 31))[:, None], F, LEATHER); np.savez(P / 'work/belt_rows.npz', a=a, r=r0, yc=yc, z=zc(a), h=hh, rb=at_s(-1), rt=at_s(1)); print('belt over the skin at its top edge, mm', ((at_s(1) - round_(SK, zc(a) + hh)) * 1e3).round(1)[::20])
M.save(P / 'work/garments.npz'); np.savez_compressed(P / 'work/garments_w.npz', bn=np.array(bn), **{k: q[0].astype('f4') for k, q in out.items()}, **{k + '_loose': q[1].astype('f4') for k, q in out.items()}); print({k: len(q[1]) for k, q in M.p.items()})
