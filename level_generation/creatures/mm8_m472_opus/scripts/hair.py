"""Step 1e: the long white hair of the sprite: parted in the middle, low over the temples and over the ears, in one mass down to the shoulders, where it rests on the plate beside the neck and in front of it; the
back hair lies on the nape and the back plate and ends in a point between the shoulder blades. Flat brows set into the ridge. Broad locks over one sheet, fused into one closed surface. Writes work/hair.blend."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
rng = np.random.default_rng(4); EZ = J['eye.L'][0][2]; O_ = take('head', ['Skin']); FB = BVHTree.FromObject(O_['Skin'], bpy.context.evaluated_depsgraph_get()); CU = take('cuirass'); CB = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for o in CU.values()]
ce = coords(body); hd = ce[ce[:, 2] > EZ - .1]; ear = hd[(np.abs(hd[:, 0]) > .078) & (np.abs(hd[:, 2] - EZ) < .06)]; EF, EB = ear[:, 1].min(), ear[:, 1].max(); TOP = ce[:, 2].max(); print('EZ', EZ.round(4), 'top', TOP.round(4), 'ears y', EF.round(3), EB.round(3), 'x', np.abs(ear[:, 0]).max().round(3), 'back y', hd[:, 1].max().round(3))
lim = np.abs(hd[(np.abs(hd[:, 2] - EZ - .045) < .01)][:, 0]).max(); q_ = (np.abs(ce[:, 0]) > lim) & (ce[:, 2] > EZ - .07) & (ce[:, 2] < EZ + .045); ce[q_, 0] = np.sign(ce[q_, 0]) * lim; BH = BVHTree.FromPolygons(ce.tolist(), [p.vertices[:] for p in body.data.polygons]); print('skull half width', lim.round(4))
def face(x, z, off=0.0): h = FB.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); n = np.array(h[1]); return np.array(h[0]) + n * off, n
def skull(p, off=0.0): h = BH.find_nearest(Vector(p)); n = np.array(h[1]); return np.array(h[0]) + n * off, n
def lock(path, w, h, seed, nrm, tip=.12, root=.45, S=12, n=30, sizes=(.95, 1, .70), rg=.08, flat=0):
    c = spline(path, n); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.array([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(nrm)), np.asarray(nrm)[:, i]) for i in range(3)]).T; N -= t * (N * t).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; b = np.cross(t, N); q = np.linspace(0, 1, n)
    sz = np.interp(q, [0, .18, .5, .8, 1], [root, *sizes, tip]); a = np.linspace(0, 2 * math.pi, S, endpoint=False); r_ = 1 + rg * np.sin(3 * a + seed); rows = [c[i] + np.outer(np.cos(a) * w * sz[i] * r_, b[i]) + np.outer(np.sin(a) * h * sz[i] ** .8 * r_ * (ss(-.04, flat, q[i]) if flat else 1), N[i]) for i in range(n)]; return grid(np.array(rows), cap0=True, cap1=True)
def fuse(name, pieces, vox, it=3, m='hair', factor=.5):
    V, F = [], []
    for vv, f in pieces: b = len(V); V += np.asarray(vv).tolist(); F += [tuple(b + i for i in q) for q in f]
    o = fix(obj(name, V, F, m)); LAST.pop('g', None)
    if 'grid' in o: del o['grid']
    apply(o, 'REMESH', mode='VOXEL', voxel_size=vox); apply(o, 'SMOOTH', factor=factor, iterations=it)
    for p in o.data.polygons: p.use_smooth = True
    print(name, len(o.data.polygons)); return o
Z = EZ
WAYS = [  # from the parting outwards and down to where the lock lies on the plate; his left side, metres
 [(-.0030, -.1165, Z + .073), (.024, -.1150, Z + .065), (.047, -.105, Z + .038), (.066, -.088, Z + .003), (.081, -.062, Z - .026), (.088, -.044, Z - .072), (.089, -.046, 1.464), (.082, -.080, 1.404)],
 [(-.0030, -.100, Z + .089), (.032, -.099, Z + .080), (.058, -.083, Z + .053), (.076, -.062, Z + .013), (.092, -.032, Z - .030), (.099, -.018, Z - .082), (.103, -.030, 1.466), (.102, -.062, 1.424)],
 [(-.0030, -.074, Z + .109), (.037, -.070, Z + .101), (.065, -.050, Z + .070), (.083, -.028, Z + .020), (.096, -.006, Z - .034), (.103, .004, Z - .082), (.112, .000, 1.470), (.121, -.030, 1.436)],
 [(-.0030, -.036, Z + .117), (.038, -.032, Z + .111), (.066, -.010, Z + .078), (.084, .010, Z + .022), (.096, .022, Z - .038), (.102, .034, Z - .088), (.105, .046, 1.456), (.100, .070, 1.408)],
 [(-.0030, .000, Z + .116), (.036, .004, Z + .108), (.062, .018, Z + .076), (.079, .034, Z + .018), (.088, .044, Z - .044), (.093, .056, 1.476), (.092, .080, 1.410), (.084, .104, 1.352)],
 [(-.0030, .020, Z + .110), (.030, .030, Z + .098), (.052, .044, Z + .064), (.066, .054, Z + .008), (.074, .058, Z - .052), (.077, .064, 1.468), (.073, .090, 1.396), (.060, .110, 1.314)],
 [(-.0030, .034, Z + .099), (.022, .046, Z + .082), (.038, .057, Z + .046), (.048, .063, Z - .008), (.054, .061, Z - .062), (.055, .064, 1.462), (.052, .090, 1.384), (.041, .108, 1.288)],
 [(-.0030, .044, Z + .082), (.014, .055, Z + .060), (.023, .063, Z + .026), (.029, .066, Z - .024), (.032, .062, Z - .072), (.033, .064, 1.452), (.030, .090, 1.366), (.021, .106, 1.266)],
 [(-.0030, .050, Z + .060), (.006, .058, Z + .036), (.009, .064, Z + .004), (.010, .066, Z - .042), (.010, .062, Z - .085), (.010, .064, 1.442), (.009, .090, 1.350), (.006, .106, 1.262)]]
LIFT = (.0118, .0158, .0175, .015, .012, .009, .006, .003)      # over the skull; lower down the points above count
NP_ = 25; PB = [B for n_, B in zip(CU, CB) if n_ == 'Cuirass'][0]
def PN(p): h = PB.find_nearest(Vector(p), .2); return np.array(h[1]) if h[0] is not None else np.array([0, 0, 1.])
def clear(p, off):                                          # outside the cuirass and its neck rim
    p = np.array(p, float)
    if p[1] > .03:                                         # on the back: behind the plate, along y only
        for B in CB:
            h = B.ray_cast(Vector((p[0], .5, p[2])), Vector((0, -1, 0)))
            if h[0] is not None and h[0].y > 0: p[1] = max(p[1], h[0].y + off)
        return p
    for B in CB:
        h = B.find_nearest(Vector(p), .12)
        if h[0] is not None:
            d = (Vector(p) - h[0]).dot(h[1])
            if d < off: p = p + np.array(h[1]) * (off - d)
    return p
def way(i, k, dz=0.0, tw=0.0, extra=0.0, root=None):
    """Lock number i (fractions blend neighbours) on side k: points and outward directions."""
    a = min(int(i), len(WAYS) - 2); f = i - a; P_ = np.array(WAYS[a]) * (1 - f) + np.array(WAYS[a + 1]) * f; c = spline(P_, NP_); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; L = np.interp(np.linspace(0, 1, NP_), u / u[-1], np.array(LIFT) if root is None else np.r_[root, LIFT[1:]]); out, nn = [], []
    for j, (p, l) in enumerate(zip(c, L)):
        q = j / (NP_ - 1); p = p + [tw * math.sin(q * 5 + i * 2), 0, dz * q ** 3]; s, n = skull(p); w = ss(Z - .055, Z - .005, p[2]); rad = np.array([p[0], p[1] - .02, 0]); rad /= np.linalg.norm(rad); on = ss(1.475, 1.435, p[2]); rad = rad * (1 - on) + PN(p) * on; n2 = n * w + rad * (1 - w); n2 /= np.linalg.norm(n2); g = (s + n * (l + extra * ss(.02, .34, q) - (.0030 * ss(.34, .02, q) if extra else 0))) * w + (p + n2 * extra) * (1 - w)
        if p[2] < 1.50: g = clear(g, .008 + extra)
        out.append(g); nn.append(n2)
    out = np.array(out)
    for _ in range(4): out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    for j in range(NP_):
        if out[j, 2] < 1.48: out[j] = clear(out[j], .007 + extra)
    return out * [k, 1, 1], np.array(nn) * [k, 1, 1]
pieces = []
# the sheet under the locks: a slab lofted through the ways, closed over the parting
cols = []; NW = len(WAYS)
for i in np.linspace(0, NW - 1, 40): cols.append(way(i, 1, dz=.006, root=.0112))
for i in np.linspace(NW - 1, 0, 40): cols.append(way(i, -1, dz=.006, root=.0112))
Ps = np.array([c[0] for c in cols]); Ns = np.array([c[1] for c in cols])
for _ in range(3): Ps[1:-1] = (Ps[:-2] + 2 * Ps[1:-1] + Ps[2:]) / 4
Ps = np.array([spline(c, 60) for c in Ps]); endz = np.random.default_rng(9).uniform(-.014, .014, len(cols)); endz = (np.roll(endz, 1) + endz + np.roll(endz, -1)) / 2; Ps[:, :, 2] += endz[:, None] * np.linspace(0, 1, 60)[None] ** 4; Ns = np.array([[np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, NP_), n[:, a]) for a in range(3)] for n in Ns]).transpose(0, 2, 1); q0 = ss(0, .10, np.linspace(0, 1, 60))[None, :, None]; up_ = Ps - Ns * .0030 * q0; dn = Ps - Ns * (.0050 + .0110 * q0 * ss(1., .62, np.linspace(0, 1, 60))[None, :, None] - .0008 * q0)
C_, R_ = Ps.shape[:2]; vs = np.vstack([up_.reshape(-1, 3), dn.reshape(-1, 3)]); N0 = C_ * R_; f = []
for a in range(C_ - 1):
    for b in range(R_ - 1): q = (a * R_ + b, a * R_ + b + 1, (a + 1) * R_ + b + 1, (a + 1) * R_ + b); f += [q, tuple(N0 + x for x in q[::-1])]
bd = [a * R_ for a in range(C_)] + [(C_ - 1) * R_ + b for b in range(1, R_)] + [a * R_ + R_ - 1 for a in range(C_ - 2, -1, -1)] + [b for b in range(R_ - 2, 0, -1)]
f += [(x, y, N0 + y, N0 + x) for x, y in zip(bd, bd[1:] + bd[:1])]; pieces.append((vs, f))
for k in (1, -1):                                          # broad locks, staggered ends, then finer ones that break their backs
    for i, w, dz, ex in ((.12, .0125, -.006 if k > 0 else .006, .001), (.85, .0140, -.004, .003), (1.7, .0150, .004, .002), (2.55, .0195, .004, .003), (3.5, .0160, -.008, .003), (4.4, .0150, .004, .003), (5.3, .0145, -.008, .003), (6.2, .0140, .006, .002), (7.0, .0130, -.010, .003), (7.8, .0120, .006, .003)):
        p, n = way(i, k, dz + rng.uniform(-.005, .005), rng.uniform(-.004, .004), ex); pieces.append(lock(p, w * rng.uniform(.92, 1.08), .0062, i, n, root=.80, tip=.08, sizes=(1, 1, .66), flat=.34))
    for a_, y_ in ((2.35, -.006), (2.75, .020), (3.15, .044)):       # three locks that end on top of the shoulder, so nothing opens between the front and the back mass
        p, n = way(a_, k, 0, 0, .002); j_ = int(np.argmax(p[:, 2] < 1.535)); e_ = [clear(np.array([.108, y_, 1.470]), .009), clear(np.array([.124, y_ + .002, 1.455]), .006)]; q = spline(np.vstack([p[:j_:2], np.array(e_) * [k, 1, 1]]), NP_); m_ = np.array([n[min(j, len(n) - 1)] for j in np.linspace(0, j_, NP_).astype(int)]); pieces.append(lock(q, .0165, .0070, a_, m_, root=.30, tip=.10, sizes=(.8, 1, .75)))
    for i in np.linspace(.35, 7.95, 26):
        p, n = way(i + rng.uniform(-.12, .12), k, rng.uniform(-.014, .014), rng.uniform(-.008, .008), .0045 + rng.uniform(0, .003)); a, b = 4 if rng.random() < .5 else rng.integers(5, 10), rng.integers(17, NP_); pieces.append(lock(p[a:b], rng.uniform(.0042, .0074), .0045, i, n[a:b], root=.20, tip=.06))
hair = fuse('Hair', pieces, .0019, 3)
v = coords(hair); nn = normals(hair); g_ = np.exp(-(v[:, 0] / .0032) ** 2) * ss(EZ + .030, EZ + .060, v[:, 2]) * (nn[:, 2] > -.2) * (v[:, 1] < .05); setco(hair, v - nn * (.0026 * g_)[:, None])      # the parting: a shallow line over a round crown
# brows: one tapered strip on each side, set into the ridge, low and broad at the nose, thin at the temple; the single hairs come with the paint
for s, sx in (('.L', 1), ('.R', -1)):
    P_, N_ = [], []
    for q in np.linspace(0, 1, 9): p, n = face(sx * (.0088 + .0425 * q), EZ + .0112 + .0118 * ss(0, .72, q) - .0050 * ss(.72, 1, q)); P_.append(p - n * (.0003 + .0004 * q)); N_.append(n)
    v_, f_ = lock(np.array(P_), .0054, .0021, 0, np.array(N_), root=.55, tip=.12, S=16, n=40, sizes=(1, .92, .58), rg=0); fix(obj('Brow' + s, v_, f_, 'hair'))
save('hair', ['Hair', 'Brow.L', 'Brow.R'])
