"""Step 1e: the whole detailed figure in one file: work/high.blend. Adds the raised gold trims, the linings, the inner robe behind the
front slit and the two hands."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
from mathutils.kdtree import KDTree
take('g_top'); take('g_skirt'); take('g_cape'); take('parts'); take('head'); O = bpy.data.objects
def normals(o): n = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('normal', n); return n.reshape(-1, 3).astype(float)
def attr(o, name, val): a = o.data.attributes.get(name) or o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(val, 'f4'))
def band(d, w, h=.0024): return h * (ss(0, .0025, d) * .6 + .4) * ss(w + .0012, w - .0012, d) - .0008 * np.exp(-((d - w - .001) / .0014) ** 2)      # raised braid with a stitched groove beside it
def gridco(o): R, C = o['grid'][:2]; return coords(o)[:R * C].reshape(R, C, 3)
def edge_dist(G): dc = np.linalg.norm(np.diff(G, axis=1), axis=2); L = np.c_[np.zeros(len(G)), np.cumsum(dc, 1)]; dr = np.linalg.norm(np.diff(G, axis=0), axis=2); H = np.vstack([np.cumsum(dr[::-1], 0)[::-1], np.zeros((1, G.shape[1]))]); return np.minimum(L, L[:, -1:] - L), H
def orient(o, ref):                                        # outside must look away from ref
    n = normals(o); v = coords(o); d = v - np.array(ref); d[:, 2] = 0
    if (n * d).sum(1).mean() < 0: o.data.flip_normals()
# skirt and cape
GOLD = {}
for n_, w, ref in (('Skirt', .033, (0, 0, 0)), ('Cape', .027, (0, -.15, 0))):
    o = O[n_]; orient(o, ref); G = gridco(o); s, h = edge_dist(G); d = np.minimum(s, h).ravel(); setco(o, coords(o) + normals(o) * band(d, w)[:, None]); attr(o, 'trim', (d < w) * 1.0); GOLD[n_] = w
    o.data.materials.append(mat('gold')); gi = np.array([np.mean(d[list(p.vertices)]) < w for p in o.data.polygons]); o.data.polygons.foreach_set('material_index', gi.astype(int))
# inner robe: closes the front slit, a hand's breadth behind it; the lining looks inwards all round
G = gridco(O['Skirt']); R, C = G.shape[:2]; cx = np.array([0, .005]); A = 160; an = np.linspace(-math.radians(84), math.radians(84), A); rows = []; Lr = []; AL = np.linspace(0, 2 * math.pi, 96, endpoint=False); prev = None
for i in range(4, R - 2):
    q = G[i]; t = np.unwrap(np.arctan2(q[:, 0] - cx[0], -(q[:, 1] - cx[1]))); r = np.hypot(q[:, 0] - cx[0], q[:, 1] - cx[1]); t0 = t if t[-1] > t[0] else t[::-1]; r0 = r if t[-1] > t[0] else r[::-1]; t0 = t0 - 2 * math.pi * round((t0[0]) / 2 / math.pi)
    f = lambda x: np.interp(x % (2 * math.pi), np.r_[t0, t0[0] + 2 * math.pi], np.r_[r0, r0[0]]); rr = f(AL); m = np.min([np.roll(rr, k) for k in range(-4, 5)], axis=0); F = np.fft.rfft(m); F[9:] = 0; m = np.fft.irfft(F, 96); m = np.minimum(m, np.min([np.roll(rr, k) for k in range(-1, 2)], axis=0) - .004); v = i / (R - 1)
    fr = np.interp(an % (2 * math.pi), np.r_[AL, 2 * math.pi], np.r_[m, m[0]]) - .010 - .012 * np.exp(-(an / .35) ** 2) * ss(.05, .4, v); fr += (.006 + .012 * v) * ss(.05, .3, v) * np.cos(an * 9.5 + 1.1 * np.sin(v * 3)) * np.exp(-(an / .9) ** 2) - (.006 + .010 * v) * ss(.05, .3, v) * np.exp(-(an / .9) ** 2)
    rows.append(np.c_[cx[0] + np.sin(an) * fr, cx[1] - np.cos(an) * fr, np.full(A, q[:, 2].mean() + .012 * v)]); Lr.append(np.c_[cx[0] + np.sin(AL) * (m - .030), cx[1] - np.cos(AL) * (m - .030), np.full(96, q[:, 2].mean() + .014 * v)])
vv, f = grid(np.array(rows), close_u=False); o = obj('Inner', vv, f, 'inner'); orient(o, (0, .1, 0)); d = edge_dist(gridco(o))[1].ravel(); setco(o, coords(o) + normals(o) * band(d, .022)[:, None]); o.data.materials.append(mat('gold')); o.data.polygons.foreach_set('material_index', [int(np.mean(d[list(p.vertices)]) < .022) for p in o.data.polygons])
vv, f = grid(np.array(Lr)); o = obj('Lining', vv, f, 'lining'); orient(o, (0, 0, 0)); o.data.flip_normals()
# bell sleeves: trim along the opening, lining inside; band down the front of the bodice
o = O['Top']; me = o.data; v = coords(o); n = normals(o); S = np.empty(len(v), 'f4'); me.attributes['arm_s'].data.foreach_get('value', S); x, y, z = v.T; ax = np.abs(x); tor = ss(.30, .24, ax) * (S < .45); fr = ss(.02, -.05, y); wob = noise(x * 22, z * 22, 31, 7, .5, 2.0)
disp = .015 * np.exp(-((ax - .082) / .062) ** 2 - ((z - 1.345) / .055) ** 2) * fr * tor - .0050 * np.exp(-((z - 1.282 + .25 * (ax - .08) ** 2 / .08) / .012) ** 2) * ss(.17, .12, ax) * fr * tor      # the chest under the cloth and the crease below it
an = np.arctan2(z - 1.405, .205 - ax); r_ = np.hypot(z - 1.405, .205 - ax); disp += .0034 * np.cos(an * 6.5 + 2.2 * wob + np.sign(x) * .6) * ss(.04, .10, r_) * ss(.24, .12, r_) * ss(.10, -.05, y) * tor * ss(1.24, 1.30, z)      # pulled from the armpit
ga = np.arctan2(x, -y); disp += .0050 * np.cos(ga * 13 + 1.6 * wob) * ss(1.27, 1.13, z) * tor + .0030 * np.cos(z * 105 + 2.2 * np.sin(ga * 2.3) + 2 * wob) * ss(1.09, 1.12, z) * ss(1.25, 1.16, z) * tor      # gathered into the belt, slack above it
for s_, k_ in (('.L', 1), ('.R', -1)):
    A, E, W_ = J['upperarm01' + s_][0], J['lowerarm01' + s_][0], J['wrist' + s_][0]; d1 = (E - A) / np.linalg.norm(E - A); d2 = (W_ - E) / np.linalg.norm(W_ - E); m = (x * k_ > .20) & (S > .02); q_ = ss(.75, 1.25, S)[:, None]; r1 = v - A - np.outer((v - A) @ d1, d1); r2 = v - E - np.outer((v - E) @ d2, d2); r = r1 * (1 - q_) + r2 * q_; r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; inn = .5 - .5 * r[:, 1]; w2 = noise(S * 9 + k_, r[:, 2] * 2.2, 40 + k_, 6, .5, 1.6); aw = np.arctan2(r[:, 1], r[:, 2])
    fo = lambda p: np.sign(np.cos(p)) * np.abs(np.cos(p)) ** .8
    disp[m] += (.0072 * fo((S - 1) * 19 + 1.7 * np.cos(aw) + 1.5 * w2) * np.exp(-((S - .99) / .21) ** 2) * (.25 + .75 * inn) + .0060 * fo(S * 24 + 2.1 * np.sin(aw + .7 * k_) + 1.6 * w2) * ss(.06, .16, S) * ss(.52, .30, S) + .0030 * np.cos(S * 15 + 2.6 * aw + 2 * w2) * ss(.3, .5, S) * ss(.95, .7, S))[m]      # stacked creases inside the elbow, drag lines at the shoulder, a slack twist between
v = v + n * disp[:, None]; setco(o, v); relax_ = 0; n = normals(o); me.attributes['arm_s'].data.foreach_get('value', S) if 'arm_s' in me.attributes else S.fill(0); ec = {}
for p in me.polygons:
    for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
rim = np.array(sorted({i for e, c in ec.items() if c == 1 for i in e if abs(v[i, 0]) > .33})); kd = KDTree(len(rim)); [kd.insert(v[i], int(i)) for i in rim]; kd.balance(); d = np.array([kd.find(x)[2] if abs(x[0]) > .3 else 9 for x in v]); print('arm_s', S.min(), S.max(), 'rim points', len(rim), 'rim z', v[rim][:, 2].min().round(3), v[rim][:, 2].max().round(3))
dc = np.where((v[:, 1] < -.03) & (v[:, 2] < 1.52), np.abs(v[:, 0]), 9); attr(o, 'rimd', d); setco(o, v + n * (band(d, .024) + .0018 * ss(.0142, .0128, dc))[:, None]); me.materials.append(mat('gold')); me.polygons.foreach_set('material_index', [int(np.mean(d[list(p.vertices)]) < .024 or np.mean(dc[list(p.vertices)]) < .0135) for p in me.polygons])
def inner_copy(src, name, off, keep, m):
    o = src.copy(); o.data = src.data.copy(); o.name = name; sc.collection.objects.link(o); setco(o, coords(o) - normals(o) * off); bm = bmesh.new(); bm.from_mesh(o.data)
    if keep is not None: bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(np.mean([i.index for i in f.verts]) if 0 else f)], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials[0] = mat(m); return o
inner_copy(o, 'SleeveIn', .0055, lambda f: np.mean([d[x.index] for x in f.verts]) < .30 and abs(f.calc_center_median().x) > .34, 'lining'); inner_copy(O['Cape'], 'CapeIn', .0055, None, 'capein')
# hands
for s, k in (('.L', 1), ('.R', -1)):
    me = body.data.copy(); o = bpy.data.objects.new('Hand' + s, me); sc.collection.objects.link(o); w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; dd = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().x * k > .3 and f.calc_center_median().z > .6 and (f.calc_center_median() - wv).dot(dd) > -.115)], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    if s == '.L':                                          # the closed hand: fingers broad enough to touch each other, so the shaft does not show between them
        gr = json.loads((P / 'work/grip.json').read_text()); ti = np.array(gr['axis']); hv = coords(o); gi = {g.index: g.name for g in o.vertex_groups}; wt = np.zeros((6, 4, len(hv)))
        for vx in me.vertices:
            for g in vx.groups:
                nm = gi[g.group]
                if nm.startswith('finger') and nm.endswith('.L') and nm[6] in '2345': wt[int(nm[6]), int(nm[8]), vx.index] = g.weight
        tq = hv @ ti; cen = {f: np.average(tq, weights=wt[f, 2] + wt[f, 3]) for f in range(2, 6)}; hw = {f: (np.percentile(tq[wt[f, 2] > .6], 97) - np.percentile(tq[wt[f, 2] > .6], 3)) / 2 for f in range(2, 6)}; mid = np.mean([cen[3], cen[4]]); new = {f: mid + (cen[f] - mid) * .93 for f in cen}; gap = np.mean([abs(new[a] - new[a + 1]) for a in (2, 3, 4)]); print('fingers: spacing mm', gap * 1000, 'half widths', {a: round(b * 1000, 1) for a, b in hw.items()})
        for f in range(2, 6): w_ = np.clip(wt[f, 1] * .55 + wt[f, 2] + wt[f, 3], 0, 1); kk = min(1.35, (gap / 2 + .0006) / hw[f]); hv += np.outer(w_ * (new[f] + (tq - cen[f]) * kk - tq), ti)
        setco(o, hv)
    apply(o, 'SUBSURF', levels=2); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
keep = [o.name for o in O if o.type == 'MESH' and o is not body]; print('HIGH', sum(len(O[n].data.polygons) for n in keep), keep); save('high', keep)
