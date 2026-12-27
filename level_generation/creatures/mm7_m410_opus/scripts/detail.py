"""Run by high.py: folds of vest and trousers, the vest's small scales, the knit of the cap. Folds that show in the outline go into both meshes, the rest only into the detailed one.
'VestPlain', 'TrousersPlain' and 'HatPlain' are the calm twins that low.py takes."""
g_ = np.random.default_rng(4107)
def vn(o): o.data.update(); return np.array([x.co[:] for x in o.data.vertices]), np.array([x.normal[:] for x in o.data.vertices])
FOLDS = {'Vest': [], 'Trousers': []}; TR = {n: BVHTree.FromPolygons([x.co[:] for x in bpy.data.objects[n].data.vertices], [p.vertices[:] for p in bpy.data.objects[n].data.polygons]) for n in FOLDS}
def fold(n, pts, w, h, big=0.):
    """A ridge along points near the cloth: w its half width, h its height, big the share that the game mesh gets too."""
    c = spline(np.array(pts, float), 40); q = [TR[n].find_nearest(Vector(x)) for x in c]; FOLDS[n].append((np.array([x[0][:] for x in q]), np.array([x[1][:] for x in q]), w, h, big))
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
def onv(th, z):
    d = Vector((math.sin(th), -math.cos(th), 0)); h = TR['Vest'].ray_cast(Vector((0, -.03, z)) + d * .32, -d, .32); return np.array(h[0]) if h[0] is not None else np.array([0, -.03, z]) + np.array(d) * .14
for sg in (1, -1):
    m = '.L' if sg > 0 else '.R'; A = J['upperarm01' + m][0]
    for z0, a0, a1, h, w in ((1.098, .55, 1.25, .0026, .0080), (1.118, 1.0, 1.75, .0032, .0085), (1.140, .75, 1.45, .0026, .0085), (1.166, 1.25, 1.95, .0026, .0090), (1.100, 1.75, 2.55, .0030, .0085), (1.126, 2.1, 2.9, .0026, .0085), (1.152, 1.8, 2.5, .0022, .0085)):
        fold('Vest', [onv(sg * (a0 + (a1 - a0) * q), z0 + g_.uniform(-.004, .004) - .010 * math.sin(math.pi * q)) for q in (0, .33, .66, 1)], w, h, .35)
    for a, b, h, w in (((-.030, -.10, -.075), (-.115, -.13, -.055), .0030, .0090), ((-.032, -.10, -.095), (-.105, -.13, -.125), .0032, .0095), ((-.030, .06, -.080), (-.120, .085, -.050), .0028, .0100)): a, b = A + np.array(a) * [sg, 1, 1] + jj(.004), A + np.array(b) * [sg, 1, 1] + jj(.010); fold('Vest', [a, (a + b) / 2 + [0, 0, .006], b], w, h, .25)
    KN_, HI_ = J['lowerleg01' + m][0], J['upperleg01' + m][0]
    for dz, an, sp, h, w, sl in ((.080, .25, .7, .0022, .0110, .012), (.040, -.15, 1.05, .0040, .0110, .008), (.006, .1, 1.35, .0048, .0105, -.004), (-.030, -.2, 1.05, .0040, .0105, -.010), (-.066, .2, .7, .0024, .0100, -.012)): an += g_.uniform(-.2, .2); fold('Trousers', [KN_ + np.array([math.sin(an + sp * q) * .066 * sg, math.cos(an + sp * q) * .066, dz + sl * q]) for q in (-1, -.5, 0, .5, 1)], w, h, .5)
    for a, b, h, w in (((.018, -.085, -.082), (.118, -.105, -.035), .0038, .0100), ((.024, -.085, -.098), (.136, -.095, -.072), .0042, .0105), ((.030, -.080, -.118), (.120, -.092, -.125), .0030, .0095), ((.030, .085, -.102), (.140, .080, -.082), .0034, .0120), ((.060, .090, -.035), (.156, .070, -.010), .0020, .0110)):
        z_ = np.array([0, 0, HI_[2]]); a, b = np.array(a) * [sg, 1, 1] + z_ + jj(.004), np.array(b) * [sg, 1, 1] + z_ + jj(.010); fold('Trousers', [a, (a + b) / 2 + [0, 0, -.006], b], w, h, .3)
def sub(o, n):
    m_ = o.modifiers.new('s', 'SUBSURF'); m_.levels = n; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); o.select_set(False)
def scales(u, w, id0=0.):                                    # rows from below to above: an upper scale lies over the next lower one; u, w in scale widths and rows
    q = np.zeros(len(u)); r0 = np.floor(w)
    for dj in (1, 0, -1): j = r0 + dj; uo = u + .5 * (j % 2) + .06 * np.sin(j * 5.1); du = uo - np.round(uo); dw = w - j; id_ = np.round(uo) * 7.3 + j * 3.1; rr = np.hypot(du * 1.02, (dw - .30) * .62); on = rr < .60 + .03 * np.sin(id_); q = np.where(on, .3 + 1.0 * np.clip(rr / .6, 0, 1) ** 2 * ss(-.2, .8, dw) - .9 * ss(.50, .60, rr) + .25 * np.sin(id_), q)
    return q
for n in ('Vest', 'Trousers'):
    o = bpy.data.objects[n]; sub(o, 1); v, nn = vn(o); v += nn * lift(n, v, nn, True)[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); q = bpy.data.objects.new(n + 'Plain', o.data.copy()); sc.collection.objects.link(q)
    sub(o, 3 if n == 'Vest' else 1); v, nn = vn(o); h = lift(n, v, nn, False)
    if n == 'Vest': ang = np.arctan2(v[:, 0], -(v[:, 1] + .03)); s_ = scales(ang * .135 / .0088, -v[:, 2] / .0066); h += .00055 * s_ * np.clip(1 - np.abs(v[:, 0]) / .30, .4, 1) * (.75 + .5 * noise(v[:, 0] * 14, v[:, 2] * 11 + v[:, 1] * 9, 5))
    else: h += .0004 * noise(v[:, 0] * 60, v[:, 2] * 45 + v[:, 1] * 40, 9, 7, 1, 3)
    v += nn * h[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); print('detail', n, len(v), 'relief mm', (1000 * h.min()).round(1), (1000 * h.max()).round(1))
def capscales(o, axis_z=1.):
    sub(o, 2); v, nn = vn(o); c = v.mean(0); a_ = np.arctan2(v[:, 1] - c[1], v[:, 0] - c[0]); v += nn * (.0005 * scales(a_ * .095 / .0088, -v[:, 2] / .0066))[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
def twin(o): q = bpy.data.objects.new(o.name + 'Plain', o.data.copy()); sc.collection.objects.link(q); [q.__setitem__(k, o[k]) for k in ('grid', 'pr', 'pc', 'sheet') if k in o]
for n in ('Cap.L', 'Cap.R', 'Collar', 'Tab_FL', 'Tab_FR', 'Tab_BL', 'Tab_BR'): o = bpy.data.objects[n]; twin(o); capscales(o)
o = bpy.data.objects['Hat']; twin(o); sub(o, 2); v, nn = vn(o); u = np.arctan2(v[:, 0], -(v[:, 1] + .03)); zl = v[:, 2] - (EZH := J['eye.L'][0][2] + .024) + .0155 * (1 - np.cos(u)); rim = ss(.036, .031, zl)
rib = np.sin(u * 64); kn = np.sin(u * 46) * (.55 + .45 * np.sin(v[:, 2] * 2 * math.pi / .0058 + np.sign(np.sin(u * 46)) * 1.2)); h = rim * .0011 * rib + (1 - rim) * .00085 * kn * ss(.21, .15, zl); v += nn * h[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
