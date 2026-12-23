"""Step 1e: the open collar, laid along the neckline of the simulated shirt. Writes work/collar.blend."""
exec(open(__file__.replace('collar.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/cloth_shirt.blend')) as (a, b): b.objects = ['shirt']
sh = bpy.data.objects['shirt']; sc.collection.objects.link(sh); me = sh.data
ec = {}
for p in me.polygons:
    for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
nb = {}
for (a, b), c in ec.items():
    if c == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
co = np.array([v.co[:] for v in me.vertices]); loops = []; seen = set()
for s0 in nb:
    if s0 in seen: continue
    l = [s0]; seen.add(s0)
    while True:
        n = [x for x in nb[l[-1]] if x not in seen]
        if not n: break
        l.append(n[0]); seen.add(n[0])
    loops.append(l)
neck = max((l for l in loops if co[l][:, 2].mean() > 1.3 and np.abs(co[l][:, 0]).max() < .2), key=len); q = co[neck]
tip = q[:, 2].argmin(); q = np.roll(q, -tip, 0)
if q[len(q) // 4, 0] < 0: q = q[::-1]                       # starts at the point of the V, up his left side, round the neck
d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; L = d[-1]; Q = np.vstack([q, q[:1]])
pt = lambda s: np.array([np.interp(s * L, d, Q[:, i]) for i in range(3)])
zs = np.array([pt(s)[2] for s in np.linspace(0, .5, 400)]); s_start = np.linspace(0, .5, 400)[np.argmax(zs > 1.405)]
N = 90; path = np.array([pt(s) for s in np.linspace(s_start, 1 - s_start, N)])
for _ in range(6): path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
BS = BVHTree.FromObject(sh, bpy.context.evaluated_depsgraph_get()); t = np.linspace(-1, 1, N); f = np.abs(t); mid = path[N // 2]
c0 = np.array([0, path[:, 1].mean() * .5 + mid[1] * .5 - .02, 0]); o_ = path - c0; o_[:, 2] = 0; o_ /= np.linalg.norm(o_, axis=1)[:, None]
stand = np.interp(f, [0, .4, .75, 1], [.034, .030, .014, .004]); width = np.interp(f, [0, .35, .6, .8, .93, 1], [.052, .054, .062, .080, .096, .090]); rows = []; M = 18
def on(p): h = BS.find_nearest(Vector(p)); return np.array(h[0]), np.array(h[1])
for i in range(N):                                         # stand, fold, then a flat leaf that walks over the shirt to its edge
    sd = np.sign(path[i][0]) or 1; k = ss(.45, .97, f[i]); g = o_[i] * (1 - k) + np.array([.80 * sd, 0, -.60]) * k; up = np.array([0, 0, 1.]); S = [path[i]]; Nn = [on(path[i] + o_[i] * .01)[1]]; ds = width[i] / M
    for _ in range(M):
        n_ = Nn[-1]; t_ = g - n_ * (g @ n_); t_ /= np.linalg.norm(t_); q, n2 = on(S[-1] + t_ * ds); S.append(q); n2 = Nn[-1] * .6 + n2 * .4; Nn.append(n2 / np.linalg.norm(n2))
    base = path[i] - up * .006 - o_[i] * .002; r = [base, path[i] + up * stand[i] * .55 + o_[i] * .001, path[i] + up * stand[i] + o_[i] * .003, path[i] + up * (stand[i] + .003) + o_[i] * .008]
    for m in range(2, M + 1): u_ = m / M; h = .0052 + .0025 * math.sin(math.pi * u_) + stand[i] * (1 - u_) ** 1.7 + .0012 * math.sin(7 * t[i] + 5 * u_); r.append(S[m] + Nn[m] * h + up * stand[i] * .25 * (1 - u_) ** 2)
    rows.append(r)
rows = np.array(rows)
for _ in range(6): rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4
for i in range(N):
    for j in range(5, rows.shape[1]):
        q, n_ = on(rows[i, j]); dd = (rows[i, j] - q) @ n_
        if dd < .0048: rows[i, j] += n_ * (.0048 - dd)
du = np.gradient(rows, axis=0); dv = np.gradient(rows, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
if (n[N // 2, 12] @ o_[N // 2]) < 0: n = -n
for _ in range(3): n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
th = .0019; full = np.concatenate([rows + n * th, (rows - n * th)[:, ::-1]], axis=1)
v, fc = grid(full, cap0=True, cap1=True); fix(obj('Collar', v, fc, 'shirt'))
for o in list(bpy.data.objects):
    if o.name != 'Collar': bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/collar.blend'))
