"""Step 1c: mantle, twisted neck roll, winged collar, belt with ruby medallion, shoes and legs: detailed surfaces. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
top = take('g_top', ['Top'])['Top']; skirt = take('g_skirt', ['Skirt'])['Skirt']; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); BT = BVHTree.FromPolygons(coords(top).tolist(), [p.vertices[:] for p in top.data.polygons]); BS = BVHTree.FromPolygons(coords(skirt).tolist(), [p.vertices[:] for p in skirt.data.polygons])
def cr(keys, x): 
    k = np.array(keys, float); return np.interp(x, k[:, 0], k[:, 1])
def smooth_ring(y, k): F = np.fft.rfft(y); F[k:] = 0; return np.fft.irfft(F, len(y))
# ------------------------------------------------ mantle: gold yoke, wide upturned shoulders, a point down the back
S, T = 240, 34; a = np.linspace(0, 2 * math.pi, S, endpoint=False); d = np.abs((np.degrees(a) + 180) % 360 - 180)            # 0 front, 90 side, 180 back
sgn = np.where(np.sin(a) >= 0, 1, -1); keyx = [0, 25, 50, 70, 84, 96, 112, 135, 155, 172, 180]
ox = cr(list(zip(keyx, [0, .100, .200, .270, .305, .305, .262, .178, .092, .022, 0])), d) * sgn; oy = cr(list(zip(keyx, [-.176, -.170, -.134, -.075, -.020, .040, .110, .158, .176, .184, .186])), d)
oz = cr(list(zip(keyx, [1.400, 1.412, 1.446, 1.500, 1.545, 1.547, 1.500, 1.440, 1.404, 1.362, 1.350])), d)
P0 = np.c_[ox, oy, oz]; w_ = np.array([1, 4, 7, 4, 1.]) / 17; cusp = d > 168; Q = P0.copy()
for _ in range(5): Q = sum(w_[j] * np.roll(Q, j - 2, 0) for j in range(5)); Q[cusp] = P0[cusp] * .4 + Q[cusp] * .6
P0 = Q; N0 = np.c_[.088 * np.sin(a), .012 - .090 * np.cos(a), 1.575 + .030 * (1 - np.cos(a)) / 2 + .0 * a]; rows = []
for t in np.linspace(0, 1, T):
    sag = np.interp(d, [0, 60, 90, 120, 180], [.012, .042, .062, .040, .010]); p = N0 + (P0 - N0) * t; p[:, 2] -= sag * 4 * t * (1 - t) * (1 + .35 * (t - .5)); bow = np.interp(d, [0, 50, 180], [.035, .0, .012]) * 4 * t * (1 - t); p += np.c_[np.sin(a), -np.cos(a), 0 * a] * bow[:, None]; rows.append(p)
G = np.array(rows)
from mathutils.kdtree import KDTree
ec_ = {}
for p in top.data.polygons:
    for e in p.edge_keys: ec_[e] = ec_.get(e, 0) + 1
tv_ = coords(top); nk = sorted({i for e, c_ in ec_.items() if c_ == 1 for i in e if tv_[i, 2] > 1.45 and abs(tv_[i, 0]) < .25}); NK = KDTree(len(nk)); [NK.insert(tv_[i], n_) for n_, i in enumerate(nk)]; NK.balance()      # the open neck edge has no useful outside
for it in range(6):                                        # rests on the robe, never inside it
    for i in range(T):
        for j in range(S):
            h = BV.find_nearest(Vector(G[i, j]), .08)       # the body under the robe closes the neck
            if h[0] is not None and h[0].z > 1.44:
                q = (Vector(G[i, j]) - h[0]).dot(h[1])
                if q < .024: G[i, j] += np.array(h[1]) * (.024 - q)
            h = BT.find_nearest(Vector(G[i, j]), .06)
            if h[0] is not None and NK.find(h[0])[2] > .022:
                q = (Vector(G[i, j]) - h[0]).dot(h[1])
                if q < .013: G[i, j] += np.array(h[1]) * (.013 - q)
    if it < 5: G[1:-1] = (np.roll(G, 1, 1) + np.roll(G, -1, 1) + 2 * G)[1:-1] / 8 + (G[:-2] + G[2:]) / 4
n = np.cross(np.roll(G, -1, 1) - np.roll(G, 1, 1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign(n[T // 2, 0] @ np.array([0, -1, .3]))
np.save(P / 'work/mantle_grid.npy', G); dent = .0007 * noise(G[..., 0] * 34, G[..., 1] * 34 + G[..., 2] * 25, 3, 9, 1, 2.6); th = .003
rim = np.linspace(0, 1, T)[:, None]; up = G + n * (th + dent + .0022 * ss(.90, .93, rim) + .0016 * np.exp(-((d - 180) / 2.2) ** 2) * (rim < .9)[...] )[..., None]; dn = G - n * th
v, f = grid(np.concatenate([up, dn[::-1]])); m_ = fix(obj('Mantle', v, f, 'gold')); tube('Mantle_rim', G[-1], .0072, 'gold', up=(0, 0, 1), S=14, closed=True)
# ------------------------------------------------ twisted neck roll
S = 260; a = np.linspace(0, 2 * math.pi, S, endpoint=False); c = np.c_[.103 * np.sin(a), .016 - .104 * np.cos(a), 1.590 + .032 * (1 - np.cos(a)) / 2]; K = 28; th_ = np.linspace(0, 2 * math.pi, K, endpoint=False); rows = []
for i in range(S):
    r_ = np.array([math.sin(a[i]), -math.cos(a[i]), 0]); ph = 4 * a[i]; pr = .0185 * (1 + .30 * np.abs(np.cos(th_ - ph)) ** 1.4 - .16); rows.append(c[i] + np.outer(np.cos(th_) * pr, r_) + np.outer(np.sin(th_) * pr, (0, 0, 1)))
v, f = grid(np.array(rows), close_v=True); o = fix(obj('Roll', v, f, 'gold'))
# ------------------------------------------------ winged collar
C, R = 121, 26; u = np.linspace(-1, 1, C); au = np.abs(u); sg = np.sign(u); ut = .70; TIP = np.array([.236, .090, 1.872]); DIP = np.array([0, .172, 1.690]); FR = np.array([.080, -.066, 1.600])
ang = math.pi - np.radians(140) * u; base = np.c_[.098 * np.sin(ang), .016 - .098 * np.cos(ang), 1.590 + .032 * (1 - np.cos(ang)) / 2 + .004]; E = np.zeros((C, 3))
for i in range(C):
    if au[i] <= ut: x = au[i] / ut; E[i] = [TIP[0] * x ** .92, DIP[1] + (TIP[1] - DIP[1]) * x ** 1.7, DIP[2] + (TIP[2] - DIP[2]) * x ** 2.15]
    else:
        x = (au[i] - ut) / (1 - ut); A, B, B2, D_ = TIP, np.array([.150, .062, 1.775]), np.array([.108, -.014, 1.735]), FR; E[i] = A * (1 - x) ** 3 + 3 * B * x * (1 - x) ** 2 + 3 * B2 * x * x * (1 - x) + D_ * x ** 3
    E[i, 0] *= sg[i]
rows = []
for q in np.linspace(0, 1, R):
    ctl = base * .72 + E * .28; ctl[:, 2] = base[:, 2] * .42 + E[:, 2] * .58; p = base * (1 - q) ** 2 + 2 * ctl * q * (1 - q) + E * q ** 2; rows.append(p)
G = np.array(rows); G[:, 0] = G[:, 0]; np.save(P / 'work/collar_grid.npy', G); n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; n *= np.sign(n[8, C // 2, 1])
for _ in range(4): n[:, 1:-1] = (n[:, :-2] + 2 * n[:, 1:-1] + n[:, 2:]) / 4
n /= np.linalg.norm(n, axis=2)[..., None]; fold = .0022 * noise(np.arctan2(G[..., 0], G[..., 1]) * 4, G[..., 2] * 5, 6, 5, .8, 2.2) * ss(.9, .5, np.linspace(0, 1, R))[:, None]; G = G + n * fold[..., None]
full = np.concatenate([G + n * .0022, (G - n * .0022)[::-1]]); v, f = grid(full, close_u=False, close_v=True); fix(obj('Collar', v, f, 'cape')); tube('Collar_rim', G[-1], .0062, 'gold', up=(0, 0, 1), S=14)
# ------------------------------------------------ belt and medallion
WZ = 1.083; S = 200; a = np.linspace(0, 2 * math.pi, S, endpoint=False); r = np.zeros(S)
for i, t in enumerate(a):
    d_ = Vector((math.sin(t), -math.cos(t), 0))
    for B, zs in ((BT, (WZ - .01, WZ + .02, WZ + .038)), (BS, (WZ - .036, WZ - .02))):
        for z in zs: h = B.ray_cast(Vector((0, 0, z)) + d_ * .32, -d_); r[i] = max(r[i], .32 - h[3]) if h[0] else r[i]
r = np.maximum(smooth_ring(r, 9), r - .002); r = smooth_ring(r, 14) + .0035; np.save(P / 'work/belt_r.npy', r); prof = [(-.0405, -.004), (-.0430, .004), (-.0400, .0105), (-.0350, .0120), (-.0300, .0105), (-.0275, .0060), (-.0255, .0050), (0, .0058), (.0255, .0050), (.0275, .0060), (.0300, .0105), (.0350, .0120), (.0400, .0105), (.0430, .004), (.0405, -.004)]
pr = spline(np.array([(z, o_, 0) for z, o_ in prof]), 80); rows = [np.c_[np.sin(a) * (r + o_), -np.cos(a) * (r + o_), np.full(S, WZ + z + .0) + .004 * np.cos(a)] for z, o_, _ in pr]; v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'gold'))
y0 = -(r[0] + .012); c = np.array([0, y0 - .006, WZ + .002]); X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.]); b = np.linspace(0, 2 * math.pi, 72, endpoint=False)
def disc(name, prof, m, seg=72, phase=0, smooth=True, cap1=True):
    b = np.linspace(0, 2 * math.pi, seg, endpoint=False) + phase; rows = np.array([c + np.outer(np.cos(b) * rr, X) + np.outer(np.sin(b) * rr, Z) + np.array([0, -yy, 0]) for rr, yy in prof]); v, f = grid(rows, cap1=cap1); return fix(obj(name, v, f, m, smooth))
p = np.linspace(-.6, math.pi + .3, 26); disc('Medal', [(.052 + .0095 * math.cos(q), .004 + .0095 * math.sin(q)) for q in p] + [(.040, .003), (.034, .0035), (.030, .004)], 'gold', cap1=False)
disc('Gem', [(.0345, .001), (.0350, .006), (.0275, .0145), (.0160, .0185)], 'ruby', 10, .3, False)
# ------------------------------------------------ shoes, stockings
for s, k in (('.L', 1), ('.R', -1)):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; hip = J['upperleg01' + s][0]; name = 'Shoe' + s; yaw = math.atan2(k * .16, 1.0); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); U = np.linspace(0, 2 * math.pi, 64, endpoint=False); rows = []
    for z in np.linspace(.24, .115, 24):
        t = (kn[2] - z) / (kn[2] - an[2]); q = kn + (an - kn) * t; q = np.array([q[0], q[1] + .012, z]); w = np.interp(z, [.11, .15, .20, .24], [.050, .049, .053, .058]); f_ = .0030 * np.sin(2 * math.pi * z / .034 + .9 * np.cos(U)) * ss(.24, .20, z); rows.append(q + np.outer(np.cos(U) * (w + f_), sd) + np.outer(np.sin(U) * (w * 1.13 + f_), fw))
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_s', v, f, 'leather')); L = .195; heel = -.080; secs = []
    for x in np.linspace(0, 1, 40):
        y = heel + (L - heel + .02) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.016, .034, .044, .046, .046, .052, .050, .039, .021, .004]); tp = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .118, .148, .152, .122, .094, .078, .070, .058, .042, .027]); bt = .020
        ca, sa = np.cos(U), np.sin(U); px = np.sign(ca) * np.abs(ca) ** .72 * hw; h = (tp - bt) / 2; pz = bt + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h; cz = .0022 * np.exp(-((x - .60) / .10) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .010 * math.sin(math.pi * x) * k, sd) + np.outer(np.full(64, y), fw) + np.outer(pz + cz, Z))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_f', v, f, 'leather')); o = join([shaft, foot], name); apply(o, 'REMESH', mode='VOXEL', voxel_size=.0038); apply(o, 'SMOOTH', factor=.5, iterations=6)
    for q in o.data.polygons: q.use_smooth = True
    loop = []
    for x in np.linspace(0, 1, 44): y = heel + .001 + (L - heel + .020) * x; hw = .90 * np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.016, .033, .045, .044, .047, .056, .054, .043, .025, .006]); loop.append((y, hw, -.010 * math.sin(math.pi * x) * k))
    lp2 = [(q[1] + q[2], q[0]) for q in loop] + [(-q[1] + q[2], q[0]) for q in loop[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + x_ * sd + y_ * fw for x_, y_ in lp2]); ce = lp.mean(0); rows = np.array([ce + (lp - ce) * .975 + [0, 0, 0], lp + [0, 0, .003], lp + [0, 0, .018], ce + (lp - ce) * .975 + [0, 0, .021]]); nn = len(lp); v = rows.reshape(-1, 3); f = [(i * nn + j, i * nn + (j + 1) % nn, (i + 1) * nn + (j + 1) % nn, (i + 1) * nn + j) for i in range(3) for j in range(nn)] + [tuple(range(nn))[::-1], tuple(3 * nn + j for j in range(nn))]; fix(obj(name + '_sole', v, f, 'sole'))
    rows = []
    for t in np.linspace(.32, 1, 20):
        if t < .5: q = hip + (kn - hip) * t * 2; w = .088 - .030 * t * 2
        else: q = kn + (an - kn) * (t - .5) * 2 * .72; w = .058 - .006 * (t - .5) * 2
        rows.append(q + [0, .008, 0] + np.outer(np.cos(U[::2]) * w, (1, 0, 0)) + np.outer(-np.sin(U[::2]) * w * 1.1, (0, 1, 0)))
    v, f = grid(np.array(rows)); fix(obj('Leg' + s, v, f, 'cloth'))
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); save('parts', [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('Body', 'Top', 'Skirt')])
