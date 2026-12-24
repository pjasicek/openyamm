"""Step 1b: the tunic, one piece with its short sleeves: cage on the skin, then hung as cloth (tunic_sim.py). Writes work/tunic_cage.npz."""
import sys; exec(open(__file__.replace('tunic.py', 'kit.py')).read())
start(); B = body_trees(); N = 28; th = np.arange(N) / N * 2 * math.pi                # column 0 in front, column 7 on his left
D = np.c_[np.sin(th), -np.cos(th), 0 * th]; yc = lambda z: float(np.interp(z, [.75, .87, .95, 1.05, 1.2, 1.35], [.0, .003, .006, .002, -.010, -.012]))
def ring(z, off, xm=.158):
    out = []
    for d in D:
        o = np.array([0, yc(z), z]); p = cast(B['torso'], o, d, .3, .12); p[0] = np.clip(p[0], -xm, xm); out.append(p + d * off)
    return np.array(out)
def even(r, it=2):
    for _ in range(it): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
    return r
Z = [.752, .795, .845, .895, .940, .990, 1.040, 1.095, 1.150]; rows = []
base = ring(.93, .010)
for z in Z:
    if z < .93:                                             # the skirt falls from the hips and flares; the crotch and the thighs do not pull it in
        r = np.linalg.norm((base - [0, yc(.93), .93])[:, :2], axis=1); k = (.93 - z) / .178; fl = np.array([.030, .024])     # sides, front and back
        w = r + k * (fl[0] * np.abs(D[:, 0]) + fl[1] * np.abs(D[:, 1])) + .002 * k * np.sin(5 * th); rows.append(np.c_[D[:, :2] * w[:, None], np.full(N, z)] + [0, yc(.93), 0])
    else: rows.append(even(ring(z, .010 if z > 1.0 else .009), 1))
neck = []
for d in D: x, y = .092 * d[0], -.016 + (.078 if d[1] < 0 else .070) * d[1]; h = B['all'].ray_cast(Vector((x, y - .0, 1.40 if abs(d[0]) > .55 else 1.36)), Vector((0, 0, -1)), .3); neck.append([x, y, min(h[0].z if h[0] else 1.33, 1.345) + .008])
neck = np.array(neck); front = D[:, 1] < -.6; neck[:, 2] = np.where(front, np.minimum(neck[:, 2], 1.318), neck[:, 2]); neck = even(neck, 2)
CAP = 5; top = rows[-1]                                      # rows between the chest and the neck
for i in range(1, CAP + 1):
    t = i / (CAP + 1); q = top * (1 - t) + neck * t; out = []
    for p, d in zip(q, D): n = unit(d * (1 - t) + np.array([0, 0, 1.]) * (t * .9)); h = cast(B['all'], p - n * .06, n, .20); out.append((h if h is not None else p) + n * .010)
    rows.append(np.array(out))
rows.append(neck); G = np.array(rows); R = len(G)
# armholes: 5 quads wide (columns 5 to 10 on his left), 4 rows high: 18 corners, which are also the sleeve's columns
r0, r1 = len(Z) - 1, len(Z) + 3; HOLE = {}; SL = {}; M = 18
def loop_idx(c):                                           # from the lower front corner: front edge up, top, back edge down, bottom
    return [(r, c[0]) for r in range(r0, r1)] + [(r1, k) for k in c[:-1]] + [(r, c[-1]) for r in range(r1, r0, -1)] + [(r0, k) for k in c[:0:-1]]
for s, k, c in (('L', 1, [5, 6, 7, 8, 9, 10][:6]), ('R', -1, [23, 22, 21, 20, 19, 18])):
    a, e = J['upperarm01.' + s][0], J['lowerarm01.' + s][0]; ax = unit(e - a); lp = loop_idx(c); cen = np.array([k * .150, a[1] + .004, 1.255]); ang = []
    for r, q in lp: d = G[r, q] - cen; ang.append(math.atan2(d[2], -d[1]))
    ang = np.unwrap(ang); an0 = np.linspace(ang[0], ang[0] + np.sign(ang[-1] - ang[0]) * 2 * math.pi, M, endpoint=False); an = an0 * .7 + ang * .3 if abs(ang[-1] - ang[0]) > 4 else an0; ring_ = []
    for x in an: d = np.array([k * (.10 + .30 * max(0, math.sin(x))) * -1 * .6, -math.cos(x), math.sin(x)]); d = unit(d); h = cast(B['all'], cen, d, .16, .07); ring_.append(h + d * .011)
    A0 = even(np.array(ring_), 1); HOLE[s] = lp
    for (r, q), p in zip(lp, A0): G[r, q] = p
    rr = []; L = .152; lat = np.array([k, 0, 0.])            # along the arm: from the armhole to the hem; the planes turn from the armhole's to the arm's
    for t in (.22, .44, .66, .84, 1.0):
        w = float(ss(0, .75, t)); cc = (cen * (1 - t) + (a + [0, 0, -.012]) * t) * (1 - t) + ((a + [0, 0, -.012]) * (1 - t) + (a + ax * L) * t) * t if t < 1 else a + ax * L; nn = unit(lat * (1 - w) + ax * w); pts = []
        for x in an: d = np.array([0, -math.cos(x), math.sin(x)]); d = unit(d - nn * (d @ nn)); h = cast(B['all'], cc, d, .095, .055); pts.append(h + d * (.011 + .008 * t))
        rr.append(even(np.array(pts), 1))
    SL[s] = np.array(rr)
# the cap between chest, armholes and neck relaxes to even quads on the skin
fixed = {(R - 1, c) for c in range(N)} | {(r0, c) for c in range(N)} | {x for s in HOLE for x in HOLE[s]}; inner = {(r, c) for r in range(r0 + 1, r1) for c in [*range(6, 10), *range(19, 23)]}
for it in range(60):
    H = G.copy()
    for r in range(r0 + 1, R - 1):
        for c in range(N):
            if (r, c) in fixed or (r, c) in inner: continue
            H[r, c] = (G[r - 1, c] + G[r + 1, c] + G[r, (c + 1) % N] + G[r, c - 1]) / 4
    G = H
for r in range(r0 + 1, R - 1):
    for c in range(N):
        if (r, c) in fixed or (r, c) in inner: continue
        t = (r - r0) / (R - 1 - r0); n = unit(D[c] * (1 - t) + np.array([0, 0, 1.]) * t * .9); h = cast(B['all'], G[r, c] - n * .06, n, .2); G[r, c] = h + n * .010 if h is not None and np.linalg.norm(h - G[r, c]) < .05 else G[r, c]
for c, up in ((0, .020), (14, .020)): G[0, c, 2] += up       # the notch in the middle of the hem, in front and behind (folds.py evens the hem at the back)
G[0, 21, 2] -= .008; G[0, 7, 2] += .010; G[0, 8, 2] += .006  # it hangs a little uneven
C = Cage(); ID = C.add(G) + np.arange(R * N).reshape(R, N); SLIT = {}
for c in (7, 21):                                           # a slit on each hip: two corners doubled, the edges a little apart
    tn = unit(G[0, (c + 1) % N] - G[0, c - 1]); d = C.add([G[r, c] + tn * w for r, w in ((0, .012), (1, .005))]); SLIT[c] = [d, d + 1]
    for r, w in ((0, .012), (1, .005)): C.v[ID[r, c]] = G[r, c] - tn * w
for r in range(R - 1):
    for c in range(N):
        c2 = (c + 1) % N
        if r0 <= r < r1 and (5 <= c < 10 or 18 <= c < 23): continue
        q = [ID[r, c], ID[r, c2], ID[r + 1, c2], ID[r + 1, c]]
        if c in SLIT: q[0] = SLIT[c][r] if r < 2 else q[0]; q[3] = SLIT[c][r + 1] if r < 1 else q[3]
        C.face([q], 'tunic')
SI = {}
for s in 'LR':
    b = C.add(SL[s]) + np.arange(5 * M).reshape(5, M); prev = np.array([ID[r, q] for r, q in HOLE[s]]); SI[s] = np.vstack([prev, b])
    for i, x in enumerate(b): C.strip(prev, x, 'hem' if i == 4 else 'tunic', flip=(s == 'L')); prev = x
# unused corners inside the armholes go
use = sorted({i for f in C.f for i in f}); mp = {a: b for b, a in enumerate(use)}; v = np.array(C.v)[use]; f = np.array([[mp[i] for i in q] for q in C.f])
o = mesh('Tunic', v, f.tolist(), C.m); 
n = np.array([p.normal[:] for p in o.data.polygons]); c_ = np.array([p.center[:] for p in o.data.polygons]); print('front faces look forward', np.mean(n[(c_[:, 1] < -.08)][:, 1]), 'sleeve L outwards', np.mean((n * unit(c_ - (J['upperarm01.L'][0] + J['lowerarm01.L'][0]) / 2)).sum(1)[c_[:, 0] > .21]), 'R', np.mean((n * unit(c_ - (J['upperarm01.R'][0] + J['lowerarm01.R'][0]) / 2)).sum(1)[c_[:, 0] < -.21]))
hem_ = [mp[i] for i in ID[0]]; belt = [[mp[i] for i in ID[r]] for r in (4, 5)]
np.savez(P / 'work/tunic_cage.npz', v=v, f=f, hem=np.array([m == 'hem' for m in C.m]), rowhem=hem_, belt=np.array(belt), slit=np.array([[mp[i] for i in SLIT[c]] for c in (7, 21)]), neck=[mp[i] for i in ID[-1]], sl=np.array([mp[i] for i in SI['L'][-1]]), sr=np.array([mp[i] for i in SI['R'][-1]]), gridz=np.array([[mp.get(i, -1) for i in r] for r in ID]), SL=np.vectorize(mp.get)(SI['L']), SR=np.vectorize(mp.get)(SI['R']))
print('TUNIC cage', len(v), 'verts', len(f), 'quads'); load('body', ['Body']); 
import addon_utils
kv = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}; grow = float(kv.get('grow', .04)); FR = int(kv.get('frames', 50))
sc = bpy.context.scene; bd = bpy.data.objects['Body']; bpy.context.view_layer.objects.active = bd; bd.modifiers.new('c', 'COLLISION'); bd.collision.thickness_outer = .004; bd.collision.cloth_friction = 12
t = o.copy(); t.data = o.data.copy(); t.name = 'Cloth'; sc.collection.objects.link(t); o.hide_render = True
g = t.vertex_groups.new(name='pin'); zz = arr(t); BL = set(np.array(belt).ravel().tolist())
for i, x in enumerate(zz):
    w = 1. if i in BL else .9 if i in set(hem_) and False else 0.
    if x[2] > 1.27 and abs(x[0]) < .15: w = 1.
    if w: g.add([i], w, 'REPLACE')
for x in bpy.data.objects: x.select_set(x is t)
bpy.context.view_layer.objects.active = t; m = t.modifiers.new('s', 'SUBSURF'); m.levels = 2; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='s')
m = t.modifiers.new('cl', 'CLOTH'); q = m.settings; q.quality = 6; q.mass = .25; q.tension_stiffness = 25; q.compression_stiffness = 25; q.shear_stiffness = 8; q.bending_stiffness = float(kv.get('bend', 2.2)); q.vertex_group_mass = 'pin'; q.shrink_min = -grow; q.shrink_max = -grow; q.air_damping = 2
m.collision_settings.distance_min = .003; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .002; m.collision_settings.collision_quality = 4; m.point_cache.frame_end = FR; sc.frame_end = FR
for f_ in range(1, FR + 1): sc.frame_set(f_)
e = t.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', w); w = w.reshape(-1, 3); t.modifiers.clear(); w = w * 1.
E_ = np.array([e_.vertices[:] for e_ in t.data.edges]); cnt = np.bincount(E_.ravel(), minlength=len(w))[:, None]
for _ in range(2): a_ = np.zeros_like(w); np.add.at(a_, E_[:, 0], w[E_[:, 1]]); np.add.at(a_, E_[:, 1], w[E_[:, 0]]); w += .35 * (a_ / cnt - w)
put(t, w); m = t.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier='s'); w = arr(t)
np.savez(P / 'work/tunic_hang.npz', v=w, f=np.array([p.vertices[:] for p in t.data.polygons])); print('SIM', w.min(0).round(3), w.max(0).round(3), 'cage moved mm', np.percentile(np.linalg.norm(w[:len(v)] - v, axis=1) * 1000, [50, 90, 100]).round(1)); bpy.data.objects.remove(o); sc.frame_set(1); bd.modifiers.clear(); save('tunic')
