"""Step 1e: the cleric's long hair as in the sprite: parted in the middle, combed smooth back over the crown and over the ears; behind it goes down inside the collar; in front two long wavy locks hang from the
temples on the chest. Straight dark brows set into the ridge. Broad locks over one sheet, fused into one closed surface. Writes work/hair.blend."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
rng = np.random.default_rng(4); EZ = J['eye.L'][0][2]; O_ = take('skin', ['Skin']); FB = BVHTree.FromObject(O_['Skin'], bpy.context.evaluated_depsgraph_get()); CB = [FB]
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
WAYS = [  # from the parting outwards and down; his left side, metres. The first runs along the temple in front of the ear, the last down the middle of the nape
 [(-.0030, -.1240, Z + .063), (.022, -.1225, Z + .057), (.045, -.114, Z + .036), (.0635, -.094, Z + .006), (.0775, -.066, Z - .020), (.0820, -.050, Z - .052), (.0800, -.040, Z - .082), (.0750, -.032, Z - .108)],
 [(-.0030, -.104, Z + .083), (.032, -.103, Z + .074), (.058, -.083, Z + .053), (.076, -.062, Z + .015), (.0880, -.034, Z - .024), (.0890, -.020, Z - .062), (.0850, -.010, Z - .098), (.0780, .000, 1.524)],
 [(-.0030, -.074, Z + .109), (.037, -.070, Z + .101), (.065, -.050, Z + .070), (.083, -.028, Z + .020), (.0920, -.006, Z - .030), (.0900, .008, Z - .072), (.0840, .020, Z - .110), (.0760, .030, 1.512)],
 [(-.0030, -.036, Z + .117), (.038, -.032, Z + .111), (.066, -.010, Z + .078), (.084, .010, Z + .022), (.0900, .022, Z - .034), (.0860, .034, Z - .078), (.0780, .046, Z - .114), (.0680, .056, 1.506)],
 [(-.0030, .000, Z + .116), (.036, .004, Z + .108), (.062, .018, Z + .076), (.079, .034, Z + .018), (.0820, .044, Z - .040), (.0760, .054, Z - .084), (.0680, .064, Z - .118), (.0580, .072, 1.502)],
 [(-.0030, .020, Z + .110), (.030, .030, Z + .098), (.052, .044, Z + .064), (.066, .054, Z + .008), (.0680, .058, Z - .048), (.0620, .064, Z - .090), (.0540, .074, Z - .120), (.0450, .081, 1.500)],
 [(-.0030, .034, Z + .099), (.022, .046, Z + .082), (.038, .057, Z + .046), (.048, .063, Z - .008), (.0500, .063, Z - .058), (.0440, .067, Z - .096), (.0380, .077, Z - .122), (.0310, .085, 1.499)],
 [(-.0030, .044, Z + .082), (.014, .055, Z + .060), (.023, .063, Z + .026), (.029, .066, Z - .024), (.0300, .064, Z - .068), (.0260, .068, Z - .100), (.0220, .079, Z - .124), (.0170, .087, 1.498)],
 [(-.0030, .050, Z + .060), (.006, .058, Z + .036), (.009, .064, Z + .004), (.010, .066, Z - .042), (.0100, .064, Z - .080), (.0080, .069, Z - .106), (.0070, .080, Z - .126), (.0050, .088, 1.498)]]
LIFT = (.0035, .0125, .0160, .0140, .011, .0085, .0065, .004)      # over the skull; lower down the points above count
NP_ = 25; PB = FB
def PN(p): h = PB.find_nearest(Vector(p), .2); return np.array(h[1]) if h[0] is not None else np.array([0, 0, 1.])
def clear(p, off):                                          # outside the skin of neck and chest
    h = FB.find_nearest(Vector(p), .12); d = (Vector(p) - h[0]).dot(h[1]); return np.array(p, float) + np.array(h[1]) * max(0, off - d)
def way(i, k, dz=0.0, tw=0.0, extra=0.0, wave=None):
    """Lock number i (fractions blend neighbours) on side k: points and outward directions."""
    a = min(int(i), len(WAYS) - 2); f = i - a; P_ = np.array(WAYS[a]) * (1 - f) + np.array(WAYS[a + 1]) * f; c = spline(P_, NP_); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; L = np.interp(np.linspace(0, 1, NP_), u / u[-1], np.r_[LIFT[0] + .0080 * ss(3.4, 5.4, i), LIFT[1:]]); out, nn = [], []
    for j, (p, l) in enumerate(zip(c, L)):
        q = j / (NP_ - 1); p = p + [tw * math.sin(q * 5 + i * 2), 0, dz * q ** 3]; s, n = skull(p); w = ss(Z - .055, Z - .005, p[2]); rad = np.array([p[0], p[1] - .02, 0]); rad /= np.linalg.norm(rad); on = 0.; rad = rad * (1 - on) + PN(p) * on; n2 = n * w + rad * (1 - w); n2 /= np.linalg.norm(n2); g = (s + n * (l + extra * ss(.02, .34, q) - (.0015 * ss(.34, .02, q) if extra > 0 else 0))) * w + (p + n2 * extra) * (1 - w)
        if p[2] < Z - .06: g = clear(g, .008 + extra)
        out.append(g); nn.append(n2)
    out = np.array(out)
    for _ in range(4): out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    if wave: q = np.linspace(0, 1, NP_); out += np.array(nn) * (wave[0] * np.sin(q * 10 + wave[1]) * ss(.12, .35, q) * ss(1., .7, q))[:, None]
    for j in range(NP_):
        if out[j, 2] < Z - .06: out[j] = clear(out[j], .007 + extra)
    return out * [k, 1, 1], np.array(nn) * [k, 1, 1]
pieces, low = [], []                                        # low: the strands of the game mesh, five-sided tubes on the same lines
# the sheet under the locks: a slab lofted through the ways; it starts behind the front edge, there the strands lie on the skin
cols = []; NW = len(WAYS)
for i in np.linspace(.04, NW - 1, 40): cols.append(way(i, 1, dz=.006, extra=-.0025))
for i in np.linspace(NW - 1, .04, 40): cols.append(way(i, -1, dz=.006, extra=-.0025))
Ps = np.array([c[0] for c in cols]); Ns = np.array([c[1] for c in cols])
for _ in range(3): Ps[1:-1] = (Ps[:-2] + 2 * Ps[1:-1] + Ps[2:]) / 4
Ps = np.array([spline(c, 60) for c in Ps]); endz = np.random.default_rng(9).uniform(-.014, .014, len(cols)); endz = (np.roll(endz, 1) + endz + np.roll(endz, -1)) / 2; Ps[:, :, 2] += endz[:, None] * np.linspace(0, 1, 60)[None] ** 4; Ns = np.array([[np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, NP_), n[:, a]) for a in range(3)] for n in Ns]).transpose(0, 2, 1); q0 = ss(0, .10, np.linspace(0, 1, 60))[None, :, None]; up_ = Ps; dn = Ps - Ns * (.0060 + .0080 * q0 * ss(1., .62, np.linspace(0, 1, 60))[None, :, None])
C_, R_ = Ps.shape[:2]; vs = np.vstack([up_.reshape(-1, 3), dn.reshape(-1, 3)]); N0 = C_ * R_; f = []
for a in range(C_ - 1):
    for b in range(R_ - 1): q = (a * R_ + b, a * R_ + b + 1, (a + 1) * R_ + b + 1, (a + 1) * R_ + b); f += [q, tuple(N0 + x for x in q[::-1])]
bd = [a * R_ for a in range(C_)] + [(C_ - 1) * R_ + b for b in range(1, R_)] + [a * R_ + R_ - 1 for a in range(C_ - 2, -1, -1)] + [b for b in range(R_ - 2, 0, -1)]
f += [(x, y, N0 + y, N0 + x) for x, y in zip(bd, bd[1:] + bd[:1])]; pieces.append((vs, f))
def strand(c, w, h, nn, k, seed=0, S=14, n=50, rows=9, **kw):      # one lock for the detail and the same line as a tube for the game
    m = [k, 1, 1]; pieces2.append(lock(c * m, w, h, seed, nn * m, S=S, n=n, **kw)); kw['rg'] = 0; low.append(lock(c * m, w * 1.05, h * 1.12, seed, nn * m, S=5, n=rows, **kw))
pieces2, CH = [], {}
for k in (1, -1):                                          # broad locks from the parting down: each swings a little on its own, so neither relief nor outline is one smooth shell
    for i, w, dz, ex, am in ((.75, .0125, -.004, .0030, .0020), (1.45, .0120, .006, .0005, .0026), (2.10, .0145, -.004, .0042, .0032), (2.85, .0130, .004, .0010, .0034), (3.55, .0150, -.008, .0044, .0036), (4.30, .0130, .004, .0012, .0030), (5.05, .0145, -.008, .0042, .0030), (5.85, .0130, .006, .0010, .0026), (6.60, .0140, -.010, .0038, .0024), (7.45, .0135, .006, .0014, .0020)):
        p, n = way(i, k, dz + rng.uniform(-.004, .004), rng.uniform(-.005, .005), ex, wave=(am, rng.uniform(0, 6.28))); pieces.append(lock(p, w * rng.uniform(.90, 1.10), .0075, i, n, root=.62, tip=.08, sizes=(1, 1, .70), flat=.22))
    for i in np.linspace(.55, 7.95, 24):
        p, n = way(i + rng.uniform(-.12, .12), k, rng.uniform(-.014, .014), rng.uniform(-.008, .008), .0050 + rng.uniform(0, .003)); a, b = 4 if rng.random() < .5 else rng.integers(5, 10), rng.integers(17, NP_); pieces.append(lock(p[a:b], rng.uniform(.0040, .0068), .0042, i, n[a:b], root=.20, tip=.06))
for k in (1, -1):                                          # the front edge: strands that leave the parting one behind the other and the forehead at different places
    for c, w, h, lift, r_ in (([(.000, -.118, Z + .072), (.026, -.1225, Z + .067), (.052, -.110, Z + .045), (.073, -.086, Z + .012), (.0865, -.066, Z - .030), (.0890, -.056, Z - .076), (.0840, -.054, Z - .122)], .0125, .0072, .0085, 8),
                              ([(.000, -.1235, Z + .0655), (.021, -.1270, Z + .058), (.0455 + .002 * k, -.1190, Z + .036), (.0665, -.100, Z + .004), (.0800, -.081, Z - .034), (.0850, -.072, Z - .074), (.0815, -.076, Z - .114)], .0110, .0066, .0062, 8),
                              ([(.026, -.1290, Z + .058), (.044, -.1215, Z + .037), (.0585, -.1120, Z + .012), (.0655, -.104, Z - .018), (.0675 + .003 * k, -.0995, Z - .046), (.0640 + .004 * k, -.0985, Z - .070 - .012 * k)], .0058, .0042, .0100, 7)):
        c = spline(c, 40); N_ = []
        for j in range(40):
            h_ = FB.find_nearest(Vector(c[j]), .2); n_ = np.array(h_[1]); d = (Vector(c[j]) - h_[0]).dot(h_[1]); s_ = ss(Z - .035, Z + .020, c[j, 2]); t = lift; c[j] = c[j] + n_ * (s_ * (t - d) + (1 - s_) * max(0, .0085 - d)); n_[2] *= .4; N_.append(n_ / np.linalg.norm(n_))
        N_ = np.array(N_)
        for _ in range(6): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; N_[1:-1] = (N_[:-2] + 2 * N_[1:-1] + N_[2:]) / 4
        strand(c, w, h, N_, k, seed=w * 900, rows=r_, root=.40, tip=.10, sizes=(.9, 1, .75))
for k in (1, -1):                                          # the long front locks: three strands that swing round each other, from the temple down on the breast muscle, their ends apart
    e_ = .012 * k; m = [(.052, -.102, Z + .034), (.070, -.086, Z + .002), (.0820, -.071, Z - .036), (.0845, -.068, Z - .080), (.0800, -.082, 1.522), (.0750, -.112, 1.470), (.0750, -.138, 1.420), (.0700, -.160, 1.368), (.0610, -.172, 1.330), (.0560, -.172, 1.296 + e_)]
    c = spline(m, 80); q = np.linspace(0, 1, 80); c[:, 0] += .0105 * np.sin(q * 17 + .6 * k) * ss(.34, .55, q); c[:, 1] += .0040 * np.sin(q * 13 + 1 + k) * ss(.38, .60, q)
    for j in range(80): c[j] = clear(c[j], .0085) if c[j, 2] < Z - .05 else c[j]
    for _ in range(3): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    nn_ = np.array([FB.find_nearest(Vector(p))[1][:] for p in c]); nn_[:, 1] -= .25; nn_ /= np.linalg.norm(nn_, axis=1)[:, None]
    for _ in range(12): nn_[1:-1] = (nn_[:-2] + 2 * nn_[1:-1] + nn_[2:]) / 4
    CH['L' if k > 0 else 'R'] = c * [k, 1, 1]; sd = np.cross(np.gradient(c, axis=0), nn_); sd /= np.linalg.norm(sd, axis=1)[:, None]
    for a_, w_, b0, b1, r_ in ((0, .0120, 0, 80, 12), (2.2, .0105, 6, 74 - 2 * k, 10), (4.3, .0088, 14, 66 + 3 * k, 9)):
        u = q * 13 + a_; amp = .0088 * ss(.12, .40, q); p = c + sd * (np.sin(u) * amp)[:, None] + nn_ * ((.35 + np.cos(u)) * amp * .55)[:, None]; p[b1 - 14:b1] += sd[b1 - 14:b1] * ((np.linspace(0, 1, 14) ** 2) * (.0, .010, -.009)[int(a_ > 0) + int(a_ > 3)])[:, None]
        for j in range(b0, b1): p[j] = clear(p[j], .0050) if p[j, 2] < Z - .05 else p[j]
        strand(p[b0:b1:2], w_, .0066, nn_[b0:b1:2], k, seed=a_, rows=r_, root=.45, tip=.06, sizes=(1, 1, .58))
np.savez(P / 'work/hair_lines.npz', **CH)
cap = fuse('HairCap', pieces, .0019, 3); hair = fuse('Hair', pieces + pieces2, .0017, 2); lv, lf = [], []
for v_, f_ in low: b = len(lv); lv += np.asarray(v_).tolist(); lf += [tuple(b + i for i in q) for q in f_]
fix(obj('HairStrands', lv, lf, 'hair')); print('strands of the game mesh', sum(len(q) - 2 for q in lf), 'triangles')
# brows: one tapered strip on each side, set into the ridge, low and broad at the nose, thin at the temple; the single hairs come with the paint
for s, sx in (('.L', 1), ('.R', -1)):
    P_, N_ = [], []
    for q in np.linspace(0, 1, 9): p, n = face(sx * (.0080 + .0435 * q), EZ + .0158 + .0044 * ss(0, .70, q) - .0040 * ss(.75, 1, q)); P_.append(p - n * .0002); N_.append(n)
    v_, f_ = lock(np.array(P_), .0056, .0011, 0, np.array(N_), root=.50, tip=.10, S=16, n=40, sizes=(1, .80, .50), rg=0); fix(obj('Brow' + s, v_, f_, 'hair'))
save('hair', ['Hair', 'HairCap', 'HairStrands', 'Brow.L', 'Brow.R'])
