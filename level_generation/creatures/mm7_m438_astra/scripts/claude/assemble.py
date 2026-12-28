"""Claude round, step 4: trousers cut and finished (tears, hems, rims, threads, skin behind the holes), torn flesh reduced, everything joined with the parts that stay byte for byte.
Writes work/body.npz + club.npz (game mesh, metres) and work/c/hi.npz (detailed mesh per part, metres). Counts are printed per part."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from meshops import *
import solids
from skin import loose_hand
from bvh import Tree
KEEP = ['Skull', 'Torso', 'L arm', 'R arm', 'Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4', 'Teeth', 'Eye', 'L foot', 'R foot', 'L heel', 'R heel', 'L toes', 'R toes']
COL = np.array([[.34, .10, .08], [.62, .55, .40], [.20, .05, .05], [.42, .42, .36], [.55, .48, .33], [.16, .14, .09], [.5, .47, .38], [.08, .03, .03]])
# ---------------------------------------------------------------- trousers
#        side, angle deg (0 out, -90 front, 90 back), height, half width, half height
HOLES = [(1, -68, 568, 19, 54), (1, -88, 312, 13, 40), (1, -14, 452, 11, 36), (1, 112, 262, 15, 46), (-1, -84, 900, 19, 21), (-1, 14, 748, 21, 72)]
def flatc(q):
    side = np.where(q[:, 0] < 0, -1, 1); x = np.abs(q[:, 0]) - 88; return side, np.arctan2(q[:, 1], x), np.hypot(x, q[:, 1]), q[:, 2]
def tear(q):
    """mm to the edge of the nearest hole, negative inside."""
    s, a, r, z = flatc(q); n1 = noise(q, 1 / 15, 81, 2); n2 = noise(q, 1 / 5.5, 82, 2); out = np.full(len(q), 1e3); who = np.zeros(len(q), int)
    for i, (sd, an, zc, hw, hh) in enumerate(HOLES):
        dc = np.angle(np.exp(1j * (a - np.radians(an)))) * 78 + (.18 * (z - zc) if i % 2 else -.10 * (z - zc)); e = (np.abs(dc / hw) ** 1.5 + np.abs((z - zc) / hh) ** 1.5) ** (1 / 1.5) + .20 * n1 + .10 * n2; h = np.where(s == sd, (e - 1) * hw, 1e3); b = h < out; out[b] = h[b]; who[b] = i
    return out, who
def hemline(q):
    s, a, r, z = flatc(q); c = np.c_[np.cos(a) * 78, np.sin(a) * 78, 0 * a]; R = 540 + 20 * np.cos(a + 2.2) + 34 * noise(c, 1 / 37, 91, 2) + 13 * noise(c, 1 / 11, 92, 2) - 20 * bell(np.angle(np.exp(1j * (a + 2.3))), 0, .22) - 26 * bell(np.angle(np.exp(1j * (a - .9))), 0, .16); return np.where(s < 0, z - R, z - LHEM(a, c))
def LHEM(a, c):
    """Left hem: over the instep in front, low at the heel, uneven, three tears that run up."""
    D = lambda q: np.angle(np.exp(1j * (a - q))); return 47 + 33 * ss(.1, -.85, np.sin(a)) + 8 * noise(c, 1 / 26, 93, 2) + 4 * noise(c, 1 / 8, 94, 2) + 52 * bell(D(-.35), 0, .11) + 34 * bell(D(2.0), 0, .10) + 24 * bell(D(-2.5), 0, .12)
def finish_rim(v, f, flat, drop, lean=False):
    """Thickness and turned-in edge: v,f open sheet -> closed-looking sheet. Own points for the rim, so the edge stays sharp."""
    n = vnormals(v, f); V = [v]; F = [f]; Q = [flat]; o = len(v); u, _, _ = edges(f); nb = sp.coo_matrix((np.ones(2 * len(u)), (np.r_[u[:, 0], u[:, 1]], np.r_[u[:, 1], u[:, 0]])), (len(v),) * 2).tocsr(); mean = nb @ v / np.maximum(np.asarray(nb.sum(1)), 1)
    for l in loops(f):
        l = np.array(l); m = len(l)
        if m < 3: continue
        p = v[l]; nn = n[l]; inn = mean[l] - p; inn = unit(inn - nn * (inn * nn).sum(1)[:, None]); s, a, r, z = flatc(flat[l]); med = np.median(z); big = np.ptp(p, axis=0)[:2].min() > 60
        if big and med > 990: c = p * [.78, .76, 1]; c[:, 2] = p[:, 2] - 24; kind = [p, p - nn * 3.2, c]
        elif big: d = 30 if med < 200 else 44; e = p[:, :2].mean(0) if med < 200 else np.array([np.sign(flat[l, 0].mean()) * 88, 2]); k = .36 if med < 200 else .60; c = p.copy(); c[:, :2] = e + (p[:, :2] - p[:, :2].mean(0)) * k; c[:, 2] = p[:, 2].mean() * (.7 if med > 200 else 1) + p[:, 2] * (.3 if med > 200 else 0) + d; up = p - nn * 6 + [0, 0, 26]; deep = p.copy(); deep[:, :2] = [88, 4] + (p[:, :2] - [88, 4]) * .42; deep[:, 2] = 150; kind = [p, p - nn * 3.2, up, deep] if med < 200 else [p, p - nn * 3.2 , c]          # hem: the inside of the cloth goes up a hand, no plate across the leg
        else: kind = [p, p - nn * 3.4, p - nn * (10. if lean else 5.) + inn * drop]          # game mesh: the rim runs back into the skin behind it, no gap to look through
        if lean and (not big or med > 990): kind = [kind[0], kind[2]]
        for j, k in enumerate(kind): V.append(k); Q.append(flat[l])
        i = np.arange(m); i2 = (i + 1) % m
        for j in range(len(kind) - 1): A = o + j * m; B = A + m; F += [np.c_[A + i2, A + i, B + i], np.c_[A + i2, B + i, B + i2]]
        o += m * len(kind)
    return np.vstack(V), np.vstack(F), np.vstack(Q)
def stitch_relief(q):
    """Seams, hem, waist gathers, one sewn patch on the right thigh and one on the seat, wrinkles between the big folds (mm, along the normal)."""
    s, a, r, z = flatc(q); d = 0 * z; x = q[:, 0]; c = np.angle(np.exp(1j * a)) * 78; ci = np.angle(np.exp(1j * (a - np.pi))) * 78
    for t, on in ((c - 6, ss(985, 940, z)), (ci - 2, ss(770, 740, z)), (x * 1. + 3, ss(790, 815, z))): d += on * (1.3 * ss(7, 5.6, np.abs(t)) - .9 * bell(t, 7, 1.0) - .8 * bell(np.abs(t), 3.6, .8) * (np.sin(z * 1.25) > -.3))
    L_ = (s > 0) & (z < 160); hz = z - LHEM(a, np.c_[np.cos(a) * 78, np.sin(a) * 78, 0 * a]); d += L_ * (1.2 * ss(22, 20.5, hz) - .9 * bell(hz, 22.5, 1.1) - .8 * bell(hz, 17, .8) * (np.sin(a * 78 * 1.25) > -.3)) * ss(-.2, .2, noise(q, 1 / 40, 99, 2) + .25); th = np.arctan2(x, -q[:, 1]); d += ss(940, 1000, z) * (2.2 * np.sin(23 * th + 1.5 * np.sin(4 * th)) + 1.3 * np.sin(41 * th)) * ss(1046, 1022, z)
    for sd, an, zc, w, h, tl in ((-1, -76, 648, 34, 30, .16), (1, 78, 800, 30, 36, -.2)):
        u = np.angle(np.exp(1j * (a - np.radians(an)))) * 80; w_ = z - zc; u, w_ = u * np.cos(tl) + w_ * np.sin(tl), w_ * np.cos(tl) - u * np.sin(tl); e = np.maximum(np.abs(u) - w, np.abs(w_) - h) + 1.6 * noise(q, 1 / 12, 95, 2); on = s == sd; d += on * (1.7 * ss(1, -1, e) - 1.0 * bell(e, 1.6, 1.1) + ss(-60, 0, e) * 0 + 1.2 * bell(e, -.5, 4.2) * (np.sin((np.where(np.abs(u) / w > np.abs(w_) / h, w_, u)) * .95) > .45))
    d += 1.1 * noise(q, (1 / 30, 1 / 30, 1 / 11), 96, 3) + .5 * noise(q, 1 / 7, 97, 2); t, _ = tear(q); hm = hemline(q); near = np.minimum(np.abs(t), np.abs(hm)); d += 2.0 * bell(near, 0, 5) + 1.0 * bell(near, 0, 14) * noise(q, 1 / 3.2, 98, 2); return d
def folds(q):
    """Few, long, flat folds (mm) the cloth run is too coarse for: pull lines out of the crotch, two rolls behind the knee, a slack stack above the hem, long slants on the thigh. Uneven in strength, so they do not look like crumpled foil."""
    s, a, r, z = flatc(q); w = noise(q, 1 / 75, 301, 2); w2 = noise(q, 1 / 40, 302, 2); front = ss(.1, -.5, np.sin(a)); back = ss(-.1, .5, np.sin(a)); rd = lambda t: (1 - np.abs(np.sin(t))) ** 1.3 - .40; some = lambda k: ss(-.35, .45, noise(q, 1 / 95, 310 + k, 2))
    x, y = np.abs(q[:, 0]) - 4, z - 800; R = np.hypot(x, y); d = 8. * rd(2.6 * np.arctan2(y, x) + 1.0 * w) * ss(34, 85, R) * ss(260, 130, R) * (.8 * front + .55 * back) * (.35 + .65 * some(0))
    L_ = s > 0; k = bell(z, np.where(L_, 505, 560), 70); d += k * rd(z / 27 + .9 * np.cos(a - 1.4) + 1.1 * w) * (8. * back + 1.5 * front) * (.4 + .6 * some(1))
    d += L_ * ss(300, 215, z) * ss(62, 96, z) * 5.5 * rd(z / 27 + 1.1 * np.sin(a + .6) + 1.1 * w + .3 * w2) * (.3 + .7 * some(2)); d += 4.0 * rd(z / 70 + .8 * a + 1.3 * w) * ss(900, 830, z) * ss(560, 660, z) * some(3); d += L_ * 3.5 * rd(z / 60 - .8 * a + 1.3 * w) * ss(470, 400, z) * ss(240, 300, z) * some(4); return d
def calm(v, f, z):
    """The cloth run crumples evenly; most of its short waves go, the long ones stay."""
    w = taubin(v, f, 60, .55, -.56); k = (.62 * ss(985, 900, z))[:, None]; return v + (w - v) * k
def clear_waist(v, q):
    """The waistband lies on the skin all round: 4 to 6 mm, on the belly, the flanks and the small of the back."""
    o = np.load(W / 'astra/body.npz'); t = o['f'][(o['part'] == 'Torso')[o['f']].all(1)]; bv = o['v'] * 1000; bv = np.where((o['part'] == 'Torso')[:, None], warp(bv, 'body'), bv); k = np.flatnonzero(q[:, 2] > 960); p = v[k]; out = p * [1, 1, 0]; out[:, 1] += 3; out = unit(out); d, i, c, w, _ = Tree(bv, t).near(p, 99); g = ((p - (bv[t[i]] * w[:, :, None]).sum(1)) * out).sum(1); up = ss(960, 985, q[k, 2]); on = ss(985, 1012, q[k, 2]); push = np.minimum(np.maximum(0, 5. - g) * up, 14) - np.clip(g - 5., 0, 40) * on; v = v.copy(); v[k] += out * push[:, None]; return v
def corners(v, f, tol=4.):
    """Points of the torn edges that carry their shape (Douglas-Peucker, mm): the reduction may not touch them."""
    k = np.zeros(len(v), 'u1')
    def dp(l):
        if len(l) < 3: return
        a, b = v[l[0]], v[l[-1]]; u = b - a; t = np.clip(((v[l] - a) @ u) / max(u @ u, 1e-9), 0, 1); d = np.linalg.norm(v[l] - a - t[:, None] * u, axis=1); i = int(d.argmax())
        if d[i] > tol: k[l[i]] = 1; dp(l[:i + 1]); dp(l[i:])
    for l in loops(f):
        l = np.array(l)
        if v[l][:, 2].mean() > 990 or len(l) < 6: continue
        j = int(np.linalg.norm(v[l] - v[l[0]], axis=1).argmax()); k[l[0]] = k[l[j]] = 1; dp(l[:j + 1]); dp(np.r_[l[j:], l[0]])
    return k
def tame_hem(v):
    """The cloth run spreads out where it met the floor. Below 170 mm the left leg keeps the width it has at 170 and narrows a little to the instep, so the hem hangs instead of standing out."""
    k = np.flatnonzero((v[:, 0] > 0) & (v[:, 2] < 230)); c = np.array([88., 6]); d = v[k, :2] - c; r = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0]); ref = (v[k, 2] > 160) & (v[k, 2] < 195); o = np.argsort(a[ref]); A, R = a[ref][o], r[ref][o]; g = np.linspace(-np.pi, np.pi, 73); m = np.array([np.median(R[np.abs(np.angle(np.exp(1j * (A - x)))) < .16]) for x in g]); w = ss(185, 130, v[k, 2]); t = np.interp(a, g, m) * (1 - .07 * ss(130, 50, v[k, 2])); new = np.where(r > t, t + .22 * (r - t), r); v = v.copy(); v[k, :2] = c + d * ((r + (new - r) * w) / r)[:, None]; return v
def pants():
    D = np.load(N / 'pants_sim.npz'); from pic import tris; f = tris(D['q']); v, q = D['v'], D['flat']; v = calm(taubin(v, f, 3), f, q[:, 2]); hip = ss(860, 960, q[:, 2])[:, None]; v = warp(v, 'leg') * (1 - hip) + warp(v, 'body') * hip; v = tame_hem(clear_waist(v, q))
    M, f1 = loop(f, len(v)); v1 = M @ v; q1 = M @ q; M2, f2 = loop(f1, len(v1)); v2 = M2 @ v1; q2 = M2 @ q1; res = []; v1 = v1 + vnormals(v1, f1) * folds(q1)[:, None]; v2 = v2 + vnormals(v2, f2) * folds(q2)[:, None]
    for hi, (vv, ff, qq) in ((1, (v2, f2, q2)), (0, (v1, f1, q1))):
        if not hi: whole = (vv, ff, qq)
        for fn in (lambda x: tear(x)[0], hemline, lambda x: 1041 - x[:, 2]): m, ff = clip(ff, fn(qq)); vv = m @ vv; qq = m @ qq
        ix, ff = largest(ff, len(vv)); vv = vv[ix]; qq = qq[ix]
        if hi: vv = vv + vnormals(vv, ff) * stitch_relief(qq)[:, None]; vv, ff, qq = finish_rim(vv, ff, qq, 9)
        else:
            k, lf = simplify(vv, ff, NP, nw=.3, sharp=corners(vv, ff)); lo, lq = vv[k], qq[k]; base = (lo, lf, lq); vv, ff, qq = finish_rim(lo, lf, lq, 14, True)
        res.append((vv, ff, qq))
    return res, base, whole
def threads(lo, lf, lq):
    """A few warp threads that still hold across the larger holes: thin prisms, seen from 3 m as the frayed web of the sprite."""
    H, G = [], []; r = np.random.default_rng(11); lp = loops(lf); n = vnormals(lo, lf)
    for l in lp:
        l = np.array(l); p = lo[l]; q = lq[l]
        if np.ptp(p, axis=0)[:2].min() > 60 or np.ptp(q[:, 2]) < 55: continue
        z0, z1 = q[:, 2].min(), q[:, 2].max(); s, a, _, z = flatc(q); ca = np.angle(np.mean(np.exp(1j * a))); u = np.angle(np.exp(1j * (a - ca)))
        for k, t in enumerate((.30, .58) if np.ptp(z) > 90 else (.45,)):
            zz = z0 + (z1 - z0) * t; pick = lambda sg, zq: l[np.argmin(np.where(np.sign(u) == sg, np.abs(z - zq), 1e9))]; A, B = pick(-1, zz), pick(1, zz + r.uniform(-14, 14)); pa, pb = lo[A] - n[A] * 1.5, lo[B] - n[B] * 1.5; mid = (pa + pb) / 2 - (0, 0, r.uniform(3, 8)) + (n[A] + n[B]) * .7; ky = [(*pa, 1.5), (*mid, 1.15), (*pb, 1.5)]; pr = lambda th, t: 1 + 0 * th
            H.append(solids.loft(solids.shaft(ky, np.linspace(0, 1, 24), 8, pr, (0, 0, 1))) + (5,)); G.append(solids.loft(solids.shaft(ky, np.array([0, .5, 1.]), 3, pr, (0, 0, 1))) + (5,))
    return solids.cat(H), solids.cat(G)
RINGS = {1: [92, 128, 166, 208, 246, 284, 322, 362, 408, 456, 505, 540, 575, 612, 655], -1: [600, 648, 690, 735, 780, 830, 876, 905, 940]}
def behind(whole, foot):
    """Closed legs inside the trousers. Every tear shows wounded skin close behind the cloth from any angle, and the foot runs up into the leg. One tube per side: radius = the uncut cloth of the game mesh less a gap (5 mm at a tear, 13 mm elsewhere)."""
    from scipy.ndimage import gaussian_filter, minimum_filter, map_coordinates
    cv, cf, cq = whole; c = cv[cf].mean(1); H, G, WH, WG = [], [], [], []; ft = Tree(foot[0], foot[1]); wt = leg_weights(cq)
    for sd in (1, -1):
        zr = RINGS[sd]; A = np.arange(144) * 2 * np.pi / 144; Z = np.arange(zr[0], zr[-1] + 2, 3.); k = (c[:, 0] * sd > -25) & (c[:, 2] > zr[0] - 40) & (c[:, 2] < zr[-1] + 40); tr = Tree(cv, cf[k]); a, z = np.meshgrid(A, Z); dr = np.stack([np.cos(a), np.sin(a), 0 * a], -1).reshape(-1, 3); ax = np.c_[np.full(a.size, 88. * sd), np.interp(z.ravel(), [80, 300, 520, 700, 940], [6, 2, 4, 0, 2]), z.ravel()]
        t, i, _ = tr.ray(ax + dr * 15, dr, 150.); R = np.where(np.isfinite(t), 15 + t, np.nan); hit = np.where(np.isfinite(t), i, 0); p = ax + dr * np.where(np.isfinite(R), R, 60)[:, None]; _, i, _, w, _ = tr.near(p, 200); tq = (cq[cf[k][i]] * w[:, :, None]).sum(1); tw = sum(wt[cf[k][i, b]] * w[:, b:b + 1] for b in range(3)); h = tear(tq)[0]
        R = np.where(np.isfinite(R), R, 62).reshape(a.shape); R = minimum_filter(R, (5, 5), mode=('nearest', 'wrap')); R = gaussian_filter(R, (2, 2), mode=('nearest', 'wrap')); h = h.reshape(a.shape); gap = 5 + 8 * ss(8, 40, h); r = np.maximum(R - gap, 22); r = np.where(np.cos(a) * sd < -.05, np.minimum(r, 84 / np.maximum(-np.cos(a) * sd, .05)), r)      # never past the middle, so never into the other leg
        if sd > 0: tf = ft.ray(ax + dr * 150, -dr, 150.)[0].reshape(a.shape); rf = np.where(np.isfinite(tf), 150 - tf, 45); r = np.minimum(r, rf - 4 + 40 * ss(150, 200, z)); fw = foot[2]
        n = 10 if sd > 0 else 9; zi = lambda q: (np.asarray(q, float) - zr[0]) / 3
        for fine in (1, 0):
            aa, zz = (np.meshgrid(np.arange(200) * 2 * np.pi / 200, np.linspace(zr[0], zr[-1], (zr[-1] - zr[0]) // 2))) if fine else np.meshgrid((np.arange(n) + .5 * 0) * 2 * np.pi / n, np.array(zr, float)); smp = lambda M_: map_coordinates(M_, [zi(zz).ravel(), aa.ravel() / (2 * np.pi) * 144], order=1, mode='grid-wrap' if 0 else 'nearest').reshape(aa.shape)
            pad = lambda M_: np.c_[M_, M_[:, :1]]; rr = smp(pad(r)); hh = smp(pad(h)); q = np.stack([88. * sd + np.cos(aa) * rr, np.interp(zz, [80, 300, 520, 700, 940], [6, 2, 4, 0, 2]) + np.sin(aa) * rr, zz], -1); fl = q.reshape(-1, 3)
            if fine: nz = noise(fl, 1 / 12, 100, 2).reshape(aa.shape); wd = ss(5, -3, hh + 5 * nz); dv = np.stack([np.cos(aa), np.sin(aa), 0 * aa], -1); q = q + dv * (-3.5 * wd + 1.2 * bell(hh + 5 * nz, 7, 4) + wd * 1.1 * noise(fl, (1 / 3.2, 1 / 3.2, 1 / 26), 120, 2).reshape(aa.shape) + .4 * noise(fl, 1 / 5, 7, 2).reshape(aa.shape))[:, :, None]; mt = np.where(wd > .3, 0, 3).ravel()
            else: mt = np.where(hh.ravel() < 10, 0, 3)
            v, f = solids.loft(q); W_ = np.stack([smp(pad(tw[:, b].reshape(a.shape))).ravel() for b in range(tw.shape[1])], 1)
            if sd > 0: fo = ft.near(v, 300); wf = sum(fw[foot[1][fo[1], b]] * fo[3][:, b:b + 1] for b in range(3)); m = ss(205, 150, v[:, 2])[:, None]; W_ = W_ * (1 - m) + wf * m
            W_ = W_ / W_.sum(1, keepdims=True); (H if fine else G).append((v, f, mt)); (WH if fine else WG).append(W_)
    return solids.cat(H), solids.cat(G), np.vstack(WG)
def zipper(P_, a, b, up):
    """Triangles between two ordered loops of point numbers (round an upright axis)."""
    c = P_[a].mean(0); an_ = lambda l: np.arctan2(P_[l][:, 1] - c[1], P_[l][:, 0] - c[0])
    def order(l): l = np.array(l); t = np.unwrap(an_(l)); l = l if t[-1] > t[0] else l[::-1]; l = np.roll(l, -int(np.argmin(np.mod(an_(l), 2 * np.pi)))); return l, np.unwrap(np.mod(an_(l), 2 * np.pi))
    (a, ta), (b, tb) = order(a), order(b); i = j = 0; F_ = []; na, nb = len(a), len(b); ta = np.r_[ta, ta[0] + 2 * np.pi]; tb = np.r_[tb, tb[0] + 2 * np.pi]
    while i < na or j < nb:
        if j == nb or (i < na and ta[i + 1] <= tb[j + 1]): F_.append((a[i], a[(i + 1) % na], b[j % nb])); i += 1
        else: F_.append((a[i % na], b[(j + 1) % nb], b[j])); j += 1
    F_ = np.array(F_); n = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]); return F_ if ((P_[F_[:, 0]] - c) * [1, 1, 0] * n).sum() > 0 else F_[:, ::-1]
ZN = 1499.
def head(old):
    """Game mesh of the remodelled head, cut level at the neck; weights from the old head by the nearest point."""
    H = np.load(N / 'head_raw.npz'); v, f = H['v'], H['f'].astype(int); m, f = clip(f, v[:, 2] - ZN - 7); v = m @ v; ix, f = largest(f, len(v)); v = v[ix]; v = taubin(v, f, 6)
    for l in loops(f): v[np.array(l), 2] = ZN + 7
    from skin import head_mat
    rim = np.zeros(len(v), bool); k, lf = simplify(v, f, NH, nw=.45); lo = v[k]; ov = jaw(warp(old['v'] * 1000, 'body')); of = old['f'].astype(int); of = of[np.isin(old['part'][of], ['Skull', 'Torso']).all(1)]; of = of[ov[of][:, :, 2].min(1) > 1440]; _, i, _, w, _ = Tree(ov, of).near(lo, 300); Wd_ = np.zeros((len(old['v']), len(NAMES))); [np.add.at(Wd_, (np.arange(len(Wd_)), old['j'][:, b].astype(int)), old['w'][:, b]) for b in range(4)]; print('head lo', len(lf)); return lo, lf, sum(Wd_[of[i, b]] * w[:, b:b + 1] for b in range(3)), head_mat(lo)
NKEEP = 200
NP, NSH, NST, NEL, NH, NCL = 1270, 730, 230, 210, 2010, 700
def soft_shoulder(g):
    """The weights between cap, deltoid, upper arm and chest change over a few more rows, so the raised arm has no notch behind the cap and no open fold in the armpit."""
    v = g['v'] * 1000; f = g['f'].astype(int); D = np.zeros((len(v), len(NAMES))); [np.add.at(D, (np.arange(len(v)), g['j'][:, b].astype(int)), g['w'][:, b]) for b in range(4)]
    e = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); A = sp.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v),) * 2).tocsr(); dg = np.maximum(np.asarray(A.sum(1)), 1); a, b = (BIND['p'][NAMES.index(n)] * 1000 for n in ('L_UpperArm', 'L_Forearm')); c = a + .30 * (b - a); arm = np.isin(g['part'], ['Torso', 'L arm'])
    r_ = np.flatnonzero(g['part'] == 'R arm'); k = ss(ARM_L - 125, ARM_L - 70, arm_axis(v[r_])[0])[:, None]; D[r_] = D[r_] * (1 - k) + solids.stump_w(v[r_]) * k
    m = (ss(165, 95, np.linalg.norm(v - c, axis=1)) * arm)[:, None]
    for _ in range(14): D = D + .6 * m * (A @ D / dg - D)
    return four(D)
def main():
    parts = []; hi = {}; old = np.load(W / 'astra/body.npz'); k = np.isin(old['part'], KEEP); keepf = old['f'][k[old['f']].all(1)]; u, kf = np.unique(keepf, return_inverse=True); kf = kf.reshape(-1, 3)
    B = dict(v=[old['v'][u]], n=[old['n'][u]], c=[np.full((len(u), 3), COL[3])], f=[kf], j=[old['j'][u]], w=[old['w'][u]], part=[old['part'][u]]); o = [len(u)]
    for names, kind in ((['L arm', 'R arm', 'Palm', 'Thumb'], 'arm'), (['Torso', 'Skull'], 'body')): m = np.isin(old['part'][u], names); q = old['v'][u][m] * 1000.; B['n'][0][m] = warp_normals(q, old['n'][u][m], kind); B['v'][0][m] = warp(q, kind) / 1000
    m = B['part'][0] == 'Teeth'; B['v'][0][m] = jaw(B['v'][0][m] * 1000) / 1000
    ca = np.load(N / 'calm.npz'); cu, cf_ = np.unique(ca['f'], return_inverse=True); q = B['v'][0] * 1000; t_ = Tree(ca['v'][cu], cf_.reshape(-1, 3)); dc, ic, _, wc, _ = t_.near(q, 14); m = np.isin(B['part'][0], ['Torso', 'L arm']) & (dc < 12) & (q[:, 0] > 0); pc = (ca['v'][cu][cf_.reshape(-1, 3)[ic]] * wc[:, :, None]).sum(1); print('calm places: game points moved', m.sum(), 'at most', dc[m].max().round(2)); q[m] = pc[m]; B['v'][0] = q / 1000; k_ = np.zeros(len(q), bool); k_[m] = True; B['n'][0][k_] = vnormals(np.round(q, 3), kf)[k_]
    # cuts: the neck level (the new head follows), the right arm at the elbow, the old crater of the flank (the new sheet of flesh lies in front of it)
    q = B['v'][0] * 1000; pt = B['part'][0]; c_ = q[kf].mean(1); kf, pn, wn, ri, dn = solids.repatch(q, kf, pt == 'Torso', loops); dw = np.zeros((len(q), len(NAMES))); [np.add.at(dw, (np.arange(len(q)), B['j'][0][:, b].astype(int)), B['w'][0][:, b]) for b in range(4)]; far = ss(5, 45, dn)[:, None]; jn, w4 = four((dw[ri] * wn[:, :, None]).sum(1) * (1 - far) + solids.trunk_w(pn) * far)
    q = np.vstack([q, pn]); pt = np.r_[pt, np.full(len(pn), 'Torso')]; B['v'][0] = q / 1000; B['n'][0] = np.vstack([B['n'][0], 0 * pn + [-1., 0, 0]]); B['c'][0] = np.vstack([B['c'][0], np.tile(COL[3], (len(pn), 1))]); B['j'][0] = np.vstack([B['j'][0], jn]); B['w'][0] = np.vstack([B['w'][0], w4]); B['part'][0] = pt; new_ = np.arange(len(q)) >= len(q) - len(pn); touched = np.zeros(len(q), bool); touched[kf[new_[kf].any(1)]] = True; B['n'][0][touched] = vnormals(q, kf)[touched]
    eo = np.full(len(q), 9.); m = np.flatnonzero(pt == 'Torso'); q0 = q.copy(); q[m], eo[m] = solids.cover(q[m]); ch_ = np.linalg.norm(q - q0, axis=1) > .3; near_ = np.zeros(len(q), bool); near_[kf[ch_[kf].any(1)]] = True; B['n'][0][near_] = vnormals(q, kf)[near_]; print('flank points moved', ch_.sum())
    lv = np.full(len(q), 99.); m = np.isin(pt, ['Torso', 'Skull']); lv[m] = np.minimum(ZN - q[m, 2], (eo[m] - 1) * 60); m = (pt == 'R arm') & (q[:, 0] < -230); lv[m] = arm_cut(q[m]); M_, kf = clip(kf, lv); near_ = np.asarray(abs(M_).argmax(1)).ravel(); q = M_ @ q; Wd_ = np.zeros((len(pt), len(NAMES))); [np.add.at(Wd_, (np.arange(len(Wd_)), B['j'][0][:, b].astype(int)), B['w'][0][:, b]) for b in range(4)]; j_, w_ = four(M_ @ Wd_)
    B['v'][0] = q / 1000; B['n'][0] = unit(M_ @ B['n'][0]); B['j'][0] = j_; B['w'][0] = w_; B['part'][0] = np.where(pt[near_] == 'Skull', 'Torso', pt[near_]); B['c'][0] = B['c'][0][near_]; u = np.arange(len(q)); keepn = dict(part=B['part'][0])
    m = B['part'][0] == 'Torso'; q = B['v'][0][m] * 1000; r = np.hypot(q[:, 0], q[:, 1]); q[:, :2] *= (1 - 3.5 * ss(1036, 1022, q[:, 2]) / np.maximum(r, 1))[:, None]; B['v'][0][m] = q / 1000          # the waist under the band draws in, or it comes through the cloth when he bends
    # triangles for the folds and the torn flesh come from the back of the skull, neck, trunk and soles; face, ears, teeth, eye and fingers are locked
    q = B['v'][0] * 1000; pt = B['part'][0]; lock = np.isin(pt, ['Teeth', 'Eye', 'Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4']) | (q[:, 2] > ZN - 2); ki, nf = simplify(q, kf, len(kf) - NKEEP, nw=.35, sharp=lock.astype('u1')); dd = Tree(q[ki], nf).near(q, 99)[0]; print('kept parts', len(kf), '->', len(nf), 'moved surface mm: p99', np.percentile(dd, 99).round(2), 'max', dd.max().round(2)); kf = nf; u = u[ki]; o[0] = len(u)
    for a in ('v', 'n', 'c', 'j', 'w', 'part'): B[a][0] = B[a][0][ki]
    B['f'][0] = kf
    B['c'][0][B['part'][0] == 'Teeth'] = COL[4]; B['c'][0][B['part'][0] == 'Eye'] = (.8, .8, .75)
    # the head, joined to the neck by a band of triangles
    hv, hf, hw, hm = head(old); kv = B['v'][0] * 1000; la = [l for l in loops(kf) if np.ptp(kv[l][:, 2]) < 1 and abs(kv[l][:, 2].mean() - ZN) < 1]; lb = [l for l in loops(hf) if abs(hv[l][:, 2].mean() - ZN - 7) < 1]; la, lb = max(la, key=len), max(lb, key=len); allv = np.vstack([kv, hv]); zf = zipper(allv, la, np.array(lb) + len(kv), True); n0 = len(kv); print('neck loops', len(la), len(lb), 'band', len(zf)); hj, hw4 = four(hw); hc = COL[hm]
    B['v'][0] = allv / 1000; B['f'][0] = np.vstack([kf, hf + n0, zf]); kf = B['f'][0]; vn_ = vnormals(allv, kf); B['n'][0] = np.vstack([B['n'][0], vn_[n0:]]); B['n'][0][la] = vn_[la]; B['j'][0] = np.vstack([B['j'][0], hj]); B['w'][0] = np.vstack([B['w'][0], hw4]); B['c'][0] = np.vstack([B['c'][0], hc]); B['part'][0] = np.concatenate([B['part'][0].astype('<U15'), np.full(len(hv), 'Skull', '<U15')]); o[0] = len(allv)
    def add(name, lo, Wt, H, sharp=None):
        v, f, m = lo; j, w = four(Wt); B['v'].append(v / 1000); B['n'].append(vnormals(v, f)); B['c'].append(COL[m]); B['f'].append(f + o[0]); B['j'].append(j); B['w'].append(w); B['part'].append(np.broadcast_to(name, len(v)) if isinstance(name, str) else name); o[0] += len(v); hv, hf, hm = H; key = name if isinstance(name, str) else name[0]; key = sharp or key; hi[key] = (hv / 1000, hf, hm); print(f'{key:12s} lo {len(f):5d}  hi {len(hf)}')
    (HG, base, whole) = pants(); H0, G0 = HG; H, G = H0, G0; nm = lambda q: np.where(q[:, 2] > 830, 'Seat', np.where(q[:, 0] > 0, 'L trouser', 'R trouser'))
    add(nm(G[2]), (G[0], G[1], np.full(len(G[0]), 5)), leg_weights(G[2]), (H[0], H[1], np.full(len(H[0]), 5)), 'Trousers'); np.savez(N / 'pants_flat.npz', hi=H[2], lo=G[2])
    th, tl = threads(*base); add(nm(tl[0]), tl, leg_weights(tl[0]), th, 'Threads')
    fk = np.isin(B['part'][0], ['L heel', 'L foot', 'L toes']); ff_ = kf[fk[kf].all(1)]; Wf = np.zeros((n0 + len(hv), len(NAMES))); [np.add.at(Wf, (np.arange(len(Wf)), B['j'][0][:, b].astype(int)), B['w'][0][:, b]) for b in range(4)]; bh, bl, bw = behind(whole, (B['v'][0] * 1000, ff_, Wf)); add('Wounds', bl, bw, bh)
    def flesh(name, n, wt, tags, back=lambda v: v):
        d = np.load(N / (name + '_raw.npz')); ix, f = largest(d['f'], len(d['v']), 400); v = d['v'][ix]; m = d['mat'][ix]; vh = taubin(v, f, 2); ix, fl_ = largest(d['lf'], len(d['lv']), 400); lo, lf = reduce(taubin(d['lv'][ix], fl_, 3), fl_, n, topo=True, planar=.001); dd, i, _, w, _ = Tree(v, f).near(lo); ml_ = m[f[i, w.argmax(1)]]; return (back(vh), f, m), (back(lo), lf, ml_)
    h, l = flesh('shin', NSH, None, None, lambda v: warp(v, 'knee')); z = l[0][:, 2]; w = leg_weights(np.c_[np.full(len(z), -88.), l[0][:, 1], z]); foot = 1 - ss(62, 118, z); w *= (1 - foot)[:, None]; w[:, NAMES.index('R_Foot')] += foot; add(np.where(z > 440, 'Knee', np.where(z < 140, 'Ankle', 'Shreds')), l, w, h, 'ShinFlesh')
    h, l = flesh('stump', NST, None, None, lambda v: warp(solids.bind_arm(v), 'arm')); add('Stump', l, solids.stump_w(l[0]), h)
    cl_h, cl_l = (H[0], H[1]), (G[0], G[1]); T0 = np.zeros(1); dy = dict(hi=solids.rope_path(T0, cl_h)[0, 1] + 118, lo=solids.rope_path(T0, cl_l)[0, 1] + 118); print('knot moved by', dy); solids.ALL['Rope'] = lambda: solids.rope(cl_h, cl_l)
    ty = lambda k, m, t='hi': (warp(m[0], 'body') + ([0, dy[t], 0] if k == 'Knot' else 0) if k == 'Knot' else m[0], m[1], m[2])
    for name, key in (('Shins', 'Shins'), ('Stump splinters', 'Splinters'), ('Ribs', 'Ribs'), ('Flank', 'Flank'), ('Rope', 'Rope'), ('Knot', 'Knot'), ('Band', 'Band')): d = solids.ALL[key](); add(name, ty(key, d['lo'], 'lo'), d['w'](d['lo'][0]), ty(key, d['hi']))
    g = {a: (np.vstack(b) if a != 'part' else np.concatenate([np.asarray(x, dtype='<U15') for x in b])) for a, b in B.items()}; print('BODY', len(g['f']), 'triangles', len(g['v']), 'points; kept', len(kf)); g['j'], g['w'] = soft_shoulder(g); assert abs(g['w'].sum(1) - 1).max() < 1e-6; np.savez(W / 'body.npz', **g); np.savez(W / 'body_base.npz', **g)
    c = np.load(W / 'astra/club.npz'); k = np.isin(c['part'], ['Club', 'Loose digits']); f = c['f'][k[c['f']].all(1)].astype(int); vv = c['v'] * 1000
    # the closed skin over the broken end goes; the edge ends under the new flesh
    cutl = lambda p: p[:, 1] + 214 + .30 * p[:, 2] - .16 * p[:, 0] - 11 * noise(p, 1 / 26, 420, 2) - 5 * noise(p, 1 / 9, 421, 2); m, cf = clip(f, cutl(vv)); cv = m @ vv; cn = unit(m @ c['n']); pr = np.where(cv[:, 1] < -150, 'Club', c['part'][Tree(vv, f).near(cv)[1] * 0 + f[Tree(vv, f).near(cv)[1], 0]]); rim = [np.array(l) for l in loops(cf) if cv[l][:, 1].max() < -170]; print('club cut', len(f), '->', len(cf), 'rims', [len(l) for l in rim])
    cv = solids.club_warp(cv); cf = cf[:, ::-1]; ki, cf = simplify(cv, cf, NCL, nw=.4); cv = cv[ki]; pr = pr[ki]; cn = vnormals(cv, cf)
    C_ = dict(v=[cv / 1000], n=[cn], c=[np.full((len(cv), 3), COL[3])], f=[cf], part=[pr]); n = len(cv)
    ck = c['f'][(c['part'] == 'Club')[c['f']].any(1) & np.isin(c['part'], ['Club', 'Loose digits'])[c['f']].all(1)].astype(int); M1, h1 = loop(ck, len(vv)); M2, h2 = loop(h1, M1.shape[0]); M3, h3 = loop(h2, M2.shape[0]); hv = M3 @ (M2 @ (M1 @ vv)); L1, q1_ = loop(ck, len(vv), False); L2_, q2_ = loop(q1_, L1.shape[0], False); L3, _ = loop(q2_, L2_.shape[0], False); fl = L3 @ (L2_ @ (L1 @ vv)); k_ = ss(20, -40, hv[:, 1])[:, None]; hv = hv * k_ + fl * (1 - k_); hm, h3 = clip(h3, cutl(hv)); hv = hm @ hv; hn = vnormals(hv, h3); eg = cutl(hv); ve = noise(hv, (1 / 22, 1 / 40, 1 / 22), 430, 2)
    hv += hn * (1.0 * bell(ve, 0, .04) * ss(5, 25, eg) + 1.4 * bell(eg, 3, 3.5) * (.6 + noise(hv, 1 / 6, 431, 2)) + .3 * noise(hv, 1 / 3, 432, 2) - .7 * bell(np.abs(noise(hv, 1 / 12, 433, 2)), 0, .03) * ss(0, .4, noise(hv, 1 / 40, 434, 2)))[:, None]; hi['ElbowSkin'] = (solids.club_warp(hv) / 1000, h3[:, ::-1], np.where(eg < 2.5, 0, 3))
    lf_ = c['f'][(c['part'] == 'Loose digits')[c['f']].any(1)].astype(int); u_, lf_ = np.unique(lf_, return_inverse=True); lh = loose_hand(vv[u_], c['n'][u_], lf_.reshape(-1, 3)); hi['LooseHand'] = (solids.club_warp(lh[0]) / 1000, lh[1][:, ::-1], lh[2])
    h, l = flesh('elbow', NEL, None, None); e = solids.elbow_bones()
    tw = lambda m: (solids.club_warp(m[0]), m[1][:, ::-1], m[2]); l = tw(l); h = tw(h); e = {k: tw(m) for k, m in e.items() if k != 'w'}
    for name, lo, H_ in (('Elbow', l, h), ('Elbow splinters', e['lo'], e['hi'])): C_['v'].append(lo[0] / 1000); C_['n'].append(vnormals(lo[0], lo[1])); C_['c'].append(COL[lo[2]]); C_['f'].append(lo[1] + n); C_['part'].append(np.broadcast_to(name, len(lo[0]))); n += len(lo[0]); hi[name] = (H_[0] / 1000, H_[1], H_[2]); print(f'{name:12s} lo {len(lo[1]):5d}')
    g = {a: (np.vstack(b) if a != 'part' else np.concatenate([np.asarray(x, dtype='<U15') for x in b])) for a, b in C_.items()}; g['j'] = np.zeros((n, 4), int); g['w'] = np.zeros((n, 4)); print('CLUB', len(g['f'])); np.savez(W / 'club.npz', **g)
    np.savez(N / 'hi.npz', **{f'{k}|{x}': y for k, t in hi.items() for x, y in zip('vfm', t)})
main()
