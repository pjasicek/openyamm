"""Step 1d: head and chest skin with the beard grown from it, moustache, scarf with knot and tails, eye patch, earrings.
Detailed surfaces (high). Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ = (eL[2] + eR[2]) / 2; EY = eL[1]
co = np.array([v.co[:] for v in body.data.vertices]); hd = co[co[:, 2] > EZ - .12]; crown = hd[:, 2].max(); C = np.array([0, (hd[hd[:, 2] > EZ + .02][:, 1].min() + hd[hd[:, 2] > EZ + .02][:, 1].max()) / 2, EZ + .022])
print('EYES', eL, 'crown', crown, 'C', C)
def out(d, R=.25, c=C):
    d = np.asarray(d, float) / np.linalg.norm(d); h = BV.ray_cast(Vector(c + d * R), Vector(-d)); return R - h[3] if h[0] else np.nan
def face(x, z, off=0.0):
    h = BV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); n = np.array(h[1]) if h[0] else np.array([0, -1, 0]); return np.array([x, -.5 + h[3], z]) + n * off, n

ear = hd[(np.abs(hd[:, 0]) > .080) & (hd[:, 2] > EZ - .06) & (hd[:, 2] < EZ + .03)]; EARF = ear[:, 1].min(); print('ear front y', EARF)
# ---- skin: head, neck and the chest that shows in the open shirt
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o)
bm = bmesh.new(); bm.from_mesh(me)
def keep(c):
    if abs(c.x) > .30: return False
    return c.z > 1.24 and (c.z > 1.50 or (c.y < 0 and abs(c.x) < .13 and c.z > 1.25) or (c.z > 1.46 and abs(c.x) < .13))
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); me = o.data
v = np.array([p.co[:] for p in me.vertices]); n = np.array([p.normal[:] for p in me.vertices])
h0, _ = face(0, EZ - .078); chin_z = min(z for z in np.arange(EZ - .150, EZ - .06, .002) if face(0, z)[0][1] < h0[1] + .02); mouth = EZ - .072
print('chin z', chin_z, 'eye-chin', EZ - chin_z)
x, y, z = v.T; ax = np.abs(x); fr = y < C[1] + .035
# jaw beard: from the sideburn along the jaw; goatee: under the lip and round the chin; moustache base
side = np.interp(z, [chin_z - .03, chin_z, mouth, EZ - .035, EZ], [.0, .0, .040, .058, .066])
yc = v[(np.abs(z - chin_z) < .004) & (ax < .01)][:, 1].min(); back = EARF - .002; low_ = np.interp(y, [yc, yc + .045, back], [chin_z - .010, chin_z + .004, chin_z + .040])
jaw = ss(side - .006, side + .010, ax) * ss(EZ - .004, EZ - .040, z) * ss(back + .004, back - .010, y) * ss(low_ - .012, low_ + .004, z)
goat = ss(mouth - .014, mouth - .026, z) * ss(.046, .030, ax) * ss(low_ - .016, low_ + .002, z) * (y < EY + .055)
lipfree = 1 - np.exp(-((z - (mouth - .012)) / .007) ** 2 - (ax / .020) ** 2)
B = np.clip(np.maximum(jaw, goat) * lipfree, 0, 1)
strand = np.sin(ax * 900 + 40 * np.sin(z * 55) + 9 * np.sin(z * 170)) * .5 + np.sin(ax * 520 - z * 260 + 2 * np.sin(z * 90)) * .5
clump = np.sin(ax * 260 + 6 * np.sin(z * 70) + 1.3) * .5
thick = B * (.0032 + .0088 * goat * ss(mouth - .02, chin_z, z)) ; down = B * goat * .012 * ss(mouth - .03, chin_z, z)
v2 = v + n * (thick + B * (.0009 * strand + .0011 * clump))[:, None] + np.outer(-down, (0, 0, 1)) + np.outer(down * -.25, (0, 1, 0))
me.vertices.foreach_set('co', v2.ravel()); me.update()
plain = v + n * thick[:, None] + np.outer(-down, (0, 0, 1)) + np.outer(down * -.25, (0, 1, 0))      # the same without strands: low.py thins this one
at_ = me.attributes.new('beard', 'FLOAT', 'POINT'); at_.data.foreach_set('value', B)
me.materials.clear(); me.materials.append(mat('skin')); me.materials.append(mat('beard'))
for p in me.polygons: p.use_smooth = True; p.material_index = int(np.mean([B[i] for i in p.vertices]) > .5)

k_ = o.copy(); k_.data = me.copy(); k_.name = 'SkinPlain'; sc.collection.objects.link(k_); k_.data.vertices.foreach_set('co', plain.ravel()); k_.data.update()

# ---- moustache: two swept handlebars growing from under the nose
nose_z = mouth + .024
for s, k in (('.L', 1), ('.R', -1)):
    pts = [face(k * a, nz, off)[0] for a, nz, off in [(.001, nose_z - .003, .004), (.012, nose_z - .007, .006), (.024, nose_z - .013, .007), (.036, nose_z - .021, .0075), (.046, nose_z - .027, .0085)]]
    e = pts[-1]; pts += [e + (k * .009, .004, .003), e + (k * .013, .006, .012)]
    c = spline(pts, 60); t, nn, b = frames(c, (0, -1, 0)); q = np.linspace(0, 1, 60); w = np.interp(q, [0, .15, .45, .75, .92, 1], [.0060, .0090, .0088, .0055, .0030, .0010]); a = np.linspace(0, 2 * math.pi, 36, endpoint=False); rows = []
    for i in range(60):
        st = 1 + .09 * np.sin(9 * a + 5 * q[i]) + .05 * np.sin(16 * a - 7 * q[i]); rows.append(c[i] + np.outer(np.cos(a) * w[i] * .62 * st, nn[i]) + np.outer(np.sin(a) * w[i] * st, b[i]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Moustache' + s, vv, f, 'beard'))

# ---- scarf
A = 144; T = 56; az = np.linspace(0, 2 * math.pi, A, endpoint=False); yb = hd[:, 1].max(); yf = hd[hd[:, 2] > EZ + .03][:, 1].min()
edge_z = lambda y: np.interp(y, [yf, C[1], yb], [EZ + .043, EZ + .016, EZ - .022])
R0 = np.empty((T, A)); D = np.empty((T, A, 3))
for i, a in enumerate(az):
    d = np.array([math.sin(a), -math.cos(a), 0]); lo = -.6; hi = .9
    for _ in range(24):                                  # elevation where the head's surface meets the sloping edge
        m_ = (lo + hi) / 2; dd = d * math.cos(m_) + np.array([0, 0, math.sin(m_)]); p = C + dd * np.nan_to_num(out(dd), nan=.1); (lo, hi) = (m_, hi) if p[2] < edge_z(p[1]) else (lo, m_)
    for j in range(T):
        el = lo + (math.pi / 2 - .02 - lo) * (j / (T - 1)); D[j, i] = d * math.cos(el) + np.array([0, 0, math.sin(el)]); R0[j, i] = out(D[j, i])
F = np.fft.rfft(np.nan_to_num(R0, nan=np.nanmean(R0)), axis=1); F[:, 9:] = 0; R1 = np.fft.irfft(F, A, axis=1)
ears = np.abs(np.sin(az)) > .55; R0 = np.maximum(np.minimum(R0, R1 + .004), R1 - .002)
for _ in range(3): R0 = (np.roll(R0, 1, 1) + R0 * 2 + np.roll(R0, -1, 1)) / 4
kd = D[2, A // 2]; kd = kd / np.linalg.norm(kd); e1 = np.array([1., 0, 0]); e2 = np.cross(kd, e1)
dot = np.clip(D @ kd, -1, 1); dist = np.arccos(dot); phi = np.arctan2(D @ e2, D @ e1); near = np.exp(-dist / 1.0); wob = noise(D[..., 0] * 3, D[..., 2] * 3 + D[..., 1], 11, 5, .5, 1.6)
amp = .0052 * near * ss(.14, .36, dist) + .0017 * ss(.35, 1.0, np.abs(np.sin(az)))[None] * ss(1.0, .55, np.linspace(0, 1, T))[:, None]
fold = amp * (np.sin(17 * phi + 5 * wob) * .65 + np.sin(23 * phi - 7 * wob + 1) * .35)
j = np.linspace(0, 1, T); hem = .0065 + .0028 * np.exp(-((j - .035) / .030) ** 2) - .0050 * ss(.02, 0, j); R2 = R0 + hem[:, None] + fold + .0015 * near + .0125 * np.clip(D[..., 2], 0, 1) ** 1.6 + .003 * np.clip(-D[..., 1], 0, 1) * j[:, None]
P3 = C + D * R2[..., None]; inner = C + D[:1] * (R0[:1] + .0006)[..., None]
vv, f = grid(np.concatenate([inner, P3]), cap1=True); fix(obj('Scarf', vv, f, 'sash'))
kp = C + kd * (R2[2, A // 2] + .008); kp[2] += .004
rows = []; a = np.linspace(0, 2 * math.pi, 44, endpoint=False); kn_ = np.array([0, 1, -.1]); kn_ /= np.linalg.norm(kn_)
for q in np.linspace(-1, 1, 26)[1:-1]:
    w = math.sqrt(max(0, 1 - abs(q) ** 2.6)); fd = 1 + .11 * np.sin(5 * a + 3 * q) + .05 * np.sin(9 * a - 4 * q); rows.append(kp + np.outer(np.cos(a) * w * .017 * fd, (1, 0, 0)) + np.outer(np.sin(a) * w * .0145 * fd, kn_) + np.array([0, 0, q * .020]))
vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Scarf_knot', vv, f, 'sash'))
s0 = kp + kn_ * .003
tail('Scarf_tail.L', s0, [s0 + (.004, .004, -.006), s0 + (.016, .022, -.040), s0 + (.030, .036, -.085), s0 + (.040, .040, -.132)], ([0, .15, .6, 1], [.008, .016, .029, .026]), .030, .7, .0035, nrm=(0, 1, 0))
tail('Scarf_tail.R', s0, [s0 + (-.004, .004, -.006), s0 + (-.013, .017, -.038), s0 + (-.022, .026, -.078), s0 + (-.028, .026, -.112)], ([0, .15, .6, 1], [.008, .015, .026, .022]), -.028, 2.3, .0035, nrm=(0, 1, 0))

# ---- eye patch over his right eye, with its two straps
cx, cz = eR[0] - .001, EZ - .003; U = 40; V = 14; a = np.linspace(0, 2 * math.pi, U, endpoint=False); rows = []
px = np.cos(a); pz = np.sin(a); shape = np.where(pz > 0, .74, 1.10)                        # flat on top, round below
base = np.array([[face(cx + .027 * r * cc, cz + .019 * r * ss_ * sh)[0][1] for cc, ss_, sh in zip(px, pz, shape)] for r in np.linspace(0, 1, V)]); rim = base[-1].copy(); F = np.fft.rfft(rim); F[4:] = 0; rim = np.fft.irfft(F, U)
for i, r in enumerate(np.linspace(1, 0, V)):
    yy = rim * r + (1 - r) * rim.mean() - .0035 - .0075 * (1 - r ** 2.4); yy = np.minimum(yy, base[V - 1 - i] - .002); q = np.c_[cx + .027 * r * px, yy, cz + .019 * r * pz * shape]
    if i == 0: rows.append(q + (0, .004, 0)); rows.append(q + (0, .0006, 0)); q = q * [1, 1, 1]; q[:, 0] = cx + .0262 * px; q[:, 2] = cz + .0184 * pz * shape; q[:, 1] -= .0016
    if r > .02: rows.append(q)
vv, f = grid(np.array(rows), cap1=True); fix(obj('Patch', vv, f, 'patch'))
def strap(name, pts, wd=.0032, th=.0016):
    c = spline(pts, 40); up = c - np.array([0, C[1], 0]); up[:, 2] = 0; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = up - t * (up * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn)
    rows = np.array([[c[i] + b[i] * x_ + nn[i] * y_ for x_, y_ in [(-wd, -.001), (-wd, th * .6), (-wd * .7, th), (wd * .7, th), (wd, th * .6), (wd, -.001)]] for i in range(40)]); vv, f = grid(rows, cap0=True, cap1=True); fix(obj(name, vv, f, 'patch'))
strap('Strap_up', [face(cx + .016, cz + .012, .003)[0], face(-.010, EZ + .021, .0022)[0], face(.008, EZ + .036, .0022)[0], face(.026, EZ + .052, .0030)[0]])
def round_(ang, z_, off): d = np.array([-math.sin(ang), -math.cos(ang), 0]); c0 = np.array([0, C[1], z_]); return c0 + d * (out(d, c=c0) + off)
strap('Strap_side', [face(cx - .021, cz + .009, .003)[0], round_(math.radians(52), EZ + .010, .0026), round_(math.radians(66), EZ + .015, .0028), round_(math.radians(80), EZ + .022, .0022), round_(math.radians(92), EZ + .030, .0005)])

# ---- earrings through the lobes
for s, k in (('.L', 1), ('.R', -1)):
    e = hd[(hd[:, 0] * k > .066) & (hd[:, 2] < EZ + .02) & (hd[:, 2] > EZ - .075)]; lobe = e[e[:, 2] < e[:, 2].min() + .012].mean(0); r = .0145
    a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c = lobe + np.array([k * .001, 0, -r + .0045]) + np.outer(np.sin(a) * r, (k * .25, .97, 0)) + np.outer(np.cos(a) * r, (0, 0, 1)); tube('Earring' + s, c, .0030, 'brass', up=(k, 0, 0), S=12, closed=True)
for s, e in (('.L', eL),):                                 # the good eye: a ball behind the lids
    r = .0125; th = np.linspace(0, math.pi, 15); a = np.linspace(0, 2 * math.pi, 24, endpoint=False); c0 = np.array([e[0], face(e[0], EZ)[0][1] + r - .0007, e[2]])
    vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(24, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye'))
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/head.blend'))
