"""Step 1d: trousers as cloth on the suit, side lacing with eyelets, turned-up cuffs. Writes work/trousers.blend."""
exec(open(__file__.replace('trousers.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/suit_legs.blend')) as (a_, b_): b_.objects = ['SuitLegs']
o = b_.objects[0]; sc.collection.objects.link(o); o.name = 'Trousers'; me = o.data; TOP, LOW = .985, .470
v = np.array([x.co[:] for x in me.vertices]); f = []
for p in me.polygons: q = p.vertices; f += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
f = np.array(f); keep = np.abs(v[f][:, :, 0]).max(1) < .30; v, f = clip(v, f[keep], np.minimum(TOP - v[:, 2], v[:, 2] - LOW)); v, f = largest(v, f)
me = bpy.data.meshes.new('T'); me.from_pydata(v.tolist(), [], f.tolist()); o.data = me; bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; m.subdivision_type = 'SIMPLE'; bpy.ops.object.modifier_apply(modifier='s'); me = o.data
w = np.array([x.co[:] for x in me.vertices]); tri = []
for p in me.polygons: q = p.vertices; tri += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
tri = np.array(tri); bnd = np.zeros(len(w), bool); bpy.data.objects.remove(o)
for l in loops(tri): bnd[l] = True
crotch = w[(np.abs(w[:, 0]) < .004) & (w[:, 1] > -.05) & (w[:, 1] < .08)][:, 2].min(); print('CROTCH', crotch, 'body', min(v_.co.z for v_ in body.data.vertices if abs(v_.co.x) < .004 and v_.co.z > .5)); w = lap(w, tri, 25, fix=bnd); n = normals(w, tri); n = lap(n, tri, 10); n /= np.linalg.norm(n, axis=1)[:, None]
# creases by hand: woven cloth pulled from the crotch to the hips, under the seat, and pushed together above the cuffs
x, y, z = w.T; k = np.sign(x); ax = np.abs(x); fr = ss(.25, -.35, n[:, 1]); bk = ss(-.25, .35, n[:, 1]); inn = ss(-.1, -.6, n[:, 0] * k)
def ridge(p, s=1.0): c = np.cos(p); return (np.exp((c - 1) * 2.2 * s) - .33)          # narrow raised folds, wide hollows
def whisk(ox, oz, n_, a0, a1, r0, r1, seed, bend=0.0):
    """Folds fanning out from (ox, oz) on each side, between two angles (degrees, 0 = outwards, 90 = up)."""
    d = np.hypot(ax - ox, z - oz); a = np.degrees(np.arctan2(z - oz, ax - ox)) + bend * d * 100 + 5 * np.sin(d * 40 + seed + k); t = (a - a0) / (a1 - a0); return ridge(2 * math.pi * n_ * t + .5 * k) * ss(-.05, .12, t) * ss(1.05, .88, t) * ss(r0, r0 + .035, d) * ss(r1, r1 * .55, d)
f1 = fr * whisk(-.005, .800, 3.2, -46, 50, .010, .175, 1.0); f2 = bk * whisk(.0, .775, 3.0, -64, 16, .012, .185, 2.3, -.6)
ph = np.arctan2(y + .02, (ax - .125)); hz = z + .010 * np.sin(ph + .7 * k) + .006 * np.sin(2 * ph + 1.4 * k); f3 = ss(.690, .570, z) * (ridge(2 * math.pi * hz / .047 + 1.2 * np.sin(ph * 1.5 + k)) * (.55 + .45 * np.sin(ph * 1 + 2 + k)))
f4 = ss(.60, .66, z) * ss(.80, .70, z) * ridge(2 * math.pi * (z + .55 * ax * fr - .4 * ax * bk + .012 * np.sin(5 * ph)) / .062 + k) * (.35 + .65 * inn)
seam = -.0011 * np.exp(-(x / .0016) ** 2) * (z > .78) + .0005 * np.exp(-((ax - .006) / .002) ** 2) * (z > .80) - .0009 * np.exp(-((np.abs(ph - math.pi / 2 * 0) - math.pi) / .035) ** 2) * (z < .76)
out = .0055 + .0045 * ss(.93, .80, z) + .0035 * ss(.76, .60, z) - .0050 * ss(.525, .490, z); w = w + n * (out + .0068 * f1 + .0066 * f2 + .0068 * f3 + .0036 * f4 + .0008 * noise(x * 60, z * 45 + y * 30, 8) + .0009 * noise(x * 130 + y * 40, z * 110, 12, 6) + seam)[:, None]; w = lap(w, tri, 2, fix=bnd)
a, b = w, tri; obj('Trousers', a, b, 'purple'); TB = BVHTree.FromPolygons(w.tolist(), tri.tolist())
# ---- lacing down the outside of each leg
def leg(z, s): kn, an, hp = J['lowerleg01' + s][0], J['foot' + s][0], J['upperleg01' + s][0]; return hp + (kn - hp) * ((hp[2] - z) / (hp[2] - kn[2])) if z > kn[2] else kn + (an - kn) * ((kn[2] - z) / (kn[2] - an[2]))
Z = np.linspace(.888, .522, 10)
for s, k in (('.L', 1), ('.R', -1)):
    def on(dy, z, off):
        y = leg(z, s)[1] + .004 + dy; h = TB.ray_cast(Vector((k * .5, y, z)), Vector((-k, 0, 0))); return np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])
    W = np.interp(Z, [.52, .88], [.019, .024])
    for i in range(len(Z) - 1):
        for sg in (1, -1):
            pts = [on(sg * (W[i] + (-W[i + 1] - W[i]) * q), Z[i] + (Z[i + 1] - Z[i]) * q, .0010 + (.0022 if sg > 0 else 0) * math.exp(-((q - .5) / .22) ** 2)) for q in np.linspace(0, 1, 14)]
            strip(f'Lace{i}{"ab"[sg > 0]}{s}', np.array([p for p, _ in pts]), np.array([q for _, q in pts]), .0085, 'white', .0019)
    for i, z_ in enumerate(Z):
        for sg in (1, -1):
            p, nn = on(sg * (W[i] + .0025), z_, .0012); t = np.cross(nn, (0, 0, 1)); t /= np.linalg.norm(t); u = np.cross(t, nn); th = np.linspace(0, 2 * math.pi, 16, endpoint=False); tube(f'Eyelet{i}{"ab"[sg > 0]}{s}', p + np.outer(np.cos(th), t) * .0048 + np.outer(np.sin(th), u) * .0058, .0017, 'brass', up=nn, S=8, closed=True)
    for sg in (1, -1):                                     # the two edges the laces draw together
        pts = [on(sg * (np.interp(z_, [.52, .88], [.019, .024]) + .0085), z_, .0004) for z_ in np.linspace(.900, .508, 60)]; strip(f'Placket{"ab"[sg > 0]}{s}', np.array([p for p, _ in pts]), np.array([q for _, q in pts]), .0040, 'purple', .0014)
    # ---- the turned-up cuff
    u = np.linspace(0, 2 * math.pi, 96, endpoint=False); rows = []; BB = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    def rad(z_):
        c = leg(z_, s); r = np.array([(BB.ray_cast(Vector(c), Vector((math.cos(a), math.sin(a), 0)))[3] or .06) for a in u]); F = np.fft.rfft(r); F[5:] = 0; return c, np.fft.irfft(F, 96)
    pr = spline([(.484, .001, 0), (.490, .011, 0), (.499, .018, .2), (.5015, .0235, .5), (.495, .0285, 1), (.478, .0305, 1), (.458, .0300, 1), (.442, .0275, .7), (.4355, .0225, .4), (.438, .0165, .2), (.450, .0135, 0), (.455, .0010, 0)], 44); cb, rb = rad(.468)
    for z_, off, q in pr:
        c = leg(z_, s); rr = rb + off + q * (.0014 * np.sin(3 * u + k) + .0011 * np.sin(7 * u + 40 * z_) + .0008 * np.sin(13 * u - 90 * z_)); rows.append(np.c_[c[0] + np.cos(u) * rr, c[1] + np.sin(u) * rr, z_ + .0025 * np.sin(u * 2 + k) + .0015 * np.sin(5 * u)])
    a, b = grid(np.array(rows)); fix(obj('Hem' + s, a, b, 'white'))
save('trousers')
