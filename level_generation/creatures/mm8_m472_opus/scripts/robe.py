"""Step 1c: the black robe. Skirt: a closed grid with uneven tube folds that start under the cord. Trumpet sleeves: grids from inside the arm hole to the cuff; the bell falls plumb from the forearm, a pale
ribbed border along its opening, the lining runs back up to the elbow and closes round the arm. Cord with knot and two ends with skulls, shoes. Grids carry row and column data so the game mesh thins the same
surface. Writes work/robe.blend and work/robe_lines.npz."""
exec(open(__file__.replace('robe.py', 'helpers.py')).read())
CL = np.load(P / 'work/cuirass_lines.npz'); wl = CL['waist']; keep = []
def noise1(u, seed, k=4):
    g = np.random.default_rng(seed); return sum(g.uniform(.4, 1) * np.sin(2 * math.pi * (i + 1) * u + g.uniform(0, 6.28)) for i in range(k)) / k
# --- skirt
c0 = wl.mean(0); an = np.arctan2(wl[:, 0] - c0[0], -(wl[:, 1] - c0[1])) % (2 * math.pi); r0 = np.hypot(*(wl - c0)[:, :2].T); i = np.argsort(an); an, r0 = an[i], r0[i]
wr = lambda t: np.interp(t % (2 * math.pi), np.r_[an[-1] - 2 * math.pi, an, an[0] + 2 * math.pi], np.r_[r0[-1], r0, r0[0]])
NP = 13; C, R = 390, 120; ZT, ZC, ZH = 1.040, .978, .016; rng = np.random.default_rng(7); w = np.cumsum(rng.uniform(.62, 1.45, NP)); w = np.r_[0, w] / w[-1]; dp = rng.uniform(.50, 1.30, NP); dp = np.r_[dp, dp[0]]; birth = rng.uniform(0, .34, NP); birth = np.r_[birth, birth[0]]; ph = rng.uniform(0, 6.28, 3)
u = np.linspace(0, 1, C, endpoint=False); th = 2 * math.pi * u + .10; rows = []
hw, hf, hb = .247, .250, .240
for j, z in enumerate(np.r_[np.linspace(ZT, ZC, 8, endpoint=False), ZC + (ZH - ZC) * np.linspace(0, 1, R - 8) ** .97]):
    v = max(0., (ZC - z) / (ZC - ZH)); g = .30 * ss(0, .42, v) + .70 * v ** 1.02; ell = 1 / np.sqrt((np.sin(th) / hw) ** 2 + (np.cos(th) / np.where(np.cos(th) > 0, hf, hb)) ** 2)
    q = (u + .010 * np.sin(3.0 * v + 2 * math.pi * u + ph[0]) + .005 * np.sin(6 * v - 4 * math.pi * u + ph[1])) % 1.; k = np.interp(q, w, np.arange(NP + 1)); f = np.cos(2 * math.pi * k); d = np.interp(k, np.arange(NP + 1), dp) * ss(np.interp(k, np.arange(NP + 1), birth) - .06, np.interp(k, np.arange(NP + 1), birth) + .34, v)
    prof = np.where(f > 0, np.abs(f) ** .85, -np.abs(f) ** .7 * .9) * d; fine = np.cos(2 * math.pi * k * 2.0 + 1.2 * np.sin(5 * u * 2 * math.pi)) * ss(0, .03, v) * ss(.40, .08, v)
    base = (wr(th) - .006) * (1 - g) + ell * g; r = base + .024 * v ** .80 * prof + .0022 * fine + .003 * noise1(u + .07 * v, 3) * ss(.1, .5, v); cy = c0[1] * (1 - v) - .030 * v; zz = z + .006 * prof * v ** 5
    rows.append(np.c_[np.sin(th) * r, cy - np.cos(th) * r, np.full(C, 1.) * zz])
vv, f = grid(np.array(rows)); o = fix(obj('Skirt', vv, f, 'robe')); o['rows'] = [float(x) for x in np.array(rows)[:, :, 2].mean(1)]; keep.append('Skirt'); SK = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); print('SKIRT hem', np.ptp(rows[-1], axis=0).round(3))
# --- sleeves
SIZE = {}
for s, k in (('.L', 1), ('.R', -1)):
    H = CL['RimArm' + s].mean(0); A, E, W = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; dU = (E - A) / np.linalg.norm(E - A); dF = (W - E) / np.linalg.norm(W - E); axh = np.array([k * .93, 0, -.05])
    path = [H - axh * .040, H - axh * .012, H + axh * .022, A + dU * .105 + [k * .006, 0, .006], A + (E - A) * .72, E + (dF - dU) * .012, E + (W - E) * .38, E + (W - E) * .72, W - dF * .012]; n = 220; cc = spline(path, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cc, axis=0), axis=1))]; t, up, sd = frames(cc, (0, 0, 1))
    iE = np.linalg.norm(cc - E, axis=1).argmin(); S = np.interp(L, [0, L[iE], L[-1]], [0, 1, 2])
    down = np.tile([0, 0, -1.], (n, 1)); NC = 96; rowsO = []
    def outline(i, off, drop=None):
        """Stadium: round over the arm, two sides hanging plumb, a narrower round end; equal spacing. off: outwards."""
        q = S[i]; hh = np.interp(q, [0, .16, .30, .55, 1.0, 1.3, 1.65, 2], [.099, .095, .078, .062, .058, .052, .047, .044]) + off; hwid = np.interp(q, [0, .16, .30, .55, 1.0, 1.3, 1.65, 2], [.077, .076, .070, .058, .055, .050, .047, .045]) + off; D = .385 * np.clip((q - 1.02) / .98, 0, 1) ** 1.12 if drop is None else drop
        tt = t[i]; U = np.array([0, 0, 1.]) - tt * tt[2]; U /= np.linalg.norm(U); X = np.cross(tt, U); a = np.linspace(-math.pi / 2, math.pi / 2, 60)      # X: sideways
        top = np.outer(np.sin(a) * hwid, X) + np.outer(np.cos(a) * hh, U); lowr = .72 * hwid; b = np.linspace(math.pi / 2, -math.pi / 2, 60); share = ss(0, .10, D); bw = hwid * (1 - .30 * share); bh = hh * (1 - share) + .062 * share
        bot = np.outer(np.sin(b) * np.abs(np.sin(b)) ** (.12 * share) * bw, X) - np.outer(np.cos(b) * bh, U * (1 - share) + np.array([0, 0, 1.]) * share) + np.array([0, 0, -1.]) * D + dF * (-.020 * share)
        m = 40; s1 = np.linspace(0, 1, m)[1:-1, None]; p = np.vstack([top, top[-1] * (1 - s1) + bot[0] * s1, bot, bot[-1] * (1 - s1) + top[0] * s1]); p = np.vstack([p, p[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; j0 = 30; l = l - l[j0]; tot = l[-1] - l[0]
        x = np.linspace(0, tot, NC, endpoint=False); x = np.where(x > l[-1], x - tot, x); return cc[i] + np.array([np.interp(x, l, p[:, a_]) for a_ in range(3)]).T, D
    P0, DD = zip(*[outline(i, 0) for i in range(n)]); G = np.array(P0); DD = np.array(DD)
    for _ in range(2): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4
    def nrm(G): a = np.roll(G, -1, 1) - np.roll(G, 1, 1); b = np.gradient(G, axis=0); m = np.cross(a, b); m /= np.linalg.norm(m, axis=2)[..., None] + 1e-12; cen = G.mean(1, keepdims=True); return m * np.sign(((G - cen) * m).sum(2).mean())
    m = nrm(G); uu = np.arange(NC) / NC; Sg, Ug = np.meshgrid(S, uu, indexing='ij'); rel = G - cc[:, None]; depth = np.clip(-rel[..., 2] / (DD[:, None] + .06), 0, 1); ang = 2 * math.pi * Ug
    ins = -(rel @ dF)      # folds: soft rings bunch inside the elbow and along the upper arm, long folds fan out from the elbow into the bell
    f1 = np.cos(26 * (Sg - .86) + 1.4 * np.sin(ang + k)) * np.exp(-((Sg - .92) / .17) ** 2) * ss(-.3, .8, np.cos(ang - k * 1.2)) * .0060 + np.cos(15 * Sg + 1.5 * np.sin(ang * 2 + k)) * ss(.24, .45, Sg) * ss(.98, .75, Sg) * .0036
    bell = ss(1.12, 1.55, Sg) * ss(.02, .30, depth); sidew = np.sign(np.sin(ang)); f2 = (np.cos(2 * math.pi * (depth * 2.1 - (Sg - 1) * 1.35 + .20 * sidew)) * .0068 + np.cos(2 * math.pi * (depth * 1.0 + (Sg - 1) * 1.8 + .37 * sidew + .2 * k)) * .0042) * bell * ss(1.0, .86, depth)
    G = G + m * (f1 + f2 + .0012 * np.sin(3 * ang + 9 * Sg))[..., None]
    lip = ss(1.93, 1.95, Sg) * .0022; Gb = G + nrm(G) * lip[..., None]; edge = Gb[-1]; m2 = nrm(G); iL0 = int(np.searchsorted(S, 1.10)); inner = [edge * .5 + (G[-1] - m2[-1] * .0035) * .5 + dF * .0030, *[(G[i] - m2[i] * (.0045 + .011 * float(ss(1.98, 1.80, S[i])) * float(ss(1.05, 1.30, S[i])))) for i in range(n - 1, iL0 - 1, -3)]]; G2 = np.vstack([Gb, np.array(inner)]); vv, f = grid(G2, cap1=True)
    o = obj('Sleeve' + s, vv, f, 'robe'); o.data.materials.append(mat('border')); o.data.materials.append(mat('lining')); nr = len(G2); rowm = np.array([1 if (r < n and S[min(r, n - 1)] >= 1.905) or r == n else 2 if r > n else 0 for r in range(nr)])
    for p in o.data.polygons: rr = min(v_ // NC for v_ in p.vertices); p.material_index = int(rowm[min(rr, nr - 1)]) if p.index < (nr - 1) * NC else 2
    fix(o); q = coords(o)[:NC * n].reshape(n, NC, 3); o['S'] = [float(x) for x in S]; o['nouter'] = n; keep.append('Sleeve' + s); print('SLEEVE', s, 'lowest', q[..., 2].min().round(3), 'opening', np.ptp(q[-1], axis=0).round(3), 'elbow row', iE); SIZE[s] = np.c_[cc, S]
# --- cord: ring under the roll, knot, two hanging ends
def rope(name, c, rad, up, closed=False, S=20, lay=.026):
    c = np.asarray(c); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    if closed: t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.tile(np.asarray(up, float), (len(c), 1)); nn -= t * (nn * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn)
    else: t, nn, b = frames(c, up)
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, len(c)); rows = []
    tot = L[-1] + (np.linalg.norm(c[0] - c[-1]) if closed else 0); nt = max(1, round(tot / lay)); 
    for i in range(len(c)): r = rad[i] * (1 + .13 * np.cos(3 * (a - 2 * math.pi * nt / 3 * L[i] / tot * 1.0)) ); rows.append(c[i] + np.outer(np.cos(a) * r, nn[i]) + np.outer(np.sin(a) * r, b[i]))
    vv, f = grid(np.array(rows), close_v=closed, cap0=not closed, cap1=not closed); fix(obj(name, vv, f, 'cord')); keep.append(name)
ring = []
for t_ in np.linspace(0, 2 * math.pi, 420, endpoint=False):
    d = Vector((math.sin(t_), -math.cos(t_), 0)); z = .984 - .004 * math.cos(t_); h = SK.ray_cast(Vector((0, c0[1], z)) + d * .4, -d); ring.append(np.array(h[0]) + np.array(d) * .0055)
ring = np.array(ring); [ring.__setitem__(slice(None), (np.roll(ring, 1, 0) + 2 * ring + np.roll(ring, -1, 0)) / 4) for _ in range(30)]; rope('CordRing', ring, .0095, (0, 0, 1), closed=True); kn = ring[0] + [0, -.006, -.002]; print('KNOT', kn.round(3))
for q, (rx_, rz_, tilt, dy, rr) in enumerate(((.0135, .0125, .5, -.004, .0080), (.0125, .0135, -.6, -.0085, .0078))):      # two crossing turns of the knot
    a = np.linspace(0, 2 * math.pi, 60, endpoint=False); c = kn + np.c_[np.cos(a) * rx_ * math.cos(tilt) - np.sin(a) * rz_ * math.sin(tilt), dy + .006 * np.sin(a + 1.2 * q), np.cos(a) * rx_ * math.sin(tilt) + np.sin(a) * rz_ * math.cos(tilt)]; rope(f'Knot{q}', c, rr, (0, 1, 0), closed=True, lay=.02)
def on(x, z, off):
    h = SK.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return np.array(h[0]) + [0, -off, 0]
ends = {}
for name, x1, z1 in (('R', -.078, .640), ('L', .072, .455)):
    m = 14; zs = np.linspace(kn[2] - .012, z1 + .028, m); xs = kn[0] + (x1 - kn[0]) * ((kn[2] - zs) / (kn[2] - z1)) ** .9 + .006 * np.sign(x1); pts = np.array([on(a, b, .010) for a, b in zip(xs, zs)]); pts[:, 1] = np.minimum(pts[:, 1], np.interp(zs, [zs[-1], zs[0]], [pts[-1, 1], kn[1] - .004]) + .004); pts = np.vstack([kn + [.004 * np.sign(x1), -.003, 0], pts])
    c = spline(pts, 200); [c.__setitem__(slice(1, -1), (c[:-2] + 2 * c[1:-1] + c[2:]) / 4) for _ in range(60)]; rope('Cord' + name, c, .0072, (0, -1, 0)); ends[name] = c
    # skull: cranium, brow, sockets, nose hole, cheekbones, teeth
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; o.name = 'Skull' + name; q = coords(o); x, y, z = q.T; sk = np.c_[x * .0225, y * .0265, z * .0255]
    jaw = ss(-.15, -.75, z); sk[:, 0] *= 1 - .24 * jaw; sk[:, 1] = sk[:, 1] * (1 - .22 * jaw) - .003 * jaw; sk[:, 2] -= .0075 * jaw; sk[:, 0] *= 1 + .10 * np.exp(-((z + .22) / .16) ** 2) * ss(.1, -.5, y); X, Z = sk[:, 0], sk[:, 2]; front = ss(-.1, -.5, y)
    d_ = -.0085 * np.exp(-(((np.abs(X) - .0090) / .0066) ** 2 + ((Z + .0010) / .0062) ** 2) ** 1.5) - .0045 * np.exp(-((X / .0030) ** 2 + ((Z + .0115) / .0042) ** 2) ** 1.5) + .0022 * np.exp(-((Z - .0068) / .0028) ** 2) * ss(.019, .012, np.abs(X)) - .0024 * np.exp(-((Z + .0222) / .0013) ** 2) * ss(.013, .010, np.abs(X)) - .0012 * np.exp(-(((X + .0025) % .005 - .0025) / .0009) ** 2) * ss(-.0165, -.0180, Z) * ss(-.0285, -.027, Z) * ss(.011, .009, np.abs(X)) - .0045 * np.exp(-(((np.abs(X) - .0165) / .006) ** 2 + ((Z + .0190) / .006) ** 2))
    sk[:, 1] -= d_ * front; e = c[-1] + [0, 0, -.026]; b = on(e[0], e[2], 0); e[1] = min(e[1], b[1] - .021); setco(o, sk + e); o.data.materials.append(mat('bone')); keep.append(o.name); ends['skull' + name] = e
    for p in o.data.polygons: p.use_smooth = True
# --- shoes with the lower leg
for s, k in (('.L', 1), ('.R', -1)):
    me = body.data.copy(); o = bpy.data.objects.new('Shoe' + s, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > .30 or f.calc_center_median().x * k < 0], context='FACES'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(me); bm.free(); o.vertex_groups.clear()
    apply(o, 'DISPLACE', strength=.011, mid_level=0); apply(o, 'REMESH', mode='VOXEL', voxel_size=.006); apply(o, 'SMOOTH', factor=.5, iterations=14); q = coords(o); q[:, 2] = np.maximum(q[:, 2], 0) ; q[:, 2] = np.where(q[:, 2] < .012, q[:, 2] * .5, q[:, 2]); setco(o, q); o.data.materials.clear(); o.data.materials.append(mat('shoe')); o.data.materials.append(mat('sole'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = int(p.center.z < .010)
    keep.append('Shoe' + s); print('SHOE', coords(o).min(0).round(3), coords(o).max(0).round(3))
np.savez(P / 'work/robe_lines.npz', ring=ring, knot=kn, **{k: v for k, v in ends.items()}, sleeveL=SIZE['.L'], sleeveR=SIZE['.R'])
save('robe', keep); print('ROBE', len(keep))
