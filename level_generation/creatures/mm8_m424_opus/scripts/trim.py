"""Step 1f: the white lapels of the vest (one band from the belt round the neck and back) and the shirt's front band with its low collar,
laid along the necklines of the simulated cloth. Writes work/trim.blend."""
exec(open(__file__.replace('trim.py', 'helpers.py')).read())
def neckline(n, zmin):
    with bpy.data.libraries.load(str(P / f'work/cloth_{n}.blend')) as (a, b): b.objects = [n]
    me = b.objects[0].data; ec = {}
    for p in me.polygons:
        for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
    nb = {}
    for (a, b_), c in ec.items():
        if c == 1: nb.setdefault(a, []).append(b_); nb.setdefault(b_, []).append(a)
    co = np.array([v.co[:] for v in me.vertices]); loops = []; seen = set()
    for s0 in nb:
        if s0 in seen: continue
        l = [s0]; seen.add(s0)
        while True:
            x = [x for x in nb[l[-1]] if x not in seen]
            if not x: break
            l.append(x[0]); seen.add(x[0])
        loops.append(l)
    l = max((l for l in loops if co[l][:, 2].max() > 1.45 and np.abs(co[l][:, 0]).max() < .17 and np.abs(co[l][:, 0].mean()) < .03), key=len); q = co[l]; q = np.roll(q, -q[:, 2].argmin(), 0)
    if q[len(q) // 4, 0] < 0: q = q[::-1]                   # from the point of the V up his left side, round the neck, down the right
    q = np.vstack([q, q[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    return BVHTree.FromPolygons(co.tolist(), [p.vertices[:] for p in me.polygons]), lambda s: np.array([np.interp(s * d[-1], d, q[:, i]) for i in range(3)])
def band(name, src, zmin, N, inner, outer, off, th, stand, m, under, over=.0045, ext=None):
    """inner/outer: how far the band reaches over the edge and onto the cloth (functions of |t|, 0 behind the neck, 1 at the point)."""
    B, pt = src; path = np.array([pt(s) for s in np.linspace(.004, .996, N)]); BU = under
    for _ in range(14): path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    t = np.linspace(-1, 1, N); f = np.abs(t); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; T[1:-1] = (T[:-2] + 2 * T[1:-1] + T[2:]) / 4; M = 14; rows = []
    def on(p): h = B.find_nearest(Vector(p)); return np.array(h[0]), np.array(h[1])
    for i in range(N):
        q, n = on(path[i]); c = np.array([0, path[i][1] if f[i] > .35 else 0, 0]); sd = np.cross(T[i], n); sd /= np.linalg.norm(sd); sd *= np.sign(sd @ (path[i] - [0, -.03, path[i][2] + (.3 if f[i] > .3 else 0)])) or 1
        if f[i] > .3: sd *= np.sign(sd[0] * path[i][0]) or 1
        S = []; w0, w1 = np.interp(f[i], *inner), np.interp(f[i], *outer); st = np.interp(f[i], *stand); x = q.copy(); xs = np.linspace(0, w1, M); prev = x; r = []
        for j in range(M):
            if j:
                g = sd - n * (sd @ n); g /= np.linalg.norm(g); p = prev + g * (xs[1]); q2, n2 = on(p); n = n * .5 + n2 * .5; n /= np.linalg.norm(n); prev = q2; x = q2
            u_ = j / (M - 1); r.append(x + n * (off + .0022 * math.sin(math.pi * u_) + over * ss(.72, .99, f[i]) * (t[i] > 0)) + np.array([0, 0, 1.]) * st * (1 - u_) ** 1.8)
        inn = r[0] - sd * w0 + np.array([0, 0, 1.]) * st * .1; r = [r[0] * (1 - a) + inn * a for a in (1, .5)] + r; rows.append(r)
    rows = np.array(rows)
    for _ in range(5): rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4
    if ext:                                                # the ends run on under the belt
        for e, k in ((0, 1), (-1, -2)): g = rows[e] - rows[k]; rows[e] += np.array([0, 0, -ext]) 
    du = np.gradient(rows, axis=0); dv = np.gradient(rows, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; c = np.array([0, -.03, 1.35])
    if ((rows - c) * n).sum() < 0: n = -n
    full = np.concatenate([rows + n * th, (rows - n * .0012)[:, ::-1]], 1); v, fc = grid(full, cap0=True, cap1=True); return fix(obj(name, v, fc, m))
band('Collar', neckline('shirt', 1.36), 1.36, 100, ([0, 1], [.001, .006]), ([0, .4, 1], [.026, .026, .022]), .0016, .0018, ([0, .35, .7, 1], [.017, .015, .004, 0]), 'shirt', None, .003)
band('Lapel', neckline('vest', 1.13), 1.13, 120, ([0, .6, 1], [.004, .006, .014]), ([0, .3, 1], [.040, .040, .032]), .0028, .0026, ([0, .3, .5, 1], [.004, .003, 0, 0]), 'fleece', None, .0035, .016)
bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/trim.blend'))
