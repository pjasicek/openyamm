"""Step 1c: trumpet sleeves. A regular tube is laid round each arm, the bell wide and longer below, then it falls as cloth on the arm.
The grid survives, so the hem stays a clean line. Args: L|R. Writes work/sleeve_<side>.blend ('Sleeve.<side>', grid with lining)."""
exec(open(__file__.replace('sleeves.py', 'helpers.py')).read())
side = sys.argv[sys.argv.index('--') + 1]; k = 1 if side == 'L' else -1; s = '.' + side
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a_, b_): b_.objects = ['Suit']
suit = b_.objects[0]; sc.collection.objects.link(suit); SB = BVHTree.FromObject(suit, bpy.context.evaluated_depsgraph_get())
sh, el, wr = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
S = 80; RU = 32; RB = 42; al = np.linspace(0, 2 * math.pi, S, endpoint=False)
C = spline([(k * .124, -.014, 1.236), (k * .172, -.020, 1.222), sh * .62 + el * .38 + [0, 0, -.004], sh * .3 + el * .7, el, el * .5 + wr * .5, wr], 240); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t_el = d[np.argmin(np.linalg.norm(C - el, axis=1))]; Lf = d[-1] - t_el
at = lambda x: np.array([np.interp(x, d, C[:, i]) for i in range(3)]) + (0 if x <= d[-1] else un(C[-1] - C[-2]) * (x - d[-1]))
def tan(x): return un(at(x + .012) - at(x - .012))
hang = np.array([-.10 * k, .42, -.90]); e0 = None
def ring(x):
    """Axis, 'down' and 'side' directions of the section at arc length x."""
    a = tan(x); w = ss(.075, 0, x); a = un(a * (1 - w) + un([k * .986, 0, .17]) * w); dn = un(hang - a * (hang @ a)); return at(x), a, dn, np.cross(a, dn)
def wall(c, q, big=.14):
    h = SB.ray_cast(Vector(c), Vector(q)); return h[3] if h[0] and h[3] < big else .045
rows = []; pin = []
ease = lambda x: np.interp(x, [0, .04, .12, t_el - .02, t_el + .05], [.0045, .008, .015, .019, .020])
for x in np.linspace(0, t_el - .01, RU):                   # upper arm: follows the body with ease
    c, a, dn, sd = ring(x); r = np.array([wall(c, dn * math.cos(q) + sd * math.sin(q)) for q in al]); r = np.minimum(r, np.interp(x, [0, .05, .1], [.080, .074, .068]) * (1 - .24 * np.maximum(0, np.cos(al)))); F = np.fft.rfft(r); F[6:] = 0; r = np.fft.irfft(F, S) + ease(x) + .010 * ss(.05, .2, x) * (1 + np.cos(al)) / 2
    rows.append(c + np.outer(np.cos(al) * r, dn) + np.outer(np.sin(al) * r, sd)); pin.append(np.full(S, float(np.interp(x, [0, .03, .07, .13], [1, 1, .35, .04]))))
low = (1 + np.cos(al)) / 2; end = Lf * (.93 + .58 * low ** 1.25)      # the hem: at the wrist above, a hand lower below
for i in range(1, RB + 1):                                 # the bell
    u = i / RB; P3 = np.empty((S, 3))
    for j, q in enumerate(al):
        x = t_el - .01 + (end[j] + .01) * u; f = np.clip((x - t_el) / Lf, 0, 1.6); c, a, dn, sd = ring(x); rr = np.interp(f, [0, .35, .8, 1.35], [.060, .078, .108, .142]); arm = np.interp(f, [0, .5, 1, 1.4], [.046, .042, .033, .033])
        P3[j] = c + dn * ((rr - arm) + math.cos(q) * rr) + sd * math.sin(q) * rr * .88
    rows.append(P3); pin.append(np.zeros(S))
g = np.array(rows); R = len(g)
for _ in range(3): g[1:-1] = (g[:-2] + 2 * g[1:-1] + g[2:]) / 4
v, f = grid(g); o = obj('Sleeve' + s, v, f, 'linen'); gr = o['grid']; me = o.data; rng = np.random.default_rng(5 if k > 0 else 9); co = v + rng.normal(0, .0005, v.shape); me.vertices.foreach_set('co', co.ravel())
vg = o.vertex_groups.new(name='pin'); [vg.add([i], float(x), 'REPLACE') for i, x in enumerate(np.array(pin).ravel()) if x > 0]
gs = o.vertex_groups.new(name='grow'); [gs.add([i], float(np.interp(i // S, [0, 10, RU, R], [.1, .6, 1, .6])), 'REPLACE') for i in range(len(v))]
bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not (q.co.x * k > .02 and .68 < q.co.z < 1.40)], context='VERTS'); bm.to_mesh(body.data); bm.free(); print('collider', len(body.data.polygons))
body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .004; body.collision.cloth_friction = 14
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 5; st.mass = .18; st.tension_stiffness = st.compression_stiffness = 20; st.shear_stiffness = 9; st.bending_stiffness = 9; st.tension_damping = st.compression_damping = 14; st.shear_damping = 9; st.bending_damping = 3; st.air_damping = 3
st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = -.055; st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .004; cs.collision_quality = 2; cs.use_self_collision = True; cs.self_distance_min = .003; cs.self_friction = 4
RAW = P / f'work/sleeve_raw_{side}.npy'; N = 1 if 'raw' in sys.argv else 40; sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N
import time; t0 = time.time()
for q in range(1, N + 1):
    sc.frame_set(q); bpy.context.view_layer.update()
    if q % 10 == 0: print('frame', q, round(time.time() - t0), 's', flush=True)
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = np.array([x.co[:] for x in ev.data.vertices]).reshape(R, S, 3); print('moved mm', (np.linalg.norm(w - g, axis=2).max() * 1000).round())
if 'raw' in sys.argv: w = np.load(RAW)      # the simulation is kept: only the hem and the folds are made anew
else: np.save(RAW, w)
for _ in range(3): w[1:] = .5 * w[1:] + .25 * (np.roll(w[1:], 1, 1) + np.roll(w[1:], -1, 1)); w[1:-1] = .5 * w[1:-1] + .25 * (w[:-2] + w[2:])
for _ in range(10): w[-1] = .5 * w[-1] + .25 * (np.roll(w[-1], 1, 0) + np.roll(w[-1], -1, 0))
for i in range(2, 7): w[-i] = w[-i] * (i / 8) + (w[-1] + (w[-8] - w[-1]) * (i - 1) / 7) * (1 - i / 8)      # the last centimetres hang flat to the hem
def up(a, ax, closed):                                      # twice as fine, smooth through the points
    p = [np.roll(a, i, ax) for i in (1, 0, -1, -2)] if closed else [np.take(a, np.clip(np.arange(a.shape[ax]) + i, 0, a.shape[ax] - 1), ax) for i in (-1, 0, 1, 2)]; m = (-p[0] + 9 * p[1] + 9 * p[2] - p[3]) / 16; o_ = np.stack([a, m], ax + 1).reshape(*a.shape[:ax], a.shape[ax] * 2, *a.shape[ax + 1:]); return o_ if closed else np.take(o_, np.arange(a.shape[ax] * 2 - 1), ax)
w = up(up(w, 1, True), 0, False); R, S = w.shape[:2]
bpy.data.objects.remove(o); np.save(P / f'work/sleeve_{side}.npy', w)
NF = 5; g2 = np.random.default_rng(11 if k > 0 else 23); cen = (np.arange(NF) + g2.uniform(-.13, .13, NF)) / NF + .5 / NF * (k > 0) * .3; amp = g2.uniform(.78, 1.15, NF); row = np.arange(R) / (R - 1); re_ = (np.linalg.norm(w.mean(1) - el, axis=1)).argmin() / (R - 1); ub = np.clip((row - re_) / (1 - re_), -1, 1)
F_ = np.fft.rfft(w, axis=1); keep = np.ones((R, F_.shape[1])); lp = ss(-.05, .25, ub); keep[:, 4:] = 1 - lp[:, None]; w = np.fft.irfft(F_ * keep[..., None], S, axis=1)      # the lumps of the simulation go, its hang stays
for _ in range(14): q = w.copy(); q[1:-1] = .5 * w[1:-1] + .25 * (w[:-2] + w[2:]); w = w + (q - w) * lp[:, None, None]
ax_ = (np.asarray(wr) - el); Lf_ = np.linalg.norm(ax_); ax_ /= Lf_; tf_ = (w[-1] - el) @ ax_; of_ = w[-1] - el - np.outer(tf_, ax_); dn_ = np.array([0, 0, -1.]) - ax_ * -ax_[2]; dn_ /= np.linalg.norm(dn_); want = Lf_ - .006 + .19 * np.maximum(of_ @ dn_, 0); add_ = np.maximum(0, want - tf_)      # the hem: at the wrist above, the bell hangs from there
for _ in range(60): add_ = .5 * add_ + .25 * (np.roll(add_, 1) + np.roll(add_, -1))
w = w + (np.clip((row - re_) / (1 - re_), 0, 1) ** 1.15)[:, None, None] * add_[None, :, None] * ax_; print('sleeve longer mm', (add_[::10] * 1000).round().tolist(), 'hem along the forearm mm', (((w[-1] - el) @ ax_)[::10] * 1000).round().tolist(), 'wrist', round(Lf_ * 1000))
fr = np.arange(S) / S; ext = np.r_[cen[-1] - 1, cen, cen[0] + 1]; phs = np.interp(fr, ext, np.arange(-1, NF + 1)); am = np.interp(fr, ext, np.r_[amp[-1], amp, amp[0]])      # phase: whole numbers on the crests
crest = np.cos(2 * math.pi * phs); crest = np.sign(crest) * np.abs(crest) ** .95; lift = .5 + .5 * np.cos(2 * math.pi * fr)      # 1 below the arm, 0 where the cloth lies on it
du = np.roll(w, -1, 1) - np.roll(w, 1, 1); dv = np.gradient(w, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; c = w.mean(1, keepdims=True); n *= np.sign(((w - c) * n).sum())
A_ = .0180 * ss(-.10, .70, ub) + .0025 * ss(-.45, -.10, ub); w = w + n * (A_[:, None] * am * (.40 + .60 * lift) * (crest + .8 * (1 - lift) + .1))[..., None]
BD_ = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
for it in range(8):                                        # the longer cloth lies round the wrist, not in it: room for the thinned game mesh too
    p_ = np.zeros((R, S)); c = w.mean(1, keepdims=True)
    for i in range(int(re_ * R) + 10, R):
        for j in range(0, S, 2):
            h = BD_.find_nearest(Vector(w[i, j]), .03)
            if h[0] is not None: p_[i, j:j + 2] = max(0, .0075 - (Vector(w[i, j]) - h[0]).dot(h[1]))
    if it == 0: print('in the arm', int((p_ > .001).sum()), 'most mm', round(p_.max() * 1000, 1))
    if p_.max() < .001: break
    q = p_.copy()
    for _ in range(6): q = np.maximum(q, .5 * q + .125 * (np.roll(q, 1, 1) + np.roll(q, -1, 1) + np.r_[q[1:], q[-1:]] + np.r_[q[:1], q[:-1]]))
    du = np.roll(w, -1, 1) - np.roll(w, 1, 1); dv = np.gradient(w, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; n *= np.sign(((w - c) * n).sum()); w = w + n * q[..., None]
ri_ = int(round(re_ * (R - 1))) + 4; fixd = np.array([0, .0035, .0068, .0095, .0125, .0165, .0205, .0250, .0295, .0340, .0375, .0425])      # rows run parallel to the hem, so its borders are clean lines
for j in range(S):
    c_ = w[ri_:, j]; d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))]; t_ = np.r_[np.linspace(0, d_[-1] - fixd[-1], len(c_) - len(fixd) + 1)[:-1], d_[-1] - fixd[::-1]]; w[ri_:, j] = np.stack([np.interp(t_, d_, c_[:, q]) for q in range(3)], 1)
np.save(P / f'work/sleeve_cols_{side}.npy', np.array([int(round(np.interp(q // 6 + (-.11, .11, .25, .39, .61, .75)[q % 6], np.arange(-1, NF + 1), ext) * S)) % S for q in range(6 * NF)])); np.save(P / f'work/sleeve_{side}.npy', w)
du = np.roll(w, -1, 1) - np.roll(w, 1, 1); dv = np.gradient(w, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; c = w.mean(1, keepdims=True); n *= np.sign(((w - c) * n).sum())
w = w + n * (ss(-.3, .1, ub)[:, None] * .0016 * np.sin(2 * math.pi * phs * 2 + 1.5 * row[:, None] * 3) * ss(1, .9, ub)[:, None] + .0022 * ss(.10, .0, np.abs(ub))[:, None] * np.sin(row[:, None] * 170 + 2.2 * np.cos(2 * math.pi * fr) + 1.4 * np.sin(4 * math.pi * fr)))[..., None]      # small folds for the maps only
dh = np.zeros((R, S)); dh[:-1] = np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=2)[::-1], axis=0)[::-1]      # distance to the hem
rel = .0011 * ss(.0085, .0075, dh) + .0008 * (np.exp(-((dh - .0125) / .0012) ** 2) + np.exp(-((dh - .0375) / .0012) ** 2)) - .0005 * np.exp(-((dh - .0072) / .0007) ** 2)
outer = w + n * rel[..., None]; hem = w[-1:] + (w[-1:] - w[-2:-1]) * .10 - n[-1:] * .0014; LN = 44; inner = (w - n * .0042)[-LN:][::-1]
full = np.concatenate([outer, hem, inner]); a, b = grid(full); q = fix(obj('Sleeve' + s, a, b, 'linen')); q.data.materials.append(mat('purple'))
mid = lambda p: dh.ravel()[p.vertices[0]] if p.vertices[0] < R * S else 0
for p in q.data.polygons:
    if all(x < R * S for x in p.vertices) and .0125 < np.mean([dh.ravel()[x] for x in p.vertices]) < .0375: p.material_index = 1
q['outer'] = R; bpy.data.objects.remove(suit); save('sleeve_' + side)
