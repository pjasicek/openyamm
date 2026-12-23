"""Step 1e: what lies on the robe: ray collar, moon pendant, rope belt with knot and ends. Needs cloth_tunic and cloth_skirt. Writes work/dress.blend."""
exec(open(__file__.replace('dress.py', 'helpers.py')).read())
def take(f, n):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n]
    o = bpy.data.objects[n]; sc.collection.objects.link(o); return o
tu, sk = take('drape_tunic', 'Tunic'), take('drape_skirt', 'Skirt'); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); BT, BK = (BVHTree.FromObject(o, dg) for o in (tu, sk))
def attr(o, x): a = o.data.attributes.new('trim', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(x, 'f4').ravel())
# ---- collar: black cloth with golden rays on the surface that tunic.py laid over the shoulders
Zc = np.load(P / 'work/collar.npz'); rows, ring, az = Zc['rows'], Zc['ring'], Zc['az']; M, A = rows.shape[:2]; N = 30; D = np.c_[np.sin(az), -np.cos(az), 0 * az]
du = np.roll(rows, -1, 1) - np.roll(rows, 1, 1); dv = np.gradient(rows, axis=0); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign((n[M // 2] * (D + [0, 0, .6])).sum()); 
ph = (az * N / (2 * math.pi)) % 1; ph = np.minimum(ph, 1 - ph); q = np.linspace(0, 1, M); arcw = np.linalg.norm(np.roll(rows, -1, 1) - rows, axis=2) * 14; dist = ph[None] * arcw                                    # metres from the nearest ray
hw = np.interp(q, [0, .1, 1], [.0022, .0024, .0046])[:, None]; bar = np.clip(1 - (dist / hw) ** 2, 0, 1) ** .5; ringb = np.exp(-((q - .185) / .030) ** 6)[:, None] * np.ones(A); pleat = -.0024 * np.sin(np.pi * np.clip(ph[None] * 2, 0, 1)) * ss(.05, .3, q)[:, None]; rel = np.maximum(.0042 * bar * ss(.05, .12, q)[:, None], .0036 * ringb) + pleat
rnd = np.sqrt(np.clip(1 - ((q - .975) / .025).clip(0, 1) ** 2, 0, 1))[:, None]; top = rows + n * ((rel + .0022) * rnd)[..., None]; und = rows - n * (.0030 * rnd + .0002)[..., None]; gold = np.maximum((dist < hw * 1.05) * (q[:, None] > .06), ringb > .4).astype(float)
v, f = grid(np.concatenate([top, und[::-1]]), close_v=False); o = fix(obj('Collar', v, f, 'black')); attr(o, np.concatenate([gold, 0 * gold]))
tube('Neck_ring', ring + D * .0025 + [0, 0, .001], .0058, 'gold', up=(0, 0, 1), S=20, closed=True)
CB = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) if False else None
# ---- pendant: a moon lying on its back with the full disk under it
fz = rows[-1, 0, 2]; print('collar front end', rows[-1, 0].round(3), 'side', rows[-1, A // 4].round(3), 'back', rows[-1, A // 2].round(3)); R = .064; zc = fz + .012; qq = np.linspace(-1, 1, 90); an = -math.pi / 2 + qq * math.radians(112)
def chest(x, z): h = BT.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return -.6 + h[3]
a = np.linspace(0, 2 * math.pi, 28, endpoint=False); flat = np.array([[math.cos(t) * R, 0, zc + math.sin(t) * R] for t in an]); yy = np.array([chest(x, z) for x, _, z in flat]); yy = np.array([yy[max(0, i - 8):i + 9].min() for i in range(len(yy))]); yy = np.convolve(np.pad(yy, 9, 'edge'), np.ones(19) / 19, 'valid'); flat[:, 1] = yy - .010; w = .0135 * (1 - np.abs(qq) ** 2.6) + .0022; rr = []
for i, t in enumerate(an):
    ins = -np.array([math.cos(t), 0, math.sin(t)]); prof = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * .0042; rr.append(flat[i] + np.outer(np.cos(a) * w[i], ins) + ins * w[i] * .5 + np.outer(prof * min(1, w[i] / .006), (0, 1, 0)))
v, f = grid(np.array(rr), cap0=True, cap1=True); fix(obj('Pendant', v, f, 'gold')); bz = zc - R - .012; bc = np.array([0, min(chest(0, bz + d) for d in (-.02, -.01, 0, .01, .02)) - .013, bz]); rad = .0215
v, f = grid(np.array([bc + np.c_[np.cos(a) * math.sin(t) * rad, np.sin(a) * math.sin(t) * rad * .72, np.full(28, math.cos(t) * rad)] for t in np.linspace(0, math.pi, 18)[1:-1]]), cap0=True, cap1=True); fix(obj('Pendant_ball', v, f, 'gold'))
# ---- rope belt
vt = np.array([x.co[:] for x in tu.data.vertices]); vk = np.array([x.co[:] for x in sk.data.vertices]); al = np.vstack([vt[(abs(vt[:, 2] - BELT + .007) < .010) & (abs(vt[:, 0]) < .26)], vk[abs(vk[:, 2] - BELT + .007) < .012]]); S = 360; u = np.linspace(0, 2 * math.pi, S, endpoint=False); aa = np.arctan2(al[:, 1], al[:, 0]) % (2 * math.pi); rd = np.hypot(al[:, 0], al[:, 1]); rb = np.array([rd[np.abs((aa - x + math.pi) % (2 * math.pi) - math.pi) < .09].max() for x in u]); F = np.fft.rfft(rb); F[9:] = 0; rb = np.fft.irfft(F, S); RB = .0125
def rope(name, c, rad, closed, up, twist=.046, taper=None):
    c = np.asarray(c); m = len(c); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L = arc[-1] + (np.linalg.norm(c[0] - c[-1]) if closed else 0); om = (round(L / twist) if closed else L / twist) * 2 * math.pi / L; T = 30; a = np.linspace(0, 2 * math.pi, T, endpoint=False)
    if closed: t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.tile(np.asarray(up, float), (m, 1)); nn -= t * (nn * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn)
    else: t, nn, b = frames(c, up)
    rr = np.broadcast_to(rad, m)[:, None] * (.74 + .30 * np.abs(np.cos((a[None] - om * arc[:, None]) * 1.5)) ** .8); rows = c[:, None] + (np.cos(a)[None] * rr)[..., None] * nn[:, None] + (np.sin(a)[None] * rr)[..., None] * b[:, None]; v, f = grid(rows, close_v=closed, cap0=not closed, cap1=not closed); return fix(obj(name, v, f, 'rope'))
c = np.c_[np.cos(u) * (rb + RB * .75), np.sin(u) * (rb + RB * .75), BELT - .010 * ss(.0, -1, np.sin(u))]; cc = np.array([c[int(x) % S] * (1 - x % 1) + c[(int(x) + 1) % S] * (x % 1) for x in np.arange(0, S, .45)]); rope('Belt', cc, RB, True, (0, 0, 1))
i0 = int(np.argmin(abs(u - math.radians(266)))); kp = c[i0] + [0, -.013, -.002]
k = np.linspace(0, 2 * math.pi, 150, endpoint=False); kn = np.c_[.0215 * np.sin(k) + .008 * np.sin(2 * k), -.012 * np.cos(3 * k), .0165 * np.cos(k) * (1 + .15 * np.cos(2 * k)) + .010 * np.cos(2 * k) * .5]; rope('Knot', kp + kn, .0115, True, (0, -1, .01), .036)
v, f = grid(np.array([kp + np.c_[np.cos(a) * math.sin(t) * .021, np.sin(a) * math.sin(t) * .014, np.full(28, math.cos(t) * .020)] for t in np.linspace(0, math.pi, 14)[1:-1]]), cap0=True, cap1=True); fix(obj('Knot_core', v, f, 'rope'))
def surf(x, z, off): h = BK.ray_cast(Vector((x, -.8, z)), Vector((0, 1, 0))); return np.array([x, -.8 + h[3] - off, z])
kx = kp[0]
for name, xs, ln in (('Rope_end.R', -.044, .315), ('Rope_end.L', .040, .185)):
    zz = np.linspace(0, 1, 9)[1:]; pts = [kp + [0, -.002, -.006]] + [surf(kx + xs * min(1, q_ * 1.6) ** .9 + .006 * math.sin(6 * q_), kp[2] - ln * q_, .0165) for q_ in zz]; cs = spline(pts, 150)
    for _ in range(20): cs[1:-1] = (cs[:-2] + 2 * cs[1:-1] + cs[2:]) / 4
    q_ = np.linspace(0, 1, 150); rope(name, cs, np.interp(q_, [0, .8, .815, .835, .855, .87, .93, 1], [.0112, .0108, .0165, .0175, .0165, .0112, .0165, .0190]), False, (0, -1, 0))
for o in (body, tu, sk): bpy.data.objects.remove(o)
print('DRESS', {o.name: len(o.data.polygons) for o in bpy.data.objects}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/dress.blend'))
