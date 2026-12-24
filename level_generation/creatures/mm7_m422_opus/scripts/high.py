"""Step 1f: the whole detailed figure in one file: work/high.blend/.npz. Adds the raised gold trims, the front band with its hook reliefs, sewn creases and
the linings."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
from mathutils.kdtree import KDTree
take('g_top'); take('g_skirt'); take('g_cape'); take('parts'); take('head'); take('hair'); O = bpy.data.objects; WAIST = .930; WZ = .917
def normals(o): n = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('normal', n); return n.reshape(-1, 3).astype(float)
def attr(o, name, val): a = o.data.attributes.get(name) or o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(val, 'f4'))
def band(d, w, h=.0024): return h * (ss(0, .0025, d) * .6 + .4) * ss(w + .0012, w - .0012, d) - .0008 * np.exp(-((d - w - .001) / .0014) ** 2)
def gridco(o): R, C = o['grid'][:2]; return coords(o)[:R * C].reshape(R, C, 3)
def orient(o, ref):
    n = normals(o); v = coords(o); d = v - np.array(ref); d[:, 2] = 0
    if (n * d).sum(1).mean() < 0: o.data.flip_normals()
HB = .024; Z0 = 1.262
def hooks(x, z):
    """Relief of the front band: raised edges, C-shaped hooks every 11 cm with small marks between them. 0..1; dark = the recess."""
    q = np.mod(z - .02, .1125) - .056; r = np.hypot((x - .002) * 1.0, q * .92); an = np.arctan2(q, x - .002); c = np.exp(-((r - .0125) / .0032) ** 2) * ss(2.6, 2.2, np.abs(np.abs(an) - np.pi) * 0 + np.abs(an - np.pi * 0)) if False else np.exp(-((r - .0125) / .0032) ** 2) * (1 - ss(.75, .45, np.abs(an))); m = np.exp(-((np.abs(np.abs(q) - .040) - .0) / .0030) ** 2) * ss(.013, .010, np.abs(x)); return np.maximum(c, .8 * m)
def bandrel(ax, x, z): return .0026 * ss(HB + .0014, HB - .0010, ax) + .0014 * ss(HB - .0065, HB - .0045, ax) * ss(HB + .0014, HB - .0010, ax) + 0 * z
# coat skirt: hem trim, front band
o = O['Skirt']; orient(o, (0, 0, 0)); G = gridco(o); dr = np.linalg.norm(np.diff(G, axis=0), axis=2); h_ = np.vstack([np.cumsum(dr[::-1], 0)[::-1], np.zeros((1, G.shape[1]))]).ravel(); v = coords(o); ax = np.where(v[:, 1] < 0, np.abs(v[:, 0]), 9.); d = band(h_, .020); fr = bandrel(ax, v[:, 0], v[:, 2]); setco(o, v + normals(o) * np.maximum(d, fr)[:, None]); attr(o, 'trim', (h_ < .020) | (ax < HB))
o.data.materials.append(mat('gold')); o.data.materials.append(mat('golddark')); o.data.polygons.foreach_set('material_index', [1 if np.mean(h_[list(p.vertices)]) < .020 or np.mean(ax[list(p.vertices)]) < HB else 0 for p in o.data.polygons])
# cape: trim round its lower edge and sides
o = O['Cape']; orient(o, (0, -.15, 0)); G = gridco(o); dr = np.linalg.norm(np.diff(G, axis=0), axis=2); h_ = np.vstack([np.cumsum(dr[::-1], 0)[::-1], np.zeros((1, G.shape[1]))]).ravel(); setco(o, coords(o) + normals(o) * band(h_, .018)[:, None]); attr(o, 'trim', h_ < .018); o.data.materials.append(mat('gold')); o.data.polygons.foreach_set('material_index', [int(np.mean(h_[list(p.vertices)]) < .018) for p in o.data.polygons])
# lining of the coat: a plain ring inside the folds
G = gridco(O['Skirt']); R, C = G.shape[:2]; Lr = []; AL = np.linspace(0, 2 * math.pi, 96, endpoint=False)
for i in range(3, R - 1):
    q = G[i]; t = np.mod(np.arctan2(q[:, 0], -q[:, 1]), 2 * np.pi); r = np.hypot(q[:, 0], q[:, 1]); s_ = np.argsort(t); rr = np.interp(AL, np.r_[t[s_] - 2 * np.pi, t[s_], t[s_] + 2 * np.pi], np.tile(r[s_], 3)); m = np.min([np.roll(rr, k) for k in range(-4, 5)], axis=0); F = np.fft.rfft(m); F[9:] = 0; m = np.minimum(np.fft.irfft(F, 96), m); zz = np.interp(AL, np.r_[t[s_] - 2 * np.pi, t[s_], t[s_] + 2 * np.pi], np.tile(q[s_, 2], 3)); Lr.append(np.c_[np.sin(AL) * (m - .012), -np.cos(AL) * (m - .012), zz + .010 * i / R])
vv, f = grid(np.array(Lr)); o = obj('Lining', vv, f, 'coatin'); orient(o, (0, 0, 0)); o.data.flip_normals()
# bodice and sleeves: creases that gravity and the arm make, front band
o = O['Top']; me = o.data; v = coords(o); n = normals(o); S = np.empty(len(v), 'f4'); me.attributes['arm_s'].data.foreach_get('value', S); x, y, z = v.T; ax = np.abs(x); tor = ss(.27, .21, ax) * (S < .45); fr = ss(.02, -.05, y); wob = noise(x * 22, z * 22, 31, 7, .5, 2.0); keepf = ss(HB + .005, HB + .03, np.where(y < 0, ax, 9))
an = np.arctan2(z - 1.275, .195 - ax); r_ = np.hypot(z - 1.275, .195 - ax); disp = .0046 * np.cos(an * 5.5 + 1.2 * wob + np.sign(x) * .6) * ss(.03, .07, r_) * ss(.17, .08, r_) * tor * ss(1.12, 1.18, z)      # pulled from the armpit
ga = np.arctan2(x, -y); disp += .0046 * np.cos(ga * 13 + 1.1 * wob) * ss(1.085, .955, z) * tor * keepf + .0016 * np.cos(ga * 5 + .8 * wob + 1) * ss(1.24, 1.05, z) * tor * keepf      # gathered into the belt, long soft pulls above it
sm_ = np.exp(-((S - .085) / .010) ** 2) * (ax > .15); disp += -.0016 * sm_ + .0016 * np.cos(np.arctan2(y, z - 1.30) * 6 + wob) * ss(.09, .13, S) * ss(.34, .16, S)      # shoulder seam, the sleeve's fullness starts from it
for s_, k_ in (('.L', 1), ('.R', -1)):
    A, E, W_ = J['upperarm01' + s_][0], J['lowerarm01' + s_][0], J['wrist' + s_][0]; d1 = (E - A) / np.linalg.norm(E - A); d2 = (W_ - E) / np.linalg.norm(W_ - E); m = (x * k_ > .19) & (S > .02); q_ = ss(.75, 1.25, S)[:, None]; r1 = v - A - np.outer((v - A) @ d1, d1); r2 = v - E - np.outer((v - E) @ d2, d2); r = r1 * (1 - q_) + r2 * q_; r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; inn = .5 - .5 * r[:, 1]; w2 = noise(S * 9 + k_, r[:, 2] * 2.2, 40 + k_, 6, .5, 1.6); aw = np.arctan2(r[:, 1], r[:, 2]); fo = lambda p: np.sign(np.cos(p)) * np.abs(np.cos(p)) ** .8
    disp[m] += (.0062 * fo((S - 1) * 15 + 2.3 * np.sin(aw + .5 * k_) + .7 * w2) * np.exp(-((S - .98) / .21) ** 2) * (.25 + .75 * inn) + .0016 * np.cos(S * 6 + 2.0 * aw + 1.2 * w2) * ss(.25, .45, S) * ss(1.85, 1.6, S))[m]      # a few diagonal folds at the elbow, otherwise plain
v = v + n * disp[:, None]; setco(o, v); n = normals(o); me.attributes['arm_s'].data.foreach_get('value', S); ec = {}
for p in me.polygons:
    for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
bd = sorted({i for e, c in ec.items() if c == 1 for i in e}); rim = np.array([i for i in bd if abs(v[i, 0]) > .33]); kd = KDTree(len(rim)); [kd.insert(v[i], int(i)) for i in rim]; kd.balance(); d = np.array([kd.find(x_)[2] if abs(x_[0]) > .3 else 9 for x_ in v]); nr = [i for i in bd if abs(v[i, 0]) < .13 and v[i, 1] < .0 and v[i, 2] > 1.2]; kn_ = KDTree(len(nr)); [kn_.insert(v[i], int(i)) for i in nr]; kn_.balance(); dn = np.array([kn_.find(x_)[2] if abs(x_[0]) < .16 and x_[2] > 1.15 else 9 for x_ in v])
v = v + n * (.0030 * ss(.0450, .0425, d) + .0008 * ss(.006, .003, d) - .0010 * np.exp(-((d - .0465) / .0016) ** 2))[:, None] * (d < 1)[:, None]      # the plain turned cuff
dc = np.where((v[:, 1] < -.03) & (v[:, 2] < Z0 + .02), np.abs(v[:, 0]), 9); attr(o, 'rimd', d); setco(o, v + n * (-.0006 * (dc < HB))[:, None]); nb_ = {}
for e, c in ec.items():
    if c == 1 and max(v[e[0], 2], v[e[1], 2]) > 1.2 and abs(v[e[0], 0]) < .14: nb_.setdefault(e[0], []).append(e[1]); nb_.setdefault(e[1], []).append(e[0])
st_ = min(nb_, key=lambda i: v[i, 2] + 9 * (v[i, 1] > 0)); LP = [st_, nb_[st_][0]]
while (nx_ := [i for i in nb_[LP[-1]] if i != LP[-2]]) and nx_[0] != st_: LP.append(nx_[0])
q_ = v[LP]; q_ = np.array([spline(np.vstack([q_, q_[:1]]), 160)[:-1]])[0]
for _ in range(10): q_ = (np.roll(q_, 1, 0) + 2 * q_ + np.roll(q_, -1, 0)) / 4
tube('Neck_rim', q_, .0046, 'gold', up=(0, -1, .2), S=12, closed=True)      # the coat's rolled gold edge round the V
# the front band over the bodice is its own strip, straight and slightly raised, its side edges turned under
T2 = BVHTree.FromPolygons(coords(o).tolist(), [p.vertices[:] for p in me.polygons]); FC, FR_ = 41, 160; xs = np.linspace(-HB, HB, FC); zs = np.linspace(Z0 + .001, WZ + .030, FR_); Y = np.array([[(lambda h_: np.nan if h_[0] is None else h_[0].y)(T2.ray_cast(Vector((x_, -.4, z_)), Vector((0, 1, 0)), .6)) for x_ in xs] for z_ in zs]); Y[:, 0:3] = np.nan; Y[:, -3:] = np.nan
for r_i in range(FR_): g_ = np.isfinite(Y[r_i]); Y[r_i] = np.interp(xs, xs[g_], Y[r_i][g_]) if g_.sum() > 3 else np.nan
good = np.isfinite(Y[:, FC // 2]); Y = np.array([np.interp(-zs, -zs[good], Y[good, c_]) for c_ in range(FC)]).T
for _ in range(6): q_ = np.pad(Y, 1, mode='edge'); Y = np.minimum(Y, (q_[:-2, 1:-1] + q_[2:, 1:-1] + q_[1:-1, :-2] + q_[1:-1, 2:]) / 4)
XX, ZZ = np.meshgrid(xs, zs); np.save(P / 'work/front_strip.npy', np.stack([XX, Y - .0022, ZZ], -1)); hh = 0 * XX; G = np.stack([XX, Y - .0030 - .0014 * ss(HB - .0065, HB - .0045, np.abs(XX)) + .0026 * hh, ZZ], -1); G[:, 0, 1] += .0075; G[:, -1, 1] += .0075; vv, f = grid(G, close_u=False); fo_ = obj('Front', vv, f, 'gold'); fo_.data.materials.append(mat('golddark'))
if np.mean([p.normal.y for p in fo_.data.polygons]) > 0: fo_.data.flip_normals()
fo_.data.polygons.foreach_set('material_index', [int(np.mean(hh.ravel()[list(p.vertices)]) > .55) for p in fo_.data.polygons])
# C-shaped hooks and small bars on the front band: only in the detailed figure, the game mesh gets them as relief
for nm_, src, zz_ in (('Hooks.top', fo_, [1.215, 1.105, 1.000]), ('Hooks.skirt', O['Skirt'], [.770, .655, .540, .425])):
    TB = BVHTree.FromPolygons(coords(src).tolist(), [p.vertices[:] for p in src.data.polygons]); PC = []; hit = lambda x_, z_: (lambda h_: np.array(h_[0]) if h_[0] is not None else np.array([x_, np.nan, z_]))(TB.ray_cast(Vector((x_, -.5, z_)), Vector((0, 1, 0)), .6))
    for z_ in zz_:
        for a0, r0, n_ in ((1, .0115, 26),): b_ = np.linspace(.70, 2 * math.pi - .70, n_); c_ = np.array([hit(.002 + math.cos(t_) * r0, z_ + math.sin(t_) * r0 * 1.12) for t_ in b_]); PC.append(tube('q', c_ + [0, -.0008, 0], np.interp(np.linspace(0, 1, n_), [0, .12, .88, 1], [.0020, .0031, .0031, .0020]), 'golddark', up=(0, -1, 0), S=10))
        for dz in (-.040, .040): c_ = np.array([hit(x_, z_ + dz) for x_ in np.linspace(-.012, .012, 8)]); PC.append(tube('q', c_ + [0, -.0004, 0], .0024, 'golddark', up=(0, -1, 0), S=8))
    PC = [q_ for q_ in PC if np.isfinite(coords(q_)).all()]; join(PC, nm_)
print('arm_s', S.min(), S.max(), 'rim', len(rim), 'neck', len(nr))
def inner_copy(src, name, off, keep, m):
    o = src.copy(); o.data = src.data.copy(); o.name = name; sc.collection.objects.link(o); setco(o, coords(o) - normals(o) * off); bm = bmesh.new(); bm.from_mesh(o.data)
    if keep is not None: bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(mat(m)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); return o
inner_copy(o, 'SleeveIn', .0050, lambda f: np.mean([d[x.index] for x in f.verts]) < .10 and abs(f.calc_center_median().x) > .33, 'coatin'); inner_copy(O['Cape'], 'CapeIn', .0050, None, 'capein')
keep = [o.name for o in O if o.type == 'MESH' and o is not body]; print('HIGH', sum(len(O[n].data.polygons) for n in keep), keep); save('high', keep)
