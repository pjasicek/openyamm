"""Step 1e: shirt front, cuffs, red neck bands and brooch, flared collar, belt with horned buckle, front band clasps, boots and legs: detailed surfaces.
Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
top = take('g_top', ['Top'])['Top']; skirt = take('g_skirt', ['Skirt'])['Skirt']; bvh = lambda o: BVHTree.FromPolygons(coords(o).tolist(), [p.vertices[:] for p in o.data.polygons]); BT, BS = bvh(top), bvh(skirt); NK = J['neck01'][0]; NZ = NK[2]; WZ = .917
def smooth_ring(y, k): F = np.fft.rfft(y); F[k:] = 0; return np.fft.irfft(F, len(y))
def front(B, x, z, y0=-.45):                               # first surface seen from the front
    h = B.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)), .8); return None if h[0] is None else h[0].y
def voxel(o, size, it=4): apply(o, 'REMESH', mode='VOXEL', voxel_size=size); apply(o, 'SMOOTH', factor=.5, iterations=it); [setattr(q, 'use_smooth', True) for q in o.data.polygons]; return o
def shell(name, G, th, m, out):                            # a thin two-sided sheet from a grid (rows, columns, 3)
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; n *= np.sign((n * out).sum(2).mean()); v, f = grid(np.concatenate([G + n * th, (G - n * th)[::-1]]), close_u=False, close_v=True); return fix(obj(name, v, f, m))
# ------------------------------------------------ shirt: from the neck down behind the V of the coat, a small seam in its middle
R, C = 40, 60; X_ = np.linspace(-.080, .080, C); rows = []
for i, t in enumerate(np.linspace(0, 1, R)):
    r_ = []
    for x in X_:
        z = (NZ - .040 + .030 * (abs(x) / .080) ** 1.8) * (1 - t) + 1.235 * t; y = front(BV, x, z); r_.append((x, y if y is not None else -.03, z))
    rows.append(r_)
G = np.array(rows); y = G[..., 1]
for _ in range(14): q = np.pad(y, 1, mode='edge'); y = np.minimum(y, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
tt = np.linspace(0, 1, R)[:, None]; G[..., 1] = y - .0050 - .0012 * np.cos(X_ * 150 + 2 * tt * 3) * ss(0, .3, tt) - .0035 * ss(.10, 0, tt); v, f = grid(G, close_u=False); o = fix(obj('Shirt', v, f, 'shirt'))
if np.mean([p.normal.y for p in o.data.polygons]) > 0: o.data.flip_normals()
tube('Shirt_rim', G[0][3:-3] + [0, .0005, 0], .0038, 'shirt', up=(0, 0, 1), S=12)
# ------------------------------------------------ white cuffs, turned back a little, wider than the wrist
for s, k in (('.L', 1), ('.R', -1)):
    E, W_ = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (W_ - E) / np.linalg.norm(W_ - E); L = np.linalg.norm(W_ - E); up = np.array([0, 1., 0]); up -= d * (up @ d); up /= np.linalg.norm(up); sd = np.cross(d, up); a = np.linspace(0, 2 * math.pi, 64, endpoint=False); rows = []
    for z_, r_ in ((.785, .0360), (.845, .0370), (.905, .0380), (.965, .0395), (1.015, .0410), (1.05, .0418), (1.065, .0420), (1.067, .0410), (1.055, .0388), (1.02, .0368), (.98, .0358), (.94, .0352)):
        c = E + d * L * z_; w = r_ + .0016 * np.cos(5 * a + k) * ss(.8, 1, z_); rows.append(c + np.outer(np.cos(a) * w * 1.10, up) + np.outer(np.sin(a) * w * .96, sd))
    v, f = grid(np.array(rows)); fix(obj('Cuff' + s, v, f, 'shirt'))
# ------------------------------------------------ flared collar: a fan round the back and sides of the neck, its tips stand out sideways
C, R = 121, 26; u = np.linspace(-1, 1, C); au = np.abs(u); sg = np.sign(u); ut = .74; TIP = np.array([.160, .012, 1.512]); BACK = np.array([0, .112, 1.500]); FR = np.array([.064, -.050, NZ - .034])
ang = np.pi - np.radians(138) * u; base = np.c_[.074 * np.sin(ang), .012 - .070 * np.cos(ang), NZ - .014 - .024 * (1 + np.cos(ang)) / 2]; E = np.zeros((C, 3))
for i in range(C):
    if au[i] <= ut: x = au[i] / ut; E[i] = [TIP[0] * x ** .95, BACK[1] + (TIP[1] - BACK[1]) * x ** 1.9, BACK[2] + (TIP[2] - BACK[2]) * x ** 2.2 + .003 * math.sin(9 * x * sg[i])]
    else: x = (au[i] - ut) / (1 - ut); B1, B2 = np.array([.122, -.012, 1.462]), np.array([.088, -.040, 1.425]); E[i] = TIP * (1 - x) ** 3 + 3 * B1 * x * (1 - x) ** 2 + 3 * B2 * x * x * (1 - x) + FR * x ** 3
    E[i, 0] *= sg[i]
rows = []
for q in np.linspace(0, 1, R): ctl = base * .62 + E * .38; ctl[:, 2] = base[:, 2] * .45 + E[:, 2] * .55; rows.append(base * (1 - q) ** 2 + 2 * ctl * q * (1 - q) + E * q ** 2)
G = np.array(rows); np.save(P / 'work/collar_grid.npy', G); out = G - [0, .0, 0]; out[..., 2] = 0; shell('Collar', G, .0022, 'cape', out); c_ = G[-1]; tube('Collar_rim', c_, .0050, 'gold', up=(0, 0, 1), S=14)
# ------------------------------------------------ the cape's red bands run over the coat from the collar to the brooch
BR = np.array([0, 0, 1.326]); BSH = bvh(bpy.data.objects['Shirt']); BR[1] = min(y_ - dz * math.tan(math.radians(14)) for a_ in np.linspace(0, 2 * math.pi, 32) for r_ in (.036, .02) for dz in [math.sin(a_) * r_] for B in (BT, BSH) for y_ in [front(B, math.cos(a_) * r_, BR[2] + dz)] if y_ is not None) - .009      # the brooch lies on the edges of the V
for s, k in (('.L', 1), ('.R', -1)):
    P_ = spline(np.array([[k * .112, .078, NZ - .040], [k * .102, .026, NZ - .036], [k * .083, -.022, NZ - .036], [k * .059, -.064, NZ - .052], [k * .032, -.100, 1.352], [k * .010, BR[1] + .012, BR[2] + .008]]), 40); w0 = np.interp(np.linspace(0, 1, 40), [0, .25, .7, 1], [.040, .0290, .0165, .0110]); rows = []
    def run(m, n, f): return f([np.roll(np.pad(m, ((n, n),) + ((0, 0),) * (m.ndim - 1), mode='edge'), j, 0)[n:-n] for j in range(-n, n + 1)], axis=0)
    N_ = np.zeros((40, 3))
    for i in range(40):
        for B in (BT, BSH, BV): h = B.find_nearest(Vector(P_[i]), .08); N_[i] += np.array(h[1]) if h[0] is not None else 0
    N_ = run(N_, 9, np.mean); N_ /= np.linalg.norm(N_, axis=1)[:, None]
    for _ in range(3):                                     # laid on whatever is under it, in one smooth line
        need = np.zeros(40); T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
        for i in range(40):
            sd = np.cross(T_[i], N_[i]); sd /= np.linalg.norm(sd)
            for e in (-.9, -.45, 0, .45, .9):
                p = P_[i] + sd * w0[i] * e
                for B, off in ((BT, .0085), (BSH, .0060)): h = B.ray_cast(Vector(p + N_[i] * .08), Vector(-N_[i]), .14); need[i] = max(need[i], off * (.72 if i < 12 and B is BT else 1) + .08 - h[3]) if h[0] is not None else need[i]
        P_ = P_ + N_ * run(run(need, 3, np.max), 3, np.mean)[:, None]
    T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
    M_ = 15; ed_ = np.linspace(-1, 1, M_); H_ = np.full((40, M_), np.nan); O_ = []      # a flat band: every point of its width lies on what is under it, both edges tucked in
    for i in range(40):
        o_ = N_[i] - T_[i] * (N_[i] @ T_[i]); o_ /= np.linalg.norm(o_); sd = np.cross(T_[i], o_); O_.append((o_, sd))
        for m_, e in enumerate(ed_):
            p = P_[i] + sd * w0[i] * e
            for B, off in ((BT, .0032), (BSH, .0032)): h = B.ray_cast(Vector(p + o_ * .06), Vector(-o_), .12); H_[i, m_] = np.nanmax([H_[i, m_], .06 - h[3] + off]) if h[0] is not None else H_[i, m_]
    for i in range(40): g_ = np.isfinite(H_[i]); H_[i] = np.interp(ed_, ed_[g_], H_[i][g_]) if g_.any() else np.nan
    g_ = np.isfinite(H_[:, 0]); H_ = np.array([np.interp(np.arange(40), np.flatnonzero(g_), H_[g_, m_]) for m_ in range(M_)]).T
    for _ in range(4): q = np.pad(H_, 1, mode='edge'); H_ = np.maximum(H_, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
    for i in range(40): o_, sd = O_[i]; up_ = P_[i] + np.outer(ed_ * w0[i], sd) + np.outer(H_[i] + .0022 * (1 - ed_ ** 6) + .0008 * np.cos(ed_ * 5) * (1 - ed_ ** 2) - .0030 * (np.abs(ed_) == 1), o_); lo_ = P_[i] + np.outer(ed_[::-1] * w0[i] * .96, sd) + np.outer(H_[i][::-1] - .0085, o_); rows.append(np.vstack([up_, lo_]))
    v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Band' + s, v, f, 'cape'))
# ------------------------------------------------ round openwork brooch
c = BR + [0, -.006, 0]; X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.]); tilt = Matrix.Rotation(math.radians(-14), 3, 'X'); PC = []
def ringt(R0, r0, y, n=60, m=10): b = np.linspace(0, 2 * math.pi, n, endpoint=False); return tube('q', np.c_[np.cos(b) * R0, np.full(n, y), np.sin(b) * R0], r0, 'gold', up=(0, 1, 0), S=m, closed=True)
PC += [ringt(.0315, .0046, 0), ringt(.0120, .0034, -.0030, 40)]
for i in range(6): b = i * math.pi / 3 + math.pi / 6; p0, p1 = np.array([math.cos(b) * .012, -.003, math.sin(b) * .012]), np.array([math.cos(b) * .031, -.001, math.sin(b) * .031]); PC.append(tube('q', np.array([p0 + (p1 - p0) * t for t in np.linspace(0, 1, 6)]), .0030, 'gold', up=(0, 1, .01), S=8)); b2 = b + math.pi / 6; PC.append(ringt(.0060, .0022, -.001, 20, 8)); setco(PC[-1], coords(PC[-1]) + [math.cos(b2) * .0215, 0, math.sin(b2) * .0215])
v, f = grid(np.array([np.outer(np.cos(a_ := np.linspace(0, 2 * math.pi, 24, endpoint=False)) * rr, X) + np.outer(np.sin(a_) * rr, Z) + [0, -yy, 0] for rr, yy in ((.0090, 0), (.0088, .004), (.0060, .0075), (.0025, .0090))]), cap0=True, cap1=True); PC.append(fix(obj('q', v, f, 'gold')))
v, f = grid(np.array([np.outer(np.cos(a_) * rr, X) + np.outer(np.sin(a_) * rr, Z) + [0, -yy, 0] for rr, yy in ((.0300, -.0035), (.0300, -.0015), (.0010, -.0010))]), cap0=True, cap1=True); back = fix(obj('Brooch_back', v, f, 'golddark')); o = join(PC, 'Brooch')
for q in (o, back): setco(q, coords(q) @ np.array(tilt).T + c)
# ------------------------------------------------ belt with zigzag relief, horned buckle
S = 240; a = np.linspace(0, 2 * math.pi, S, endpoint=False); r = np.zeros(S)
for i, t in enumerate(a):
    d_ = Vector((math.sin(t), -math.cos(t), 0))
    for B, zs in ((BT, (WZ + .012, WZ + .03, WZ + .042)), (BS, (WZ - .042, WZ - .03, WZ - .01, WZ + .005))):
        for z in zs: h = B.ray_cast(Vector((0, 0, z)) + d_ * .32, -d_); r[i] = max(r[i], .32 - h[3]) if h[0] else r[i]
r = np.maximum(smooth_ring(r, 7), r - .003); r = smooth_ring(r, 11) + .0035; np.save(P / 'work/belt_r.npy', r); H = .036; prof = [(-H + .002, -.004), (-H, .003), (-H + .002, .0085), (-H + .006, .0095), (-H + .010, .0070), (-H + .012, .0045), (0, .0052), (H - .012, .0045), (H - .010, .0070), (H - .006, .0095), (H - .002, .0085), (H, .003), (H - .002, -.004)]
pr = spline(np.array([(z, o_, 0) for z, o_ in prof]), 90); rows = []
for z, o_, _ in pr: zig = np.abs(np.mod(a / (2 * math.pi) * 15, 1) * 2 - 1) * .038 - .019; rel = .0030 * np.exp(-((z - zig) / .0042) ** 2) * (abs(z) < H - .012); rr = r + o_ + rel; rows.append(np.c_[np.sin(a) * rr, -np.cos(a) * rr, WZ + z + .003 * np.cos(a)])
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'gold')); y0 = -(r[0] + .008); ce = np.array([0, y0, WZ + .002]); PC = []
def ball(c, rx, ry, rz, n=20): v, f = grid(np.array([np.array(c) + np.c_[np.cos(b) * math.sin(t) * rx, np.full(28, -math.cos(t) * ry), np.sin(b) * math.sin(t) * rz] for t in np.linspace(.04, math.pi - .04, n) for b in [np.linspace(0, 2 * math.pi, 28, endpoint=False)]]), cap0=True, cap1=True); return fix(obj('q', v, f, 'gold'))
PC += [ball(ce + [0, -.004, .004], .036, .024, .034), ball(ce + [0, -.004, -.030], .022, .017, .026), ball(ce + [0, -.002, -.052], .010, .011, .014)]
for k in (1, -1):
    PC += [ball(ce + [k * .015, -.023, .010], .0085, .008, .0080), ball(ce + [k * .029, -.008, -.012], .015, .014, .015)]; W3 = spline(ce + np.array([[k * .020, -.006, .012], [k * .046, -.004, .010], [k * .066, .004, .020], [k * .074, .008, .040], [k * .066, .006, .058]]), 24); PC.append(tube('q', W3, np.interp(np.linspace(0, 1, 24), [0, .4, .8, 1], [.016, .0135, .0065, .0012]), 'gold', up=(0, -1, 0), S=14)); W3 = spline(ce + np.array([[k * .030, -.004, .000], [k * .058, .000, -.006], [k * .084, .010, -.002]]), 16); PC.append(tube('q', W3, np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.013, .009, .002]), 'gold', up=(0, -1, 0), S=12))
bk = join(PC, 'Buckle'); voxel(bk, .0022, 3); v = coords(bk); q = v - ce
for k in (1, -1): d2 = (q[:, 0] - k * .0125) ** 2 + (q[:, 2] + .012) ** 2; v[:, 1] += .0050 * np.exp(-d2 / .0052 ** 2) * (q[:, 1] < 0)      # two dark hollows under the bosses, like the sprite's
setco(bk, v)
# ------------------------------------------------ ring clasps on his right edge of the front band; the band itself is raised in high.py
HB = .024; zs = [1.215, 1.105, 1.000, .770, .655, .540, .425]; PC = []; CL = []
for z in zs:
    x = -HB - .008; B = BT if z > WZ else BS; y = front(B, x, z); y2 = front(B, x, z - .01); nrm = np.array([0, -1., (y2 - y) / .01 * -1]); nrm /= np.linalg.norm(nrm); u2 = np.cross(nrm, [1, 0, 0]); cc = np.array([x, y, z]) + nrm * .0025; b = np.linspace(0, 2 * math.pi, 36, endpoint=False); PC.append(tube('q', cc + np.outer(np.cos(b) * .0135, X) + np.outer(np.sin(b) * .0135, u2), .0046, 'gold', up=tuple(nrm), S=10, closed=True)); CL.append(cc)
join(PC, 'Clasps'); np.save(P / 'work/clasps.npy', np.array(CL))
# ------------------------------------------------ boots to the knee and the legs
for s, k in (('.L', 1), ('.R', -1)):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; hip = J['upperleg01' + s][0]; name = 'Shoe' + s; yaw = math.atan2(k * .16, 1.0); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); U = np.linspace(0, 2 * math.pi, 64, endpoint=False); rows = []
    for z in np.linspace(kn[2] - .045, .105, 50):
        t = (kn[2] - z) / (kn[2] - an[2]); q = kn + (an - kn) * t; back = .012 + .010 * np.exp(-((z - .33) / .08) ** 2); q = np.array([q[0], q[1] + back, z]); w = np.interp(z, [.10, .13, .17, .25, .33, .40, .46], [.043, .040, .041, .049, .056, .055, .057]) + .004 * ss(kn[2] - .062, kn[2] - .056, z); f_ = .0034 * np.sin(2 * math.pi * z / .030 + 1.1 * np.cos(U) + .5 * np.sin(2 * U)) * ss(.21, .15, z) + .0016 * np.sin(2 * math.pi * z / .055 + 1.6 * np.sin(U)) * ss(.2, .26, z); rows.append(q + np.outer(np.cos(U) * (w + f_), sd) + np.outer(np.sin(U) * (w * 1.10 + f_), fw))
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_s', v, f, 'leather')); L = .168; heel = -.068; secs = []
    for x in np.linspace(0, 1, 40):
        y = heel + (L - heel + .02) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.014, .029, .037, .038, .038, .043, .041, .032, .018, .004]); tp = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.066, .108, .136, .140, .112, .087, .070, .060, .049, .037, .025]); bt = .018
        ca, sa = np.cos(U), np.sin(U); px = np.sign(ca) * np.abs(ca) ** .72 * hw; h = (tp - bt) / 2; pz = bt + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h; cz = .0020 * np.exp(-((x - .60) / .10) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .008 * math.sin(math.pi * x) * k, sd) + np.outer(np.full(64, y), fw) + np.outer(pz + cz, Z))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_f', v, f, 'leather')); voxel(join([shaft, foot], name), .0036, 5); loop = []
    for x in np.linspace(0, 1, 44): y = heel + .001 + (L - heel + .019) * x; hw = .92 * np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.014, .029, .038, .037, .039, .046, .044, .036, .021, .005]); loop.append((y, hw, -.008 * math.sin(math.pi * x) * k))
    lp2 = [(q[1] + q[2], q[0]) for q in loop] + [(-q[1] + q[2], q[0]) for q in loop[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + x_ * sd + y_ * fw for x_, y_ in lp2]); ce_ = lp.mean(0); rows = np.array([ce_ + (lp - ce_) * .975, lp + [0, 0, .003], lp + [0, 0, .017], ce_ + (lp - ce_) * .975 + [0, 0, .020]]); nn = len(lp); v = rows.reshape(-1, 3); f = [(i * nn + j, i * nn + (j + 1) % nn, (i + 1) * nn + (j + 1) % nn, (i + 1) * nn + j) for i in range(3) for j in range(nn)] + [tuple(range(nn))[::-1], tuple(3 * nn + j for j in range(nn))]; fix(obj(name + '_sole', v, f, 'sole')); rows = []
    for t in np.linspace(.27, .62, 20):
        if t < .5: q = hip + (kn - hip) * t * 2; w = .066 - .012 * t * 2
        else: q = kn + (an - kn) * (t - .5) * 2; w = .054 - .004 * (t - .5) * 2
        rows.append(q + [0, .008, 0] + np.outer(np.cos(U[::2]) * w, (1, 0, 0)) + np.outer(-np.sin(U[::2]) * w * 1.1, (0, 1, 0)))
    v, f = grid(np.array(rows)); fix(obj('Leg' + s, v, f, 'cloth'))
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); save('parts', [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('Body', 'Top', 'Skirt')])
