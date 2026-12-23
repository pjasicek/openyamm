"""Step 1d: head and neck skin with age lines, eyes, slicked-back hair, long beard with moustache, brows and two braids. Hair is built as
locks swept along the flow of the hair over a core volume and fused into one closed surface. Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
rng = np.random.default_rng(11); eL = J['eye.L'][0]; co = coords(body); hd = co[co[:, 2] > 1.60]; EZ = eL[2]; EX = eL[0]
def face(x, z, off=0.0):
    h = BV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if h[0] is None: q = BV.find_nearest(Vector((x, -.14, z))); n = np.array(q[1]); return np.array(q[0]) + n * off, n
    n = np.array(h[1]); return np.array([x, -.5 + h[3], z]) + n * off, n
def near(p, off=0.0): h = BV.find_nearest(Vector(p)); n = np.array(h[1]); return np.array(h[0]) + n * off, n
MOUTH = EZ - .072; crown = hd[:, 2].max(); ear = hd[(np.abs(hd[:, 0]) > .084) & (hd[:, 2] > EZ - .06) & (hd[:, 2] < EZ + .03)]; EARF, EARB = ear[:, 1].min(), ear[:, 1].max(); print('EZ', EZ, 'crown', crown, 'ear y', EARF, EARB, 'nose', face(0, EZ - .04)[0], 'chin', face(0, EZ - .115)[0])
# ---- skin
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 1.520 or abs(f.calc_center_median().x) > .16], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); o.vertex_groups.clear()
apply(o, 'SUBSURF', levels=3); v = coords(o); n = np.array([p.normal[:] for p in o.data.vertices]); x, y, z = v.T; ax = np.abs(x); d = np.zeros(len(v)); fr = ss(-.05, -.10, y)
for k_, zc, w, dp in ((0, EZ + .036, .046, .00055), (1, EZ + .048, .050, .0007), (2, EZ + .060, .044, .0005)): zz = zc + .004 * np.cos(x * 45) + .0015 * np.sin(x * 120 + k_ * 2); d -= dp * np.exp(-((z - zz) / .0016) ** 2) * ss(w, w - .02, ax) * fr
for sx in (-1, 1):
    d -= .0006 * np.exp(-((x - sx * (.0085 + (z - EZ - .02) * .10)) / .0016) ** 2) * ss(EZ + .008, EZ + .018, z) * ss(EZ + .038, EZ + .028, z) * fr      # frown lines
    for a_ in (-.35, .05, .45): r_ = np.hypot(x * sx - .050, z - EZ + .002); an_ = np.arctan2(z - EZ + .002, x * sx - .050); d -= .0004 * np.exp(-((an_ - a_) * np.maximum(r_, .004) / .0011) ** 2) * ss(.006, .010, r_) * ss(.026, .016, r_) * (x * sx > .05)      # crow's feet
d -= .0011 * np.exp(-((ax - (.0195 + .55 * (EZ - .040 - z))) / .0021) ** 2) * ss(EZ - .066, EZ - .058, z) * ss(EZ - .036, EZ - .044, z) * fr      # fold from the nose wing
low_ = np.exp(-((ax - .013) / .012) ** 2 - ((z - EZ - .017) / .009) ** 2) * fr; mv = np.c_[-np.sign(x) * .0012 * low_, -.0016 * low_, -.0042 * low_]
bq = np.clip((ax - .0095) / .040, -.2, 1.2); bz = EZ + .0150 + .0105 * ss(0, .80, bq) - .0045 * ss(.72, 1.05, bq); d += .0030 * np.exp(-((z - bz) / np.where(z > bz, .0062, .0046)) ** 2) * ss(-.12, .10, bq) * ss(1.18, .80, bq) * fr      # brow ridge, the hair on it is painted
setco(o, v + n * d[:, None] + mv); o.data.materials.clear(); o.data.materials.append(mat('skin'))
for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
# ---- eyes: a ball behind each pair of lids
for s, k in (('.L', 1), ('.R', -1)):
    r = .0135; e = J['eye' + s][0]; gx, gz = np.meshgrid(np.linspace(-.012, .012, 13), np.linspace(-.004, .004, 5)); fy = np.array([face(e[0] + a_, e[2] + b_)[0][1] for a_, b_ in zip(gx.ravel(), gz.ravel())]); c0 = np.array([e[0], np.percentile(fy, 20) + r + .0004, e[2] - .0002]); print('EYE', s, e.round(4), 'front y', fy.min().round(4), fy.max().round(4), 'ball', c0.round(4)); t = np.linspace(0, math.pi, 25); a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(q) * r, np.full(40, -math.cos(q) * r), np.sin(a) * math.sin(q) * r] for q in t[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye'))
# ---- the skull without ears, for the flow of the hair
ce_ = coords(body); q_ = (np.abs(ce_[:, 0]) > .0735) & (ce_[:, 2] > EZ - .07) & (ce_[:, 2] < EZ + .045) & (ce_[:, 1] > EARF - .006) & (ce_[:, 1] < EARB + .012); ce_[q_, 0] = np.sign(ce_[q_, 0]) * .0735; BH = BVHTree.FromPolygons(ce_.tolist(), [p.vertices[:] for p in body.data.polygons])
def skull(p, off=0.0): h = BH.find_nearest(Vector(p)); n = np.array(h[1]); return np.array(h[0]) + n * off, n
# ---- locks
def lock(path, w, h, seed, nrm, tip=.12, root=.45, S=10, n=26):
    """A tapered strand clump along a path: flattened section, w half-width, h half-height, nrm: outward direction per point."""
    c = spline(path, n); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.array([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(nrm)), np.asarray(nrm)[:, i]) for i in range(3)]).T; N -= t * (N * t).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; b = np.cross(t, N); q = np.linspace(0, 1, n)
    sz = np.interp(q, [0, .18, .5, .8, 1], [root, .9, 1, .62, tip]); a = np.linspace(0, 2 * math.pi, S, endpoint=False); rg = 1 + .10 * np.sin(3 * a + seed); rows = [c[i] + np.outer(np.cos(a) * w * sz[i] * rg, b[i]) + np.outer(np.sin(a) * h * sz[i] ** .8 * rg, N[i]) for i in range(n)]; return grid(np.array(rows), cap0=True, cap1=True)
def fuse(name, pieces, vox, it=3, m='hair', factor=.5):
    V, F = [], []
    for vv, f in pieces: b = len(V); V += np.asarray(vv).tolist(); F += [tuple(b + i for i in q) for q in f]
    o = fix(obj(name, V, F, m)); LAST.pop('g', None)
    if 'grid' in o: del o['grid']
    apply(o, 'REMESH', mode='VOXEL', voxel_size=vox); apply(o, 'SMOOTH', factor=factor, iterations=it)
    for p in o.data.polygons: p.use_smooth = True
    print(name, len(o.data.polygons)); return o
def shell(mask, lift, sink=.006, z0=1.52):
    """Closed slab over the part of the head where mask(points) > .5: lifted outside, sunk inside."""
    me = body.data; bmx = bmesh.new(); bmx.from_mesh(me); bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.calc_center_median().z < z0 or abs(f.calc_center_median().x) > .2], context='FACES'); bmesh.ops.subdivide_edges(bmx, edges=bmx.edges, cuts=2, use_grid_fill=True, smooth=.6); bmx.normal_update(); vs = np.array([v.co[:] for v in bmx.verts]); ns = np.array([v.normal[:] for v in bmx.verts]); w = mask(vs)
    bmx.verts.index_update(); bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if min(w[v.index] for v in f.verts) <= .02], context='FACES'); bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if not v.link_faces], context='VERTS'); bmx.verts.index_update(); vs = np.array([v.co[:] for v in bmx.verts]); ns = np.array([v.normal[:] for v in bmx.verts]); w = mask(vs); n_ = len(vs); L = np.vstack([vs + ns * (lift(vs) * np.clip(w, 0, 1) - .0012 * (w < .3))[:, None], vs - ns * sink]); F = [tuple(v.index for v in f.verts) for f in bmx.faces]
    F2 = F + [tuple(n_ + i for i in f[::-1]) for f in F] + [(e.verts[0].index, e.verts[1].index, n_ + e.verts[1].index, n_ + e.verts[0].index) for e in bmx.edges if e.is_boundary]; bmx.free(); return L, F2
# hair: hairline high on the forehead with a small peak, round the temple down to the sideburn, over and behind the ear to the nape
def hairline(x, y, z):
    ax = np.abs(x); front = EZ + .072 - .006 * np.exp(-(ax / .012) ** 2) + .010 * ss(.02, .045, ax); lim = np.interp(y, [-.13, -.085, -.062, EARF - .004, EARF + .006, EARB - .004, EARB + .010, .10], [front.mean() if np.ndim(front) else front, EZ + .062, EZ + .012, EZ - .035, EZ + .036, EZ + .032, EZ - .085, EZ - .098]); return np.where(y < -.085, front, lim)
def hmask(p): x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; earz = ss(.0745, .0765, x) * ss(EARF - .008, EARF - .003, y) * ss(EARB + .014, EARB + .008, y) * ss(EZ + .034, EZ + .026, z) * ss(EZ - .085, EZ - .075, z); return ss(-.006, .010, p[:, 2] - hairline(*p.T)) * (1 - earz)      # the shell stays off the ear
core = shell(hmask, lambda p: .009 + .006 * ss(-.06, .02, p[:, 1]) + .010 * ss(EZ + .02, EZ - .08, p[:, 2]) * ss(-.02, .03, p[:, 1])); pieces = [core]; seeds = []
for x_ in np.linspace(-.066, .066, 19): seeds.append((x_, None))
def flow(p, n):
    back = ss(-.045, .035, p[1]); f = np.array([-.04 * np.sign(p[0]) * ss(-.04, .0, p[1]) * (abs(p[0]) > .03), 1.0 - .8 * back, -.12 - 1.3 * back - .35 * ss(.05, .08, abs(p[0]))]); f = f - n * (f @ n); return f / np.linalg.norm(f)
def stream(p0, L, lift, wav, ph):
    p, n = skull(p0); P_, N_ = [p + n * lift * .5], [n]; st = .007; s = 0; end_ = EZ - rng.uniform(.095, .140)
    while s < L:
        f = flow(p, n); side = np.cross(n, f); q = p + (f + side * wav * math.cos(s * 75 + ph)) * st; p, n = skull(q); s += st; hang = ss(EZ - .06, EZ - .115, p[2]) * .010; P_.append(p + n * (lift + hang + .008 * ss(EZ + .02, EZ - .08, p[2]))); N_.append(n)
        if p[2] < end_: break
    return np.array(P_), np.array(N_)
for i, (x_, _) in enumerate(seeds):
    z_ = float(hairline(np.array([x_]), np.array([-.12]), 0)[0]) + .002; p, n = face(x_, z_); P_, N_ = stream(p, rng.uniform(.28, .44), .0085, rng.uniform(.10, .28), rng.uniform(0, 6)); pieces.append(lock(P_[::3], rng.uniform(.0060, .0088), .0052, i, N_[::3], root=.55))
for k in (-1, 1):
    for i, (y_, z_) in enumerate([(-.080, EZ + .060), (-.070, EZ + .040), (-.066, EZ + .030), (-.045, EZ + .046), (-.03, EZ + .055), (-.055, EZ + .070), (-.03, EZ + .075), (0, EZ + .06), (.0, EZ + .085), (.03, EZ + .075), (.02, EZ + .045)]):
        P_, N_ = stream((k * .085, y_, z_), rng.uniform(.17, .27), .0088, rng.uniform(.12, .32), rng.uniform(0, 6)); pieces.append(lock(P_[::3], rng.uniform(.0065, .0095), .0056, i, N_[::3]))
    for i in range(6): P_, N_ = stream((k * rng.uniform(.01, .075), rng.uniform(-.03, .04), EZ + rng.uniform(.03, .10)), rng.uniform(.16, .26), .0105, rng.uniform(.15, .35), rng.uniform(0, 6)); pieces.append(lock(P_[::3], rng.uniform(.007, .010), .0058, i, N_[::3]))
    for i, x_ in enumerate((.006, .018, .030, .042, .053, .063, .070)):      # ends at the nape
        p, n = near((k * x_, .11, EZ - .045 + .010 * (i % 2))); P_, N_ = stream(p, .085, .012, .25, i * 1.7); e = P_[-1] + N_[-1] * (.004 + .005 * (i % 2)) + np.array([0, 0, -.012 - .006 * (i % 3)]); pieces.append(lock(np.vstack([P_[::3], e]), .0095, .0065, i, np.vstack([N_[::3], N_[-1]]), tip=.2))
hair = fuse('Hair', pieces, .0017, 3)
# beard: cheek and jaw patch, a hanging core and layers of wavy locks
def bmask(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; up = np.interp(x, [0, .010, .020, .028, .036, .048, .060, .070, .076], [MOUTH - .0145, MOUTH - .0140, MOUTH - .0105, MOUTH - .001, MOUTH + .007, MOUTH + .016, EZ - .040, EZ - .018, EZ + .012]); yl = EARF - .003 - .050 * ss(EZ - .085, EZ - .125, z); sb = ss(.064, .068, x) * ss(EARF - .025, EARF - .017, y) * ss(EARF - .002, EARF - .008, y) * ss(EZ + .062, EZ + .050, z) * ss(EZ - .060, EZ - .045, z); return np.maximum(ss(up + .003, up - .008, z) * ss(yl, yl - .010, y) * ss(EZ - .160, EZ - .145, z), sb)      # sb: the sideburn runs up into the scalp hair
yc = face(0, EZ - .108)[0][1]; ZB = np.array([EZ - .060, EZ - .085, EZ - .115, EZ - .150, EZ - .20, EZ - .26, EZ - .32, EZ - .38, EZ - .44, EZ - .490, EZ - .540]); Wd = np.array([.074, .078, .079, .077, .073, .066, .057, .045, .032, .020, .004]); YF = np.array([yc + .000, yc - .006, yc - .018, yc - .028, yc - .043, yc - .057, yc - .068, yc - .074, yc - .074, yc - .072, yc - .066]); TH = np.array([.100, .100, .098, .086, .066, .052, .046, .040, .032, .022, .005])
W_ = lambda z: np.interp(-z, -ZB, Wd); F_ = lambda z: np.interp(-z, -ZB, YF); T_ = lambda z: np.interp(-z, -ZB, TH); print('beard front y', YF.round(3), 'tip', ZB[-1])
DR = lambda z: .30 * math.sin((EZ - .10 - z) * 13.5) + .10 * math.sin((EZ - .10 - z) * 31 + 1)      # how far the locks sway round the beard on their way down
def lobe(th, z):
    """Broad locks: rounded backs, narrow valleys, seven round the front half; they flow from the chin to the tip."""
    a = min(1, max(0, (EZ - .092 - z) / .07)); a = a * a * (3 - 2 * a); c = abs(math.cos((th - DR(z) + .12) * 4.6)); return a * (c ** .62 - .62) * min(.020, .26 * W_(z)) * (1 if abs(th) < 2.1 else .3)
def bp(th, z, off=0.0):
    """Point on the beard's surface: th 0 = front, +-90 sides; superellipse section with a flatter back, the broad locks on it."""
    off = off + lobe(th, z); w, f, t = W_(z), F_(z), T_(z); s, c = math.sin(th), math.cos(th); xx = np.sign(s) * abs(s) ** .85 * w; yy = f + t / 2 - np.sign(c) * abs(c) ** .85 * t / 2; nn = np.array([s / w, -c / (t / 2), .0]); nn /= np.linalg.norm(nn); return np.array([xx, yy, z]) + nn * off, nn
dome = lambda z: -.024 * (1 - min(1, max(0, (EZ - .092 - z) / .034)) ** .5)      # the mass rises out of the chin beard instead of starting with a ledge
rows = [np.array([bp(t, z, dome(z))[0] for t in (np.linspace(0, 2 * math.pi, 144, endpoint=False) + math.pi) % (2 * math.pi) - math.pi]) for z in np.r_[np.linspace(EZ - .093, EZ - .127, 12), np.linspace(EZ - .131, ZB[-1] + .002, 84)]]; pieces = [shell(bmask, lambda p: (.0085 + .006 * ss(EZ - .05, EZ - .10, p[:, 2])) * (1 - .72 * ss(EZ - .050, EZ + .015, p[:, 2]))), grid(np.array(rows), cap0=True, cap1=True)]
def blade(th0, z0, L, seed, w, h, off=.003, amp=.0065, start=None, flare=.0095):
    n = 11; zz = np.linspace(z0, max(z0 - L, ZB[-1] - .012), n); ph = rng.uniform(0, 6.28); wl = rng.uniform(.055, .078); P_, N_ = [], []
    for i, z in enumerate(zz):
        q = i / (n - 1); z1 = max(z, ZB[-1] + .004); p, nn = bp(th0 + DR(z1) - DR(min(z0, EZ - .09)), z1, off + flare * q ** 2.2); side = np.array([-nn[1], nn[0], 0]); am = amp * min(1, W_(z1) / .04) * ss(0, .25, q); p = p + side * am * math.sin(2 * math.pi * (z0 - z) / wl + ph) + np.array([0, 0, z - z1])
        if start is not None and q < .45: s_ = ss(0, .45, q); p = start * (1 - s_) + p * s_
        P_.append(p); N_.append(nn)
    return lock(np.array(P_), w, h, seed, np.array(N_), root=.6)
def tuft(th0, z0, z1, w, h, out, sway, seed):
    """One broad lock that leaves the mass and ends in its own point, so the outline and the lower edge break."""
    P_, N_ = [], []
    for q in np.linspace(0, 1, 9): z = z0 + (z1 - z0) * q; zc = max(z, ZB[-1] + .03); p, nn = bp(th0 + (DR(zc) - DR(z0)) * .6, zc, -.006 + out * q ** 1.6); side = np.array([-nn[1], nn[0], 0]); P_.append(p + side * sway * math.sin(q * 3.4) + [0, 0, z - zc]); N_.append(nn)
    return lock(np.array(P_), w, h, seed, np.array(N_), root=.7, tip=.05, S=14)
rd = math.radians; TUFT = [tuft(rd(-84), EZ - .15, EZ - .355, .022, .012, .017, .006, 1), tuft(rd(80), EZ - .14, EZ - .325, .022, .012, .018, -.006, 2), tuft(rd(-60), EZ - .24, EZ - .440, .019, .011, .015, -.005, 3), tuft(rd(62), EZ - .23, EZ - .415, .019, .011, .016, .006, 4), tuft(rd(-24), EZ - .30, EZ - .492, .016, .010, .010, .005, 5), tuft(rd(30), EZ - .31, EZ - .478, .016, .010, .011, -.005, 6)]
SMOOTH = [shell(bmask, lambda p: (.0105 + .006 * ss(EZ - .05, EZ - .10, p[:, 2])) * (1 - .72 * ss(EZ - .050, EZ + .015, p[:, 2]))), pieces[1]] + TUFT; pieces += TUFT
k = 0
for z0, n_, sp, L in ((EZ - .105, 9, 78, .13), (EZ - .145, 10, 95, .13), (EZ - .185, 10, 95, .13), (EZ - .225, 9, 100, .125), (EZ - .265, 9, 100, .12), (EZ - .305, 8, 100, .115), (EZ - .345, 7, 95, .105), (EZ - .385, 6, 95, .10), (EZ - .420, 5, 85, .085), (EZ - .445, 4, 80, .07)):
    for t in np.linspace(-sp, sp, n_): t2 = math.radians(t + rng.uniform(-6, 6)); k += 1; pieces.append(blade(t2, z0 + rng.uniform(-.014, .014), L * rng.uniform(.85, 1.2), k, rng.uniform(.0050, .0085) * min(1, .45 + W_(z0) / .10), .0046, off=rng.uniform(-.0012, .0012), amp=rng.uniform(.003, .0060), flare=.003))
for sx in (-1, 1):                                         # from the cheeks and sideburns down into the mass
    for i, (x_, z_) in enumerate([(.036, MOUTH + .000), (.046, MOUTH + .014), (.055, MOUTH + .024), (.063, EZ - .036), (.069, EZ - .022), (.072, EZ - .006)]):
        p, n = near((sx * x_, face(sx * min(x_, .07), z_)[0][1] if x_ < .066 else EARF - .014 - .004 * (i == 4), z_), .004); pieces.append(blade(sx * math.radians(30 + 10 * i), z_ - .001, .15 + .01 * i, 40 + i, .0098, .0070, start=p, amp=.005))
    for i, z_ in enumerate((EZ - .008, EZ - .026, EZ - .044, EZ - .062, EZ - .080)): p, n = near((sx * .08, EARF - .008 - .003 * (i % 2), z_), .004); pieces.append(blade(sx * math.radians(88 + 4 * (i % 2) + (6 if i < 1 else 0)), z_ - .001, .10 if i < 1 else .13, 90 + i, .0085, .0030 if i < 1 else .0050, off=.0008, start=p - n * (.0032 if i < 1 else .001), amp=.004, flare=.002))
    for i, a_ in enumerate((100,)): pieces.append(blade(sx * math.radians(a_), EZ - .12 - .02 * i, .16, 60 + i, .012, .007))
for i, x_ in enumerate((-.021, -.013, -.0045, .0045, .013, .021)):      # fans out from below the lower lip
    p, n = face(x_, MOUTH - .0155 + .10 * abs(x_) ** 1.0 * .6, .003); pieces.append(blade(math.radians(x_ * 1900), MOUTH - .017, .115 + .02 * (i % 3), 80 + i, .0086, .0075, start=p, amp=.0065))
# moustache: covers the upper lip and sweeps over the corners of the mouth into the beard
nz = MOUTH + .021
for sx in (-1, 1):
    for i, (x0, dz, w, off, end) in enumerate([(.0035, -.003, .0092, .0062, (.049, -.056)), (.009, -.0045, .0098, .0078, (.055, -.048)), (.005, -.0095, .0080, .0076, (.041, -.054)), (.018, -.002, .0088, .0064, (.060, -.032)), (.014, -.0105, .0078, .0072, (.035, -.042))]):
        a0 = np.array([x0, nz + dz]); a3 = np.array([end[0], MOUTH + end[1]]); a1 = a0 + [.014, -.002]; a2 = np.array([a3[0] - .006, MOUTH + .006 + .003 * (i == 3)]); P_, N_ = [], []
        for q in np.linspace(0, 1, 9): u_ = a0 * (1 - q) ** 3 + 3 * a1 * q * (1 - q) ** 2 + 3 * a2 * q * q * (1 - q) + a3 * q ** 3; p, n = face(sx * u_[0], u_[1]); lift = off + .012 * ss(.55, 1, q); P_.append(p + n * lift + np.array([0, 0, 0])); N_.append(n)
        pieces.append(lock(np.array(P_), w, .0078, i, np.array(N_), root=.75, tip=.25)); SMOOTH.append(pieces[-1])
beard = fuse('Beard', pieces, .0016, 2); fuse('BeardSm', SMOOTH, .0022, 6)
# brows: short overlapping tufts, inner end level with the middle
for s, sx in (('.L', 1), ('.R', -1)):
    pieces = []
    for i, (q, lay) in enumerate([(a_, b_) for b_ in (0, 1) for a_ in np.linspace(0, 1, 9)]):
        x_ = .0095 + .037 * q; z_ = EZ + .0135 + .0030 * lay * (1 - .6 * q) + float(.0105 * ss(0, .80, q) - .0045 * ss(.72, 1.05, q)); L = .015 - .003 * q; P_, N_ = [], []
        for t in np.linspace(0, 1, 5): p, n = face(sx * (x_ + L * t), z_ + (.0055 - .0105 * q) * t); P_.append(p + n * .0002); N_.append(n)
        pieces.append(lock(np.array(P_), .0044 - .0016 * q, .0022, i, np.array(N_), root=.7, tip=.2, n=12))
    fuse('Brow' + s, pieces, .0008, 2)
# braids: three strands, a gold ring, a tassel
G_ = np.load(P / 'work/mantle_grid.npy') if (P / 'work/mantle_grid.npy').exists() else None
for s, sx in (('.L', 1), ('.R', -1)):
    p0 = np.array([.076, EARF - .012, EZ - .070]); pts = [p0, p0 + (.008, -.018, -.045), (.094, -.112, EZ - .165), (.098, -.158, EZ - .225), (.099, -.180, EZ - .275), (.098, -.186, EZ - .312)]; c = spline(np.array(pts) * [sx, 1, 1], 150); t, nn, b = frames(c, (0, -1, 0)); q = np.linspace(0, 1, 150); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); ph = 2 * math.pi * q * L / .078; sz = np.interp(q, [0, .06, .94, 1], [.80, 1, 1, .85]); pieces = []
    for k_ in range(3):
        f_ = ph + 2 * math.pi * k_ / 3; cc = c + b * (np.sin(f_) * .0092 * sz)[:, None] + nn * (np.sin(2 * f_) * .0048 * sz)[:, None]; tt, n2, b2 = frames(cc, (0, -1, 0)); A = np.linspace(0, 2 * math.pi, 12, endpoint=False); pieces.append(grid(np.array([cc[i] + np.outer(np.cos(A) * .0088 * sz[i], b2[i]) + np.outer(np.sin(A) * .0070 * sz[i], n2[i]) for i in range(150)]), cap0=True, cap1=True))
    fuse('Braid' + s, pieces, .0011, 1); e = c[-1]; dn = np.array([0, -.03, -1.]); dn /= np.linalg.norm(dn); np.save(P / f'work/braid{s}.npy', c); A = np.linspace(0, 2 * math.pi, 40, endpoint=False); X = np.array([1., 0, 0]); Y = np.cross(dn, X)
    prof = [(-.003, .0085), (-.003, .0108), (0, .0116), (.003, .0108), (.0045, .0100), (.0165, .0100), (.018, .0108), (.021, .0116), (.024, .0108), (.024, .0080)]; vv, f = grid(np.array([e + dn * z + np.outer(np.cos(A) * r, X) + np.outer(np.sin(A) * r, Y) for z, r in prof]), cap0=True, cap1=True); fix(obj('Ring' + s, vv, f, 'gold'))
    pieces = []; ta = e + dn * .022; B_ = np.linspace(0, 2 * math.pi, 24, endpoint=False); pieces.append(grid(np.array([ta + dn * z + np.outer(np.cos(B_) * r, X) + np.outer(np.sin(B_) * r * .85, Y) for z, r in [(0, .0075), (.010, .0105), (.024, .0120), (.038, .0100), (.052, .0060), (.066, .0015)]]), cap0=True, cap1=True))
    for i in range(9):
        a_ = 2 * math.pi * i / 9; dr = X * math.cos(a_) + Y * math.sin(a_) * .85; ln = .070 + .008 * math.sin(i * 2.4); pieces.append(lock(np.array([ta + dr * .006, ta + dr * .0105 + dn * .016, ta + dr * .0118 + dn * .032, ta + dr * .008 + dn * .050, ta + dr * .0015 + dn * ln]), .0046, .0034, i, np.array([dr] * 5), root=.8))
    fuse('Tassel' + s, pieces, .0010, 2)
names = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Body']; print('HEAD', {n: len(bpy.data.objects[n].data.polygons) for n in names}); save('head', names)
