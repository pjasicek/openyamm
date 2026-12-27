"""Step 1c: the dress with its cord, the collar, the front cloth and the shoes (sprites sa0 to sa4, na0). Detailed surfaces and the game mesh of each part come from the same functions, the game mesh
from fewer rows and columns. Writes work/high_garments.npz, work/low_garments.npz and work/lines.npz."""
exec(open(__file__.replace('garments.py', 'helpers.py')).read())
sys.path.insert(0, str(P / 'scripts')); from interp import CubicSpline, PchipInterpolator, gaussian_filter1d, maximum_filter1d, near
HI, LO = {}, {}
def tris(R, C, close, o=0):
    c = np.arange(C if close else C - 1); r, c = np.meshgrid(np.arange(R - 1), c, indexing='ij'); d = (c + 1) % C
    a, b, e, f = (r * C + c).ravel(), (r * C + d).ravel(), ((r + 1) * C + d).ravel(), ((r + 1) * C + c).ravel(); return np.r_[np.c_[a, f, e], np.c_[a, e, b]] + o
def put(D, name, v, f, m):
    v = np.asarray(v, float).reshape(-1, 3); f = np.asarray(f, int).reshape(-1, 3); m = np.array([m] * len(f)) if isinstance(m, str) else np.asarray(m)
    D[name + '|v'], D[name + '|f'], D[name + '|m'], D[name + '|c'] = v, f, m, np.array([COL[x] for x in m]).reshape(-1, 3)
def outward(v, f, c):
    """Turns the sheet so that its faces look away from the point (or line of points) c."""
    t = np.asarray(v).reshape(-1, 3)[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return f if (n * (t.mean(1) - c)).sum() > 0 else f[:, ::-1]
def nrm(G, close):
    a = np.roll(G, -1, 1) - np.roll(G, 1, 1) if close else np.gradient(G, axis=1); m = np.cross(a, np.gradient(G, axis=0)); return m / (np.linalg.norm(m, axis=2)[..., None] + 1e-12)
# ---------------------------------------------------------------- the skirt: many narrow pleats from the cord to the floor, a straight fall that spreads over the last hand's breadth
NP = 26; CY = -.043; rng = np.random.default_rng(11); PW = np.cumsum(rng.uniform(.80, 1.22, NP)); PW = np.r_[0, PW] / PW[-1]; PA = rng.uniform(.75, 1.3, NP); PA = np.r_[PA, PA[0]]; ph = rng.uniform(0, 6.28, 4)
ZW, ZH = 1.112, .010; ZK = [.010, .06, .12, .25, .47, .75, .95, 1.06, 1.14]
hx = PchipInterpolator(ZK, [.340, .284, .252, .219, .196, .180, .168, .154, .150]); yf = PchipInterpolator(ZK, [-.325, -.272, -.242, -.212, -.190, -.176, -.166, -.154, -.146]); yb = PchipInterpolator(ZK, [.365, .296, .252, .206, .172, .150, .124, .082, .060])
def skirt(u, z):
    """u: share of the way round (0 = front middle, .25 = his left), z: height."""
    v = np.clip((ZW - z) / (ZW - ZH), 0, 1); q = u + .006 * np.sin(2 * np.pi * u * 2 + ph[0] + 2.2 * v) * v; k = np.interp(q % 1., PW, np.arange(NP + 1)); amp = np.interp(k, np.arange(NP + 1), PA); f = np.cos(2 * np.pi * k)
    th = 2 * np.pi * u; sx, cx = np.sin(th), np.cos(th); a, yF, yB = hx(z), yf(z), yb(z); cy = (yF + yB) / 2; b = (yB - yF) / 2; r = 1 / np.sqrt((sx / a) ** 2 + (cx / b) ** 2); big = .006 * np.sin(3 * th + ph[1]) + .005 * np.sin(5 * th + ph[2] + 2 * v)      # broad uneven fall
    wide = .0100 * np.sin(7 * th + ph[1]) + .0100 * np.sin(10 * th + ph[2] + .8 * np.sin(th)) + .008 * np.sin(4 * th + ph[3]); r = r + wide * ss(.52, 1, v) + (1 - ss(.55, 1., v) * (.62 + .26 * np.sin(5 * th + ph[0]))) * amp * (np.where(f > 0, np.abs(f) ** .8, -np.abs(f) ** .7) * (.0042 + .0190 * v ** .75)) + big * v ** 1.3; zz = z + (.006 * f * amp + .004 * np.sin(2 * th + ph[3])) * v ** 6; return np.stack([sx * r, cy - cx * r, np.maximum(zz, .004)], -1)
def skirt_cols():
    """Crest and both foot points of every pleat; behind, under the mantle, crest and trough only."""
    k = np.arange(NP); m = np.interp(k + .5, np.arange(NP + 1), PW); b = (m > .27) & (m < .73); return np.sort(np.interp(np.r_[k, k[~b] + .36, k[~b] + .64, k[b] + .5], np.arange(NP + 1), PW)) % 1.
zl = np.array([1.128, 1.085, 1.03, .95, .85, .73, .60, .46, .32, .20, .11, .05, ZH]); U, Z = np.meshgrid(skirt_cols(), zl); G = skirt(U, Z); R, C_ = G.shape[:2]
axis = lambda v, f: np.c_[np.zeros(len(f)), np.full(len(f), CY), np.asarray(v).reshape(-1, 3)[f][:, :, 2].mean(1)]
f = tris(R, C_, True); f = outward(G, f, axis(G, f)); n = nrm(G, True); n *= np.sign((n * (G - [0, CY, 0]) * [1, 1, 0]).sum()); lr = [6, 7, 8, 9, 10, 11, 12]
I = G[lr] - n[lr] * np.array([.005, .005, .005, .005, .004, .0035, .0])[:, None, None]; I[-1] = G[-1]      # lining: the cloth's own points turned round, from the thighs to the hem, closed by a dark ceiling up there, where the ring stays round in every step
V_ = np.vstack([G.reshape(-1, 3), I.reshape(-1, 3), I[0].mean(0) + [0, 0, .09]]); o = R * C_; fi = tris(len(lr), C_, True, o); fi = outward(V_, fi, axis(V_, fi))[:, ::-1]; c = len(V_) - 1; ce = np.array([(o + (a + 1) % C_, o + a, c) for a in range(C_)])
nz = np.cross(V_[ce[0, 1]] - V_[ce[0, 0]], V_[ce[0, 2]] - V_[ce[0, 0]])[2]; ce = ce if nz < 0 else ce[:, ::-1]
put(LO, 'Skirt', G, f, 'dress'); put(LO, 'SkirtIn', V_[o:], np.r_[fi, ce] - o, ['dressin'] * len(fi) + ['dark'] * len(ce)); np.savez(P / 'work/skirt_grid.npz', u=skirt_cols(), z=zl)
U, Z = np.meshgrid(np.arange(624) / 624, np.r_[np.linspace(1.128, .06, 150), np.linspace(.055, ZH, 12)]); H = skirt(U, Z); f = tris(162, 624, True); q_ = U + .006 * np.sin(2 * np.pi * U * 2 + ph[0] + 2.2 * (ZW - Z) / (ZW - ZH)) * np.clip((ZW - Z) / (ZW - ZH), 0, 1); k_ = np.interp(q_ % 1., PW, np.arange(NP + 1)); nH = nrm(H, True); nH *= np.sign((nH * (H - [0, CY, 0]) * [1, 1, 0]).sum()); H = H + nH * ((-.0050 * np.exp(-((k_ % 1. - .5) / .085) ** 2) + .0012 * np.cos(6 * np.pi * k_)) * ss(ZH, ZH + .02, Z))[..., None]      # the grooves between the pleats are pressed in, small folds beside them
put(HI, 'Skirt', H, outward(H, f, axis(H, f)), 'dress')
# ---------------------------------------------------------------- the bodice: the body's own trunk, 9 mm out, edges tucked into the skin at the arm holes, the neck line standing 4 mm proud
me = body.data.copy(); o_ = bpy.data.objects.new('Bodice', me); sc.collection.objects.link(o_); bm = bmesh.new(); bm.from_mesh(me)
def clip(co, no): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True)
for k in (1, -1): clip((k * .176, -.02, 1.40), (k, 0, -.05))
clip((0, -.09, 1.502), (0, -.30, 1)); clip((0, 0, 1.085), (0, 0, -1))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); apply(o_, 'SUBSURF', levels=2)
bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bo = [v.index for v in bm.verts if v.is_boundary]; bv = np.array([v.co[:] for v in bm.verts]); N_ = np.array([v.normal[:] for v in bm.verts]); bm.free(); B_ = bv[bo]; B_ = B_[B_[:, 2] > 1.13]
dist = near(bv, B_); w = ss(0, .022, dist); nk_ = (np.abs(bv[:, 0]) < .115) & (bv[:, 2] > 1.44); w = np.where(nk_, .60 + .40 * w, w); blouse = .010 * np.exp(-((bv[:, 2] - 1.150) / .028) ** 2); setco(o_, bv + N_ * (-.003 + w * (.012 + blouse))[:, None])      # a little cloth falls over the cord
apply(o_, 'SMOOTH', factor=.5, iterations=6); vv = coords(o_); k = ss(1.20, 1.11, vv[:, 2])                        # down to the waist it takes the skirt's own line
an = np.arctan2(vv[:, 0], -(vv[:, 1] - CY)); tgt = skirt((an / 2 / np.pi) % 1., np.full(len(an), 1.11)); r1 = np.hypot(tgt[:, 0], tgt[:, 1] - CY) + .004; r0 = np.hypot(vv[:, 0], vv[:, 1] - CY); r = r0 * (1 - k) + r1 * k; vv[:, 0] *= r / r0; vv[:, 1] = CY + (vv[:, 1] - CY) * r / r0; setco(o_, vv)
def tri_of(o): o.data.calc_loop_triangles(); return coords(o), np.array([t.vertices[:] for t in o.data.loop_triangles])
def dec(o, n, dens=None, sym_=False):
    o.data.calc_loop_triangles(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(o.data.loop_triangles); m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o
    if dens: m.use_symmetry = sym_; m.symmetry_axis = 'X'; g = o.vertex_groups.new(name='d'); [g.add([i], float(dens(c_)), 'REPLACE') for i, c_ in enumerate(coords(o))]; m.vertex_group = 'd'; m.invert_vertex_group = True; m.vertex_group_factor = .5
    else: m.use_symmetry = True; m.symmetry_axis = 'X'
    bpy.ops.object.modifier_apply(modifier='d')
gx, gz = np.linspace(-.20, .20, 81), np.linspace(1.06, 1.54, 97); vv = coords(o_); tr = BVHTree.FromObject(o_, bpy.context.evaluated_depsgraph_get()); wb = ss(.012, .050, near(vv, B_)) * ss(1.115, 1.17, vv[:, 2]) * ss(.150, .115, np.abs(vv[:, 0]))
for sd in (-1, 1):                                          # cloth, not skin: breast and shoulder blades smoothed over the muscles
    M = np.array([[(lambda h: h[0].y if h[0] else np.nan)(tr.ray_cast(Vector((x, sd * .6, z)), Vector((0, -sd, 0)))) for x in gx] for z in gz]); ok = ~np.isnan(M); fill = np.where(ok, M, 0.); g1 = lambda a: np.array([gaussian_filter1d(r, 5, mode='nearest') for r in a]); g_ = lambda a: g1(g1(a).T).T; S_ = g_(fill) / np.maximum(g_(ok * 1.), 1e-3) + sd * .004
    ii, jj = np.clip((vv[:, 2] - gz[0]) / (gz[1] - gz[0]), 0, 95.99), np.clip((vv[:, 0] - gx[0]) / (gx[1] - gx[0]), 0, 79.99); a, b = ii.astype(int), jj.astype(int); p, q = ii - a, jj - b; T = S_[a, b] * (1 - p) * (1 - q) + S_[a + 1, b] * p * (1 - q) + S_[a, b + 1] * (1 - p) * q + S_[a + 1, b + 1] * p * q; m = (vv[:, 1] - .005) * sd > .03; w = wb * m; vv[:, 1] += w * (T - vv[:, 1])
setco(o_, vv); v, f = tri_of(o_); an = np.arctan2(v[:, 0], -(v[:, 1] - CY)) / 2 / np.pi; k = np.interp(an % 1., PW, np.arange(NP + 1)); hv = v + normals(o_) * ((.0030 * np.cos(2 * np.pi * k) - .0030 * np.exp(-((k % 1. - .5) / .11) ** 2)) * ss(.002, .020, near(v, B_)))[:, None]; put(HI, 'Bodice', hv, f, 'dress')      # the skirt's pleats run on up over the breast (detailed mesh)
dec(o_, 500, lambda c: .90 if c[2] > 1.485 and abs(c[0]) < .11 else .28, True); v, f = tri_of(o_); put(LO, 'Bodice', v, f, 'dress')
# ---------------------------------------------------------------- the collar: high, wide open in front with two long points, its back running down into the wedge between the mantle's halves
t = [-1, -.72, -.40, 0, .40, .72, 1]; sym = lambda a: np.array([[-x, y, z] for x, y, z in a[:0:-1]] + [list(q) for q in a])
BOT = CubicSpline(t, sym([(0, .082, 1.450), (.062, .064, 1.478), (.092, .014, 1.496), (.091, -.026, 1.484)])); TOP = CubicSpline(t, sym([(0, .165, 1.590), (.112, .146, 1.598), (.176, .082, 1.610), (.210, .010, 1.630)]))
def collar(p, s):
    B_, T_ = BOT(p), TOP(p); d = T_ - B_; L = np.linalg.norm(d, axis=-1, keepdims=True); w_ = np.abs(p)[..., None] ** 2; T0 = np.array([0, 0, 1.]) * L * (.75 - .50 * w_) + d * np.array([1, 1, 0.]) * (.35 + .95 * w_);      # the front wings lean out early: the jaw needs the room when he turns his head
    T1 = d * 1.05 + (d * [1, 1, 0]) * .45; s = s[..., None]
    G = (2 * s ** 3 - 3 * s ** 2 + 1) * B_ + (s ** 3 - 2 * s ** 2 + s) * T0 + (3 * s ** 2 - 2 * s ** 3) * T_ + (s ** 3 - s ** 2) * T1; return G + np.array([0, 0, 1.]) * (.0035 * np.sin(9 * p[..., None] + 1) * s ** 3)      # the edge is not ruler straight
def shell(p, s, th=.0055, roll=.0045):
    """Outer sheet, a round pale edge, inner sheet."""
    P_, S_ = np.meshgrid(p, s); O_ = collar(P_, S_); n = nrm(O_, False); n *= np.sign((n * (O_ - np.array([0, 0, 1.55])) * [1, 1, 0]).sum()); In = O_ - n * th; e = O_[-1] - O_[-2]; e /= np.linalg.norm(e, axis=1)[:, None]
    return O_, In, n, np.array([O_[-1] + n[-1] * roll * .55, O_[-1] + e * roll * 1.5 - n[-1] * th * .5, In[-1] - n[-1] * roll * .55])
for D, p, s in ((LO, np.linspace(-1, 1, 21), np.array([0, .30, .62, 1.])), (HI, np.linspace(-1, 1, 361), np.linspace(0, 1, 90))):
    O_, In, n, E_ = shell(p, s); q = np.concatenate([O_, E_, In[::-1]]); R, C_ = q.shape[:2]; f = tris(R, C_, False); kr = len(s); row = f.min(1) // C_; mt = np.where((row >= kr - 1) & (row < kr + 3), 'edge', 'dress'); t_ = q.reshape(-1, 3)[f[0]]; f = f if np.cross(t_[1] - t_[0], t_[2] - t_[0]) @ n[0, 0] > 0 else f[:, ::-1]
    caps = []
    for c0, nb in ((0, 3), (C_ - 1, C_ - 4)):              # the front borders: strips between outer and inner sheet
        a = [r * C_ + c0 for r in range(R)]; i, j = 0, R - 1; cc = []
        while j - i > 1: cc += [(a[i], a[i + 1], a[j])] + ([(a[i + 1], a[j - 1], a[j])] if j - i > 2 else []); i += 1; j -= 1
        t_ = q.reshape(-1, 3)[np.array(cc)]; nn_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]).sum(0); caps += cc if nn_ @ (q[0, c0] - q[0, nb]) > 0 else [x[::-1] for x in cc]
    put(D, 'Collar', q, np.r_[f, caps], list(mt) + ['edge'] * len(caps))
# ---------------------------------------------------------------- the cord: a thin twisted ring where bodice and skirt meet
th = np.arange(600) / 600; ring = skirt(th, np.full(600, ZW - .004)); d = ring - [0, CY, 0]; d[:, 2] = 0; d /= np.linalg.norm(d, axis=1)[:, None]; r_ = np.hypot(ring[:, 0], ring[:, 1] - CY); r_ = gaussian_filter1d(maximum_filter1d(r_, 25, mode='wrap'), 12, mode='wrap') + .0075
ring = np.c_[d[:, 0] * r_, CY + d[:, 1] * r_, np.full(600, ZW - .004) + .003 * np.cos(2 * np.pi * th)]
def rope(c, rad, S, lay=.030, strands=2, tw=.22):
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.tile([0, 0, 1.], (len(c), 1)); n -= t * (n * t).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; tot = L[-1] + np.linalg.norm(c[0] - c[-1])
    nt = round(tot / lay / strands); a = np.linspace(0, 2 * np.pi, S, endpoint=False); r = rad * (1 + tw * (np.abs(np.cos(strands / 2 * (a[None] - 2 * np.pi * nt * (L / tot)[:, None]))) - .65)); return c[:, None] + n[:, None] * (np.cos(a)[None] * r)[..., None] + b[:, None] * (np.sin(a)[None] * r)[..., None]
def closed(D, name, G, m, c): R, C_ = G.shape[:2]; f = tris(R + 1, C_, True) % (R * C_); t = G.reshape(-1, 3)[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); s_ = (n * (t.mean(1) - np.repeat(c, C_, 0)[f[:, 0]])).sum(); put(D, name, G, f if s_ > 0 else f[:, ::-1], m)
closed(HI, 'Cord', rope(ring, .0088, 24), 'cord', ring); i = np.arange(34) * 600 // 34; closed(LO, 'Cord', rope(ring[i], .0088, 4, tw=0), 'cord', ring[i])
# ---------------------------------------------------------------- the front cloth: a pointed green band over two cream strips over two short green ones, a cream tab on top
def front_y(x, z):
    """The skirt's crests as a smooth front, so that the strips lie on the pleats and not in them."""
    best = np.full(np.shape(x), 9.)
    for dx in np.linspace(-.022, .022, 9): u = np.clip(np.arctan2(np.asarray(x) + dx, -(yf(z) - CY)) / 2 / np.pi, -.2, .2); best = np.minimum(best, skirt(u % 1., np.asarray(z, float))[..., 1])
    return best
STR = {'FrontC': (1, 0, .029, .047, 1.112, .475, .0135, 'green', True), 'FrontW': (2, .0475, .019, .0270, 1.112, .595, .0110, 'cream', False), 'FrontG': (2, .074, .011, .0140, 1.112, .777, .0045, 'green', False), 'FrontT': (1, 0, .022, .024, 1.110, 1.040, .0185, 'cream', False)}
XB = {'FrontC': 0, 'FrontW': .0720, 'FrontG': .0860, 'FrontT': 0}
def strip(x0, x1, w0, w1, z0, z1, off, point, nr, nc, sd):
    s = np.linspace(0, 1, nr); S_, A_ = np.meshgrid(s, np.linspace(-1, 1, nc), indexing='ij'); z = z0 + (z1 - z0) * S_; wd = w0 + (w1 - w0) * S_ ** .8
    if point:                                              # straight sides, then the point
        sp = .885; zt = z0 + (z1 - z0) * sp; e = np.clip((S_ - s[-2]) / (1 - s[-2]), 0, 1) if nr < 20 else np.clip((S_ - sp) / (1 - sp), 0, 1); q = np.clip(S_ / (s[-2] if nr < 20 else sp), 0, 1); wd = w0 + (w1 - w0) * q ** .8; z = z0 + (zt - z0) * q + (z1 - zt) * e * (1 - np.abs(A_))
    x = sd * (x0 + (x1 - x0) * S_) + A_ * wd; y = front_y(x, z) - off
    for _ in range(4): y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
    return np.stack([x, y, z], -1)
hv_, hf_, hm_, o = [], [], [], 0                           # the detailed cloth: the strips as thin layers over each other
for nme, (k, x0, w0, w1, z0, z1, off, m, pt) in STR.items():
    for sd in ((1,) if k == 1 else (1, -1)):
        nr, nc = 160, 33; G = strip(x0, XB[nme], w0, w1, z0, z1, dict(FrontC=.0150, FrontW=.0115, FrontG=.0080, FrontT=.0175)[nme], pt, nr, nc, sd); f = tris(nr, nc, False); t_ = G.reshape(-1, 3)[f[0]]; f = f if np.cross(t_[1] - t_[0], t_[2] - t_[0])[1] < 0 else f[:, ::-1]; n_ = nr * nc
        V_ = np.vstack([G.reshape(-1, 3), G.reshape(-1, 3) + [0, .0030, 0]]); e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; key = e[:, 0] * 10 ** 6 + e[:, 1]; a, b = e[~np.isin(key, e[:, 1] * 10 ** 6 + e[:, 0])].T; F_ = np.r_[f, f[:, ::-1] + n_, np.c_[b, a, a + n_], np.c_[b, a + n_, b + n_]]; hv_.append(V_); hf_.append(F_ + o); hm_ += [m] * len(F_); o += len(V_)
STUD = [(0, .985, .0040), (0, .945, .0048), (0, .900, .0056), (0, .850, .0066), (0, .798, .0076)] + [(sd * .0145, z_, r_) for z_, r_ in ((.744, .0070), (.700, .0078), (.652, .0086), (.602, .0092)) for sd in (1, -1)] + [(0, .548, .0098)]      # gold studs, growing towards the point (sprite ab0, fc0)
for x_, z_, r_ in STUD:
    a_ = np.arange(24) * np.pi / 12; rr = np.array([1.0, .93, .74, .42, 0.]); hh = np.array([-.001, .0012, .0024, .0033, .0036]); gx_ = x_ + r_ * rr[:, None] * np.sin(a_); gz_ = z_ - 1.25 * r_ * rr[:, None] * np.cos(a_); gy_ = np.interp(gz_, np.linspace(.44, 1.12, 60), np.min([gaussian_filter1d(front_y(np.full(60, x_ + e_), np.linspace(.44, 1.12, 60)), 1.) for e_ in (-r_, 0, r_)], 0)) - .0157 - hh[:, None]
    G_ = np.stack([gx_, gy_, gz_], -1); f_ = tris(5, 24, True); t_ = G_.reshape(-1, 3)[f_[0]]; f_ = f_ if np.cross(t_[1] - t_[0], t_[2] - t_[0])[1] < 0 else f_[:, ::-1]; hv_.append(G_.reshape(-1, 3)); hf_.append(f_ + o); hm_ += ['stud'] * len(f_); o += 120
np.savez(P / 'work/studs.npz', stud=np.array(STUD)); put(HI, 'Front', np.vstack(hv_), np.vstack(hf_), hm_)
# the game's: ONE sheet in the outline of all of them, columns along the borders of the strips, three hems at three heights; the strips are painted
ZF = np.array([1.112, 1.062, 1.000, .930, .855, .777, .690, .595, .548, .475]); wC = lambda z: .029 + .018 * np.clip((1.112 - z) / .564, 0, 1) ** .8
def edge(n, z): _, x0, w0, w1, z0, z1, *_ = STR[n]; q = np.clip((z0 - z) / (z0 - z1), 0, 1); return x0 + (XB[n] - x0) * q + w0 + (w1 - w0) * q ** .8
XF = np.array([[-edge('FrontG', z), -edge('FrontW', z), -wC(z), 0, wC(z), edge('FrontW', z), edge('FrontG', z)] for z in ZF]); ok_ = np.array([[(abs(c - 3) < 3 or z >= .776) and (abs(c - 3) < 2 or z >= .594) and (c == 3 or z >= .54) for c in range(7)] for z in ZF]); Z_ = np.repeat(ZF[:, None], 7, 1); XF[~ok_] = 0
Y_ = front_y(XF, Z_) - .0125; Y0 = Y_.copy()
for r in range(1, len(ZF) - 1): c = ok_[r + 1] & ok_[r]; Y_[r, c] = (Y0[r - 1, c] + 2 * Y0[r, c] + Y0[r + 1, c]) / 4
Y_[1:] = np.minimum(Y_[1:], Y0[1:] + .002); IDF = -np.ones(ok_.shape, int); IDF[ok_] = np.arange(ok_.sum()); G = np.stack([XF, Y_, Z_], -1)[ok_]; f, m = [], []
for r in range(len(ZF) - 1):
    for c in range(6):
        q = [IDF[r, c], IDF[r + 1, c], IDF[r + 1, c + 1], IDF[r, c + 1]]; t = [x for x in ([[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if c < 3 else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]) if min(x) >= 0 and (min(q) >= 0 or r == len(ZF) - 2)]; f += t; m += [('green', 'cream', 'green', 'green', 'cream', 'green')[c]] * len(t)
f = np.array(f); t_ = G[f[0]]; f = f if np.cross(t_[1] - t_[0], t_[2] - t_[0])[1] < 0 else f[:, ::-1]; n_ = len(G); e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; key = e[:, 0] * 10 ** 6 + e[:, 1]; k_ = ~np.isin(key, e[:, 1] * 10 ** 6 + e[:, 0]); a, b = e[k_].T; mw = np.tile(m, 3)[k_]
put(LO, 'Front', np.vstack([G, G + [0, .0030, 0]]), np.r_[f, f[:, ::-1] + n_, np.c_[b, a, a + n_], np.c_[b, a + n_, b + n_]], m + m + list(mw) * 2); np.savez(P / 'work/front_grid.npz', ids=IDF)
# ---------------------------------------------------------------- shoes with the lower leg
for s, k in (('.L', 1), ('.R', -1)):
    me = body.data.copy(); o = bpy.data.objects.new('Shoe' + s, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > .30 or f.calc_center_median().x * k < 0], context='FACES'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(me); bm.free(); o.vertex_groups.clear()
    apply(o, 'DISPLACE', strength=.011, mid_level=0); apply(o, 'REMESH', mode='VOXEL', voxel_size=.006); apply(o, 'SMOOTH', factor=.5, iterations=14); q = coords(o); zb = np.arange(.12, .32, .01); cb = np.array([np.mean([q[np.abs(q[:, 2] - z) < .008].min(0), q[np.abs(q[:, 2] - z) < .008].max(0)], 0)[:2] if (np.abs(q[:, 2] - z) < .008).any() else [np.nan] * 2 for z in zb]); ok = ~np.isnan(cb[:, 0]); ax = np.stack([np.interp(q[:, 2], zb[ok], cb[ok, i]) for i in (0, 1)], 1); d = q[:, :2] - ax; r = np.linalg.norm(d, axis=1); lim = np.interp(q[:, 2], [.12, .15, .30], [.075, .056, .050]); q[:, :2] = np.where((q[:, 2] > .12)[:, None], ax + d * np.minimum(1, lim / np.maximum(r, 1e-6))[:, None], q[:, :2])      # a slim shaft: nobody sees the shin, and a wide one would push through the dress
    q[:, 2] = np.maximum(q[:, 2], 0); q[:, 2] = np.where(q[:, 2] < .012, q[:, 2] * .5, q[:, 2]); setco(o, q); v, f = tri_of(o); put(HI, 'Shoe' + s, v, f, 'shoe')
    bm = bmesh.new(); bm.from_mesh(o.data); clip((0, 0, .215), (0, 0, 1)); bm.to_mesh(o.data); bm.free(); dec(o, 118, lambda c: .1 if c[2] > .10 else .75); v, f = tri_of(o); put(LO, 'Shoe' + s, v, f, 'shoe')
np.savez(P / 'work/lines.npz', ring=ring, cy=CY, zw=ZW, hx=hx(zl), yf=yf(zl), yb=yb(zl), z=zl); np.savez(P / 'work/high_garments.npz', **HI); np.savez(P / 'work/low_garments.npz', **LO); print('LOW', {k[:-2]: len(v) for k, v in LO.items() if k.endswith('|f')}, 'sum', sum(len(v) for k, v in LO.items() if k.endswith('|f')))
