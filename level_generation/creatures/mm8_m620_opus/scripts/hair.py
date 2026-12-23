"""Step 1f: tousled dark hair and the eyes. Hair is about 150 tapered locks that grow from the scalp along a flow away from the crown, over a
cap, joined into one closed body, so the outline keeps its pointed tips. Writes work/hair.blend ('Hair', 'Eye.L', 'Eye.R', 'HairLocks').  Args: seed=.. """
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
kw = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x); rng = np.random.default_rng(int(kw.get('seed', 4))); app(body, 'SUBSURF', levels=1); BV = tree(body)
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ = (eL[2] + eR[2]) / 2; v = vco(body.data); hd = v[(v[:, 2] > EZ - .11) & (np.abs(v[:, 0]) < .12)]; top = hd[:, 2].max(); yf = hd[(hd[:, 2] > EZ + .03)][:, 1].min(); yb = hd[hd[:, 2] > EZ][:, 1].max(); C = np.array([0, (yf + yb) / 2, EZ + .03])
ear = hd[(np.abs(hd[:, 0]) > np.percentile(np.abs(hd[(np.abs(hd[:, 2] - EZ) < .04)][:, 0]), 96)) & (hd[:, 2] > EZ - .06) & (hd[:, 2] < EZ + .03)]; EA = dict(y0=ear[:, 1].min(), y1=ear[:, 1].max(), z0=ear[:, 2].min(), z1=ear[:, 2].max()); print('head', C.round(3), 'top', top.round(3), 'EZ', round(EZ, 3), 'front', yf.round(3), 'back', yb.round(3), 'ear', {k: round(float(q), 3) for k, q in EA.items()})
fc = [p.vertices[:] for p in body.data.polygons]; vc = [q.co[:] for q in body.data.vertices]
def isear(f): c = np.mean([vc[i] for i in f], axis=0); return EA['y0'] - .004 < c[1] < EA['y1'] + .004 and EA['z0'] - .006 < c[2] < EA['z1'] + .004 and abs(c[0]) > .0735
SK = BVHTree.FromPolygons(vc, [f for f in fc if not isear(f)])      # the head without its ears: locks lie on this
def near(p): h = SK.find_nearest(Vector(p)); q, n = np.array(h[0]), np.array(h[1]); return q, n, float((np.asarray(p) - q) @ n)
def hairline(y, side):
    """Lowest z that carries hair at a depth y of the side view (front to nape)."""
    return np.interp(y, [yf - .01, yf + .012, yf + .030, yf + .048, EA['y0'] - .016, EA['y0'] - .004, EA['y0'] + .002, EA['y1'] + .004, EA['y1'] + .016, yb - .035, yb + .01], [EZ + .066, EZ + .062, EZ + .052, EZ + .026, EZ - .012, EZ - .022, EZ + .022, EZ + .016, EZ - .035, EZ - .068, EZ - .072])
# scalp points, even spacing
pts = []; 
for _ in range(9000):
    d = rng.normal(size=3); d /= np.linalg.norm(d)
    if d[2] < -.75: continue
    h = BV.ray_cast(Vector(C + d * .3), Vector(-d))
    if h[0] is None: continue
    p, n = np.array(h[0]), np.array(h[1])
    if p[2] < hairline(p[1], 0) + .003 or abs(p[0]) > .088: continue
    if all(np.linalg.norm(p - q[0]) > .0148 for q in pts): pts.append((p, n))
CR = BV.find_nearest(Vector((.012, yb - .042, top)))[0]; CR = np.array(CR); print('roots', len(pts), 'crown', CR.round(3))
G = np.array([0, 0, -1.]); locks = []; info = []
for i, (p, n) in enumerate(pts):
    a = p - CR; front_ = ss(C[1] - .005, yf + .02, p[1]); nape = ss(EZ + .01, EZ - .04, p[2]) * (p[1] > C[1]); sideb = (p[2] < EZ + .035) & (p[1] < EA['y0'] + .004)
    d = a / (np.linalg.norm(a) + 1e-6); dist = np.linalg.norm(a)
    sweep = np.array([-.55 if p[0] < .025 else .55, -.55, -.25]) if p[2] > EZ + .05 else np.zeros(3)      # the fringe parts a little left of the middle
    d = d * ss(.0, .03, dist) + G * .35 + front_ * sweep * .55; sw = 1.05 * (math.sin(p[0] * 47 + 2.1 * math.sin(p[1] * 31) + 1.0) * .6 + math.sin(p[2] * 53 - p[1] * 38 + 2) * .4) * (.55 if front_ > .5 else 1)      # tousled: whole tufts turn together
    d = d / np.linalg.norm(d); d = d * math.cos(sw) + np.cross(n, d) * math.sin(sw); d += rng.normal(size=3) * .22
    L = float(np.interp(p[2], [EZ - .07, EZ, EZ + .05, top], [.050, .066, .078, .088])) * rng.uniform(.72, 1.22) * (1 - .25 * sideb); 
    if front_ > .5 and p[2] > EZ + .04: L = rng.uniform(.056, .084)
    if sideb: L = max(.018, p[2] - (EZ - .030)) * rng.uniform(.75, .95)
    lift = rng.uniform(.0, 1.0) ** 1.6 * (.05 if sideb else 1); flat = .30 if sideb else 1.; W = rng.choice([.0072, .0098, .0128]) * rng.uniform(.9, 1.1) * (.62 if sideb else .72 if front_ > .6 else 1); T = W * rng.uniform(.42, .55) * (.8 if sideb else 1)
    q = p - n * .002; c = [q]; m = 13; st = L / (m - 1); d = d - n * (d @ n); d /= np.linalg.norm(d); d = d + n * (.45 + .5 * lift); d /= np.linalg.norm(d); ok = True
    for j in range(1, m):
        t = j / (m - 1); s, nn, h = near(q); crown_ = ss(EZ + .02, EZ + .075, s[2]); want = .0050 * (.55 if sideb else 1) + flat * (.0085 + .0075 * crown_) * math.sin(min(1, t * 1.6) * math.pi / 2) + (.030 * lift + .004) * max(0, t - .35) ** 1.2 * (1 if s[2] > EZ + .02 or s[1] > C[1] else .35)
        g = G * (.10 + .22 * t); d = d + g - nn * (d @ nn) * .55 + nn * np.clip((want - h) / .010, -.7, .9) * .45; d /= np.linalg.norm(d); q = q + d * st
        inear = EA['y0'] - .002 < q[1] < EA['y1'] + .004 and q[2] < EA['z1'] + .001 and abs(q[0]) > .068
        if inear: break
        if front_ > .3 and q[1] < C[1] and q[2] < EZ + .030 + .014 * math.sin(p[0] * 70 + 2.2): break
        c.append(q)
    if len(c) < 5: continue
    c = spline(c, 22); u = np.linspace(0, 1, 22); w = W * np.interp(u, [0, .12, .4, .7, .9, 1], [.75, 1, 1, .72, .34, .07]); tt, nn_, bb = frames(c, near(c[8])[1]); a_ = np.linspace(0, 2 * math.pi, 14, endpoint=False); rid = 1 + .10 * np.cos(3 * a_ + rng.uniform(0, 6)); rows = np.array([c[k] + np.outer(np.cos(a_) * w[k] * T / W * rid, nn_[k]) + np.outer(np.sin(a_) * w[k] * rid, bb[k]) for k in range(22)])
    vv, f = grid(rows, cap0=True, cap1=True); locks.append(fix(obj(f'lock{i}', vv, f, 'hair'))); info.append(len(c))
print('locks', len(locks))
# the cap under the locks: the scalp itself, pushed out, thinning at the hairline
me = body.data.copy(); cap = bpy.data.objects.new('cap', me); sc.collection.objects.link(cap); cap.vertex_groups.clear(); app(cap, 'SUBSURF', levels=1); me = cap.data; v = vco(me); n = vno(me); lim = np.array([hairline(q[1], 0) for q in v]); inside = (v[:, 2] > lim - .002) & (np.abs(v[:, 0]) < .086) & (v[:, 2] > EZ - .08)
isocut(me, np.where(np.abs(v[:, 0]) < .086, v[:, 2] - lim, -1.)); v = vco(me); n = vno(me); bd = boundary(me); rim = v[bd]; dist = np.array([np.linalg.norm(rim - q, axis=1).min() for q in v]); hgt = .0012 + .0068 * ss(0, .022, dist); 
app(cap, 'SOLIDIFY', thickness=.006, offset=-1); v = vco(cap.data)
hh = np.r_[hgt, hgt][:len(v)] if len(v) >= 2 * len(hgt) else np.resize(hgt, len(v)); nn = np.resize(np.r_[n, n], (len(v), 3)); out_ = np.zeros(len(v)); 
base = np.array([near(q)[2] for q in v]); out_ = np.where(base > -.002, hh, 0); setco(cap.data, v + nn * out_[:, None])
only(cap); [x.select_set(True) for x in locks]; keep = [x.data.copy() for x in locks]; bpy.ops.object.join(); o = cap; o.name = 'Hair'; o.data.materials.clear(); o.data.materials.append(mat('hair'))
app(o, 'REMESH', mode='VOXEL', voxel_size=.0013); app(o, 'SMOOTH', factor=.4, iterations=2); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
for p in o.data.polygons: p.material_index = 0
v = vco(o.data); d = v - (C + [0, .01, -.02]); d /= np.linalg.norm(d, axis=1)[:, None]; k = .013 * ss(EZ - .035, EZ + .055, v[:, 2]) * (.45 + .55 * ss(-.115, -.06, v[:, 1])); k *= 1 - ss(EA['y1'] + .012, EA['y1'] - .006, v[:, 1]) * ss(EZ + .062, EZ + .030, v[:, 2])      # in front of the ear it stays on the skin
setco(o.data, v + d * k[:, None])      # fuller, as the master
for s, e in (('.L', eL), ('.R', eR)):
    r = .01415; th = np.linspace(0, math.pi, 17); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c0 = np.array(e) + [0, -.0011, 0];      # the lids lie 14.0 to 16 mm from the joint
    vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(28, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye'))
bpy.data.objects.remove(body); print('HAIR', len(o.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
