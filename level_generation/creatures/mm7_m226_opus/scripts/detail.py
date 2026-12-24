"""Run by high.py: folds, quilting and seams of the jerkin, scaled leather and folds of the trousers. Folds that show in the outline go into both meshes, the rest only
into the detailed one. 'JerkinPlain' and 'TrousersPlain' are the calm twins that low.py thins."""
g_ = np.random.default_rng(2267)
def smooth_(o, it, w):                                     # the simulation's fine ripples look like noise: calm them, keep the big shape
    e = np.array(o.data.edge_keys); v = np.array([x.co[:] for x in o.data.vertices]); n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(it):
        a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); v += (a / n - v) * w(v)[:, None]
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
def vn(o): o.data.update(); return np.array([x.co[:] for x in o.data.vertices]), np.array([x.normal[:] for x in o.data.vertices])
FOLDS = {'Jerkin': [], 'Trousers': []}
def fold(n, pts, w, h, big=0.):
    """A ridge along points near the cloth: w its half width, h its height, big the share that the game mesh gets too."""
    t = BVHTree.FromObject(bpy.data.objects[n], bpy.context.evaluated_depsgraph_get()); c = spline(np.array(pts, float), 40); q = [t.find_nearest(Vector(x)) for x in c]; FOLDS[n].append((np.array([x[0][:] for x in q]), np.array([x[1][:] for x in q]), w, h, big))
def lift(n, v, nn, big):
    d = np.zeros(len(v)); par = np.linspace(0, 1, 40)
    for c, cn, w, h, b in FOLDS[n]:
        k = b if big else 1 - b
        if k == 0: continue
        near = np.nonzero((np.abs(v - c.mean(0)) < np.ptp(c, 0) / 2 + 3.2 * w + .01).all(1))[0]
        if not len(near): continue
        D = np.linalg.norm(v[near][:, None] - c[None], axis=2); i = D.argmin(1); r = D.min(1); e = np.sin(np.pi * np.clip(par[i] * .94 + .03, 0, 1)) ** .6; ww = w * (.55 + .45 * e); face = np.clip((nn[near] * cn[i]).sum(1) * 2, 0, 1)
        d[near] += k * h * e * face * (np.exp(-(r / ww) ** 2) - .42 * np.exp(-((r - 1.75 * ww) / (.75 * ww)) ** 2))
    return d
def jj(s=.006): return g_.uniform(-s, s, 3)
AXY = -.030
def onj(th, z, t=BVHTree.FromObject(bpy.data.objects['Jerkin'], bpy.context.evaluated_depsgraph_get())):      # th: 0 in front, + to his left
    d = Vector((math.sin(th), -math.cos(th), 0)); h = t.ray_cast(Vector((0, AXY, z)), d, .4); return np.array(h[0]) if h[0] else np.array([0, AXY, z]) + np.array(d) * .14
J_, T_o = bpy.data.objects['Jerkin'], bpy.data.objects['Trousers']; ZB = belt.max()
smooth_(J_, 14, lambda v: .5 * ss(ZB + .004, ZB + .03, v[:, 2]) * ss(.50, .46, np.abs(v[:, 0]))); smooth_(T_o, 6, lambda v: .4 * ss(.44, .47, v[:, 2]))
v = np.array([x.co[:] for x in T_o.data.vertices]); tb = BVHTree.FromObject(T_o, bpy.context.evaluated_depsgraph_get()); w_ = ss(.050, .030, np.abs(v[:, 0])) * ss(0, .03, v[:, 1]) * ss(.835, .865, v[:, 2])      # no crease between the buttocks: the leather spans it
for i in np.nonzero(w_ > .01)[0]:
    y = [h[0].y for h in (tb.ray_cast(Vector((sg * .058, .4, v[i, 2])), Vector((0, -1, 0)), .5) for sg in (1, -1)) if h[0]]
    if len(y) == 2: v[i, 1] += (np.mean(y) + .003 - v[i, 1]) * w_[i]
T_o.data.vertices.foreach_set('co', v.ravel()); T_o.data.update()
for k in (1, -1):
    m = '.L' if k > 0 else '.R'; A, E_, W_ = (J[x + m][0] for x in ('upperarm01', 'lowerarm01', 'wrist'))
    for a, b, h, w in (((.196, -.075, 1.268), (.105, -.150, 1.292), .0042, .0095), ((.190, -.080, 1.252), (.120, -.150, 1.228), .0050, .0100), ((.182, -.070, 1.232), (.140, -.130, 1.166), .0036, .0085), ((.200, .045, 1.270), (.095, .085, 1.296), .0040, .0100), ((.190, .050, 1.248), (.085, .085, 1.215), .0048, .0110), ((.180, .045, 1.225), (.125, .075, 1.150), .0034, .0085)):
        a, b = np.array(a) * [k, 1, 1] + jj(.004), np.array(b) * [k, 1, 1] + jj(.014); fold('Jerkin', [a, (a + b) / 2 + [0, 0, .006 + jj()[0]], b], w, h * g_.uniform(.85, 1.15), .35)
    for l, an, sp, h, w, sl in ((-.066, .3, .9, .0030, .0090, .018), (-.032, -.1, 1.35, .0052, .0100, .010), (-.004, .15, 1.6, .0060, .0095, -.006), (.026, -.2, 1.3, .0050, .0100, -.012), (.060, .2, .85, .0030, .0090, -.020)):      # inside the elbow
        up_, lo_ = (E_ - A) / np.linalg.norm(E_ - A), (W_ - E_) / np.linalg.norm(W_ - E_); d = up_ if l < 0 else lo_; f_ = np.array([-k * .25, -1., .15]); f_ -= d * (f_ @ d); f_ /= np.linalg.norm(f_); s_ = np.cross(d, f_); an += g_.uniform(-.25, .25); fold('Jerkin', [E_ + d * (l + sl * q + g_.uniform(-.003, .003)) + (f_ * math.cos(an + sp * q) + s_ * math.sin(an + sp * q)) * .058 for q in (-1, -.5, 0, .5, 1)], w, h, .55)
    for t0, t1, a0, a1, h in ((.22, .62, -.9, .5, .0026), (.35, .80, 1.6, 2.6, .0024), (1.25, 1.55, .9, 2.1, .0022)):      # long slanting pulls along the sleeve
        P_ = []
        for q in np.linspace(0, 1, 5): t = t0 + (t1 - t0) * q; c = A + (E_ - A) * t if t < 1 else E_ + (W_ - E_) * (t - 1); d = (E_ - A if t < 1 else W_ - E_); d = d / np.linalg.norm(d); f_ = np.array([0, -1., 0]); f_ -= d * (f_ @ d); f_ /= np.linalg.norm(f_); s_ = np.cross(d, f_); an = a0 + (a1 - a0) * q; P_.append(c + (f_ * math.cos(an) + s_ * math.sin(an)) * .062)
        fold('Jerkin', P_, .010, h, .3)
    KN_, HI_ = J['lowerleg01' + m][0], J['upperleg01' + m][0]
    for dz, an, sp, h, w, sl in ((.075, .25, .8, .0028, .0110, .012), (.036, -.15, 1.2, .0050, .0110, .008), (.004, .1, 1.45, .0060, .0105, -.004), (-.030, -.2, 1.15, .0048, .0105, -.010), (-.062, .2, .75, .0028, .0100, -.012)): an += g_.uniform(-.2, .2); fold('Trousers', [KN_ + np.array([math.sin(an + sp * q) * .072 * k, math.cos(an + sp * q) * .072, dz + sl * q]) for q in (-1, -.5, 0, .5, 1)], w, h, .55)
    for a, b, h, w in (((.018, -.085, .858), (.112, -.105, .905), .0042, .0100), ((.024, -.085, .842), (.128, -.095, .868), .0046, .0105), ((.030, -.080, .822), (.112, -.092, .815), .0034, .0095), ((.030, .085, .838), (.135, .080, .858), .0036, .0120), ((.060, .090, .905), (.150, .070, .930), .0022, .0110)):
        a, b = np.array(a) * [k, 1, 1] + jj(.004), np.array(b) * [k, 1, 1] + jj(.010); fold('Trousers', [a, (a + b) / 2 + [0, 0, -.006 + jj()[0]], b], w, h * g_.uniform(.85, 1.15), .3)
for z0, a0, a1, h, w in ((.028, -.75, -.12, .0036, .0080), (.046, -1.25, -.55, .0042, .0085), (.068, -.95, -.25, .0030, .0080), (.034, .22, .95, .0040, .0080), (.058, .55, 1.35, .0044, .0085), (.082, .20, .80, .0026, .0080), (.030, 1.45, 2.25, .0038, .0085), (.054, 1.75, 2.75, .0040, .0090), (.030, 2.55, 3.35, .0034, .0085), (.076, 2.35, 3.05, .0024, .0085), (.044, 3.30, 4.15, .0042, .0090), (.070, 3.65, 4.45, .0030, .0085), (.030, 4.15, 4.85, .0038, .0080)):
    fold('Jerkin', [onj(a0 + (a1 - a0) * q, ZB + z0 + g_.uniform(-.004, .004) - .010 * math.sin(math.pi * q)) for q in (0, .33, .66, 1)], w, h, .3)
for n in ('Jerkin', 'Trousers'):
    o = bpy.data.objects[n]; v, nn = vn(o); v += nn * lift(n, v, nn, True)[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); q = bpy.data.objects.new(n + 'Plain', o.data.copy()); sc.collection.objects.link(q)
    m_ = o.modifiers.new('s', 'SUBSURF'); m_.levels = 2; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); o.select_set(False); v, nn = vn(o); h = lift(n, v, nn, False)
    if n == 'Jerkin':
        gr = lambda d: -.0021 * np.exp(-(d / .0024) ** 2) + .0014 * (1 - np.exp(-(d / .0125) ** 2)); arm = np.abs(v[:, 0]) > .205; ang = np.arctan2(v[:, 0], -(v[:, 1] - AXY)); rad = np.hypot(v[:, 0], v[:, 1] - AXY); N_ = 20; ph = (ang + .10 * np.sin(6 * (v[:, 2] - 1.06)) * np.sin(ang)) / (2 * math.pi) * N_ + .5; sp = 2 * math.pi * rad / N_; k_ = np.round(ph); d = np.abs(ph - k_) * sp; z = v[:, 2].copy()
        for sd, k in (('.L', 1), ('.R', -1)):              # sleeves: channels along the arm
            m = arm & (v[:, 0] * k > 0); A, E_, W_ = (J[x + sd][0] for x in ('upperarm01', 'lowerarm01', 'wrist')); d1, d2 = E_ - A, W_ - E_; L1, L2 = np.linalg.norm(d1), np.linalg.norm(d2); p = v[m]; t1 = (p - A) @ d1 / L1; t2 = (p - E_) @ d2 / L2; s_ = ss(-.05, .05, t2)[:, None]; dr = d1 / L1 * (1 - s_) + d2 / L2 * s_; dr /= np.linalg.norm(dr, axis=1)[:, None]; c = np.where(t2[:, None] > 0, E_ + np.outer(t2, d2 / L2), A + np.outer(np.minimum(t1, L1), d1 / L1)); r = p - c; r -= dr * (r * dr).sum(1)[:, None]; o_ = np.array([k, 0, .35]) - dr * (dr @ [k, 0, .35])[:, None]; o_ /= np.linalg.norm(o_, axis=1)[:, None]; y = np.cross(dr, o_); a = np.arctan2((r * y).sum(1), (r * o_).sum(1)) / (2 * math.pi) * 9 + .5; k_[m] = np.round(a) + 40 * k; rr = np.linalg.norm(r, axis=1); d[m] = np.abs(a - np.round(a)) * 2 * math.pi * rr / 9; z[m] = np.where(t2 > 0, L1 + t2, t1)
        pk = np.sin(z * 2 * math.pi / .0125 + k_ * 2.4 + 1.3 * np.sin(z * 31 + k_)) * np.exp(-(d / .0075) ** 2) * (d > .0012); q = gr(d) + .00040 * pk; ah = np.abs(np.abs(v[:, 0]) - .205 - .006 * np.sin(9 * v[:, 2])); up_ = ss(1.19, 1.23, v[:, 2]); q = q * (1 - up_ * np.exp(-(ah / .007) ** 2)) + up_ * (-.0026 * np.exp(-(ah / .0030) ** 2) + .0016 * np.exp(-((ah - .0065) / .0040) ** 2)); h += q * ss(ZB - .005, ZB + .02, v[:, 2]) * (1 - .85 * np.clip(np.abs(h + lift(n, v, nn, True)) / .0016, 0, 1))      # a fold runs over the quilting
    else:
        uw, zw = .0185, .0145; q = np.zeros(len(v)); cx = np.where(v[:, 0] > 0, 1, -1); c0 = np.array([np.interp(v[:, 2], [.37, .509, .915, 1.03], [.165, .151, .108, .0]) * cx, np.full(len(v), -.004)]); an = np.arctan2(v[:, 1] - c0[1], v[:, 0] - c0[0]); R_ = np.interp(v[:, 2], [.37, .509, .70, .915], [.060, .068, .088, .100]); u_ = an * R_ / uw; w_ = -v[:, 2] / zw; r0 = np.floor(w_)
        for dj in (1, 0, -1):                             # rows from below to above: an upper scale lies over the next lower one
            j = r0 + dj; uo = u_ + .5 * (j % 2) + .06 * np.sin(j * 5.1); du = uo - np.round(uo); dw = w_ - j; id_ = np.round(uo) * 7.3 + j * 3.1; rr = np.hypot(du * 1.02, (dw - .30) * .62); on = rr < .60 + .03 * np.sin(id_); q = np.where(on, .00030 + .00105 * np.clip(rr / .6, 0, 1) ** 2 * ss(-.2, .8, dw) - .0009 * ss(.50, .60, rr) + .00022 * np.sin(id_), q)
        h += q * (.55 + .45 * noise(v[:, 0] * 14, v[:, 2] * 11 + v[:, 1] * 9, 5) * 1.5).clip(.3, 1.15) * ss(1.0, .97, v[:, 2])
    v += nn * h[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    for p in o.data.polygons: p.use_smooth = True
    print('detail', n, len(v), 'relief mm', (1000 * h.min()).round(1), (1000 * h.max()).round(1), 'folds', len(FOLDS[n]))
