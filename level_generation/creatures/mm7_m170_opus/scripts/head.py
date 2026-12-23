"""Step 1d: face and neck, eyes, golden band with the moon on its stem, pleated cap, hair. Detailed surfaces. Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ = (eL[2] + eR[2]) / 2; co = np.array([v.co[:] for v in body.data.vertices]); hd = co[co[:, 2] > EZ - .02]; C = np.array([0, (hd[:, 1].min() + .012 + hd[:, 1].max()) / 2, 0]); print('EYES', eL, 'crown', hd[:, 2].max(), 'C', C)
S = 240; az = np.linspace(0, 2 * math.pi, S, endpoint=False); DIR = np.c_[np.sin(az), -np.cos(az), 0 * az]                  # 0 = front, 90 = his left
def outline(z, harm=7, z_at=None):
    r = np.empty(S)
    for i, d in enumerate(DIR):
        zz = z if np.isscalar(z) else z[i]; h = BV.ray_cast(Vector(C + d * .25 + [0, 0, zz]), Vector(-d)); r[i] = .25 - h[3] if h[0] else np.nan
    r = np.where(np.isnan(r), np.nanmean(r), r); F = np.fft.rfft(r); F[harm:] = 0; return np.fft.irfft(F, S)
# ---- skin: face and neck, a little under the collar; ears go under the hair
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (abs(f.calc_center_median().x) < .17 and f.calc_center_median().z > 1.49 and (f.calc_center_median().z > 1.52 or abs(f.calc_center_median().x) < .12))], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; me.materials.clear(); me.materials.append(mat('skin'))
for p in me.polygons: p.use_smooth = True; p.material_index = 0
v = np.array([p.co[:] for p in me.vertices]); n = np.array([p.normal[:] for p in me.vertices]); x, y, z = v.T; ax = abs(x)
# fine lines of an old, dry face: brow, nose root, corners of the mouth, throat
d = np.zeros(len(v)); fr = ss(-.075, -.11, y)
d += -.0007 * fr * np.exp(-((ax - .010) / .0028) ** 2) * ss(EZ + .004, EZ + .014, z) * ss(EZ + .040, EZ + .026, z) * (n[:, 1] < -.3)
nk = ss(1.655, 1.63, z) * (y < -.0); d += .0016 * nk * (np.exp(-((ax - .022) / .007) ** 2) - .5 * np.exp(-(ax / .012) ** 2))
me.vertices.foreach_set('co', (v + n * d[:, None]).ravel()); me.update()
# eyeballs behind the lids
def front(x, z): h = BV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); return -.5 + h[3]
for s, e in (('.L', eL), ('.R', eR)):
    q_ = (v + n * d[:, None]) - e; ds = np.linalg.norm(q_, axis=1); lid = (ds < .022) & (q_[:, 1] < -.5 * ds); r = float(np.percentile(ds[lid], .6)) - .0004; print('eye radius', s, round(r * 1000, 2), 'mm, lids', int(lid.sum())); th = np.linspace(0, math.pi, 21); a = np.linspace(0, 2 * math.pi, 32, endpoint=False); c0 = np.array(e); vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(32, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye')); print('eye front', c0)
# ---- golden band
B0 = EZ + .024 - .004 * np.cos(az) * -1; tilt = lambda y_: np.interp(y_, [-.15, .11], [0, -.010]); r0 = outline(EZ + .040, 6) + .0075; Yr = C[1] + DIR[:, 1] * r0; zb = EZ + .023 + tilt(Yr); up_ = .012 * np.exp(-(np.minimum(az, 2 * math.pi - az) / .16) ** 2); HB = .062
prof = spline([(-.03, .0005, 0), (0, .0010, 0), (.0, .0060, 0), (.004, .0085, 0), (.0085, .0080, 0), (.0110, .0040, 0), (.013, .0030, 1), (.030, .0034, 1), (.046, .0042, 1), (.0485, .0050, 0), (.052, .0092, 0), (.057, .0100, 0), (.062, .0070, 0), (.0625, .0012, 0), (.05, .0005, 0)][1:], 90); rows = []
flute = .0034 * np.abs(np.sin(az * 16)) ** .6 - .0006
for name_, fk in (('Band', 1), ('Band_plain', 0)):
  rows = []
  for h, off, fl in prof: rows.append(C + DIR * (r0 + off + (flute if fk else .0014) * np.clip(fl, 0, 1) + .012 * (h / HB) * .35)[:, None] + np.c_[0 * az, 0 * az, zb + h * (1 + up_ / HB * 1.0) - .004 * (up_ / .012) * (1 - h / HB)])
  v_, f = grid(np.array(rows), close_v=True); fix(obj(name_, v_, f, 'gold'))
ztop = zb + HB; YF = C[1] - r0[0] - .012; print('band', zb.min(), ztop.max(), 'front y', YF)
# front plate, stem and moon
fz = zb[0]; k = np.linspace(0, 1, 60); c = np.c_[0 * k, YF - .002 + np.interp(k, [0, .4, .75, 1], [.004, -.002, -.010, -.012]) , fz - .006 + k * .138]; w = np.interp(k, [0, .05, .12, .40, .52, .8, 1], [.0035, .0085, .0110, .0085, .0046, .0036, .0036]); a = np.linspace(0, 2 * math.pi, 24, endpoint=False)
rows = np.array([c[i] + np.outer(np.cos(a) * w[i], (1, 0, 0)) + np.outer(np.sin(a) * min(w[i], .0052), (0, 1, 0)) for i in range(60)]); vv, f = grid(rows, cap0=True, cap1=True); fix(obj('Stem', vv, f, 'gold'))
top = c[-1]; q = np.linspace(-1, 1, 70); an = -math.pi / 2 + q * math.radians(142); R = .0265; cc = top + [0, 0, R - .001] + np.c_[np.cos(an) * R, 0 * q, np.sin(an) * R]; w = .0068 * (1 - np.abs(q) ** 2.4) + .0009; ins = -np.c_[np.cos(an), 0 * q, np.sin(an)]
rows = np.array([cc[i] + np.outer(np.cos(a) * w[i], ins[i]) + ins[i] * w[i] * .4 + np.outer(np.sin(a) * min(w[i], .0046), (0, 1, 0)) for i in range(70)]); vv, f = grid(rows, cap0=True, cap1=True); fix(obj('Moon', vv, f, 'gold'))
vv, f = grid(np.array([top + [0, 0, -.004] + np.c_[np.cos(a) * math.sin(t) * .0075, np.sin(a) * math.sin(t) * .0062, np.full(24, math.cos(t) * .0070)] for t in np.linspace(0, math.pi, 14)[1:-1]]), cap0=True, cap1=True); fix(obj('Moon_knop', vv, f, 'gold'))
# ---- cap: pleated cloth of gold, puffs laid one behind the other, high at the back
rr = r0 - .0035; bx = lambda y_: np.interp(y_, *zip(*sorted(zip((C[1] + DIR[:S // 2 + 1, 1] * rr[:S // 2 + 1]).tolist(), (np.abs(DIR[:S // 2 + 1, 0]) * rr[:S // 2 + 1]).tolist())))); yf, ybk = C[1] - rr[0], C[1] + rr[S // 2]; zt = lambda y_: EZ + .023 + tilt(y_) + HB - .024
M, T = 190, 120; s = np.linspace(0, 1, M); sil = spline([(yf, 0, 0), (yf + .010, .020, 0), (yf + .038, .036, 0), (yf + .078, .058, 0), (yf + .115, .092, 0), (yf + .155, .122, 0), (yf + .190, .122, 0), (ybk + .012, .092, 0), (ybk + .016, .045, 0), (ybk, 0, 0)], M)[:, :2]; NP = 8
puff = np.abs(np.sin(np.pi * NP * s)) ** .62; t = np.linspace(0, math.pi, T); rows = np.zeros((M, T, 3)); base = yf + (ybk - yf) * (s * .98 + .01)
for i in range(M):
    wx = max(bx(base[i]), .004); b = np.array([0, base[i], zt(base[i])]); tp = np.array([0, sil[i, 0], zt(sil[i, 0]) + sil[i, 1] + .016]); lift = np.sin(t) ** .80; bul = (.0165 * (puff[i] - .5) + .002) * ss(.06, .34, np.sin(t)) * ss(0, .04, s[i]) * ss(1, .96, s[i]); belly = 1 + .13 * np.sin(2 * t) ** 2 * ss(.1, .6, s[i])
    p = b + np.outer(np.cos(t) * wx * belly, (1, 0, 0)) + np.outer(lift, tp - b); outd = p - np.array([0, C[1] + .01, zt(0) + .01]); outd /= np.linalg.norm(outd, axis=1)[:, None]; cr = .0012 * np.sin(np.cos(t) * 26 + 5 * np.sin(9 * s[i]) + i * .05) * puff[i] * np.sin(t); rows[i] = p + outd * (bul + cr)[:, None]
for _ in range(1): rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4
rc = rows - C; rh = np.hypot(rc[..., 0], rc[..., 1]); ra = np.interp(np.arctan2(rc[..., 0], -rc[..., 1]) % (2 * math.pi), az, r0, period=2 * math.pi); lowc = ss(.012, .002, rows[..., 2] - (zt(rows[..., 1]) + .024)); rows[..., :2] = C[:2] + rc[..., :2] * (1 - lowc * (1 - np.minimum(1, (ra - .003) / np.maximum(rh, 1e-6))))[..., None]
vv, f = grid(rows, close_u=False); fix(obj('Cap', vv, f, 'cap'))
# ---- hair: one crimped mass close to the head; its front edges turn into the skin, its uneven lower edge lies on the collar and is closed towards the neck
Hn, V = 480, 170; w1 = np.linspace(-1, 1, Hn); zt_ = EZ + .034; Z = np.linspace(0, 1, V); LK = 13; rg = np.random.default_rng(4); jl = rg.uniform(-1, 1, LK + 1); wl = np.r_[0, np.cumsum(rg.uniform(.62, 1.4, LK))]; wl *= LK / wl[-1]; CR = np.load(P / 'work/collar.npz')['rows']; CT = BVHTree.FromPolygons(CR.reshape(-1, 3).tolist(), [(m * CR.shape[1] + i, m * CR.shape[1] + (i + 1) % CR.shape[1], (m + 1) * CR.shape[1] + (i + 1) % CR.shape[1], (m + 1) * CR.shape[1] + i) for m in range(CR.shape[0] - 1) for i in range(CR.shape[1])])
tab_z = np.linspace(EZ - .215, EZ + .034, 26); tab = np.array([outline(q, 8) for q in tab_z]); tht = lambda z_: np.radians(np.interp(z_, [EZ - .20, EZ - .13, EZ - .085, EZ - .03, EZ + .034], [84, 88, 95, 104, 108]))
def rskin(z_, a_):                                         # a_: 0 = back
    u_ = np.clip((z_ - tab_z[0]) / (tab_z[1] - tab_z[0]), 0, len(tab_z) - 1.001); i0 = u_.astype(int); f0 = u_ - i0; p_ = ((math.pi - a_) % (2 * math.pi)) / (2 * math.pi) * S; j0 = p_.astype(int) % S; g0 = p_ - np.floor(p_); j1 = (j0 + 1) % S; return (tab[i0, j0] * (1 - g0) + tab[i0, j1] * g0) * (1 - f0) + (tab[i0 + 1, j0] * (1 - g0) + tab[i0 + 1, j1] * g0) * f0
lk = np.interp((w1 + 1) / 2 * LK, wl, np.arange(LK + 1)); li = np.clip(lk.astype(int), 0, LK - 1); lf = lk - li; cen = np.abs(np.sin(np.pi * lf)) ** .7; jit = np.interp(lk, np.arange(LK + 1), jl); a0 = w1 * math.radians(90); dr0 = np.c_[np.sin(a0), np.cos(a0), 0 * a0]; zlow = np.empty(Hn)
for i in range(Hn): h = CT.ray_cast(Vector(C + dr0[i] * .100 + [0, 0, 1.8]), Vector((0, 0, -1))); zlow[i] = h[0].z if h[0] else 1.565
F = np.convolve(np.pad(zlow, 20, 'edge'), np.ones(41) / 41, 'valid'); zlow = np.maximum(F, 1.552) + .009 + (1 - cen) * (.012 + .005 * jit) + .009 * jit; rows = []
for q in Z:
    zz = zt_ - (zt_ - zlow) * q; ang = w1 * tht(zz); u_ = np.abs(w1); sk_ = rskin(zz, ang); wave = .22 * np.sin(zz * 150 + 2.2 * jit) * ss(.05, .3, q); lf2 = np.abs(np.sin(np.pi * np.clip(lf + wave * np.sin(np.pi * lf), 0, 1))); side = np.sin(np.abs(ang)).clip(0, 1); full = np.interp(q, [0, .10, .30, .6, 1], [.0035, .012, .021, .024, .022]) ; hang_ = np.interp(q, [0, .30, .6, 1], [0, .098, .104, .100]) + .016 * (1 - side) * ss(0, .3, q); rH = np.minimum(np.maximum(sk_ + full, hang_), .113)      # never out over the shoulders
    crimp = np.sin(zz * 2 * math.pi / .031 + 1.6 * np.sin(np.pi * lf) + 5 * jit); fine_ = np.sin(ang * 150 + 6 * np.sin(zz * 95 + 4 * jit)) ; rel = ss(.03, .22, q) * (.0058 * np.sin(zz * 2 * math.pi / .066 + 3.1 * jit + 1.2 * ang) + .0120 * (lf2 ** .65 - .62) + .0036 * crimp * (.4 + .6 * cen) + .0009 * fine_)
    r = rH + rel; e_ = np.sqrt(np.clip(1 - np.clip((u_ - .70) / .30, 0, 1) ** 2.4, 0, 1)); r = (sk_ - .004) * (1 - e_) + r * e_; rows.append(C + np.c_[np.sin(ang), np.cos(ang), 0 * ang] * r[:, None] + np.c_[0 * ang, 0 * ang, zz])
last = rows[-1]; ang = w1 * tht(zlow); dl = np.c_[np.sin(ang), np.cos(ang), 0 * ang]; rl = np.hypot(last[:, 0] - C[0], last[:, 1] - C[1])
for k_ in (.93, .5, 0): rn = rl * k_ + (rskin(zlow + .02, ang) - .006) * (1 - k_); rows.append(C + dl * rn[:, None] + np.c_[0 * ang, 0 * ang, zlow + .022 * (1 - k_) ** .6])
vv, f = grid(np.array(rows), close_u=False); ho = fix(obj('Hair', vv, f, 'hair')); q_ = np.array([p.normal[:] for p in ho.data.polygons]); c_ = np.array([p.center[:] for p in ho.data.polygons]) - C
if (q_ * c_)[:, :2].sum() < 0: ho.data.flip_normals()
bpy.data.objects.remove(body); print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/head.blend'))
