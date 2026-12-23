"""Step 1d: her hair: a chin-long bob with a fringe, built from thick tapered locks that follow the head from the parting down, melted into one mass.
Detailed surface (high) -> work/hair.blend ('Hair')."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
eL = J['eye.L'][0]; EZ, EY = eL[2], eL[1]; co = np.array([v.co[:] for v in body.data.vertices]); hd = co[co[:, 2] > EZ - .11]; crown = hd[:, 2].max(); up_ = hd[hd[:, 2] > EZ + .02]; yb, yf = up_[:, 1].max(), up_[:, 1].min(); C = np.array([0, (yb + yf) / 2, EZ + .010]); rng = np.random.default_rng(5)
print('EYE', eL, 'crown', crown, 'C', C, 'yf yb', yf, yb)
# the ears lie under the hair: flatten them so that no lock bulges over them
for v_ in [np.array([v.co[:] for v in body.data.vertices])]:
    ear = (np.abs(v_[:, 0]) > .066) & (np.abs(v_[:, 1] - (C[1] + .012)) < .040) & (np.abs(v_[:, 2] - (EZ - .025)) < .055); ed_ = np.array([e.vertices[:] for e in body.data.edges]); nn_ = np.bincount(ed_.ravel(), minlength=len(v_)); w_ = v_.copy()
    for _ in range(400): m_ = np.zeros_like(w_); np.add.at(m_, ed_[:, 0], w_[ed_[:, 1]]); np.add.at(m_, ed_[:, 1], w_[ed_[:, 0]]); w_[ear] = (m_ / np.maximum(nn_, 1)[:, None])[ear]
    body.data.vertices.foreach_set('co', w_.astype('f4').ravel()); body.data.update(); BV = BVHTree.FromPolygons([tuple(q) for q in w_], [p.vertices[:] for p in body.data.polygons])
def skull(p):
    """Nearest scalp point, outward direction and height above it."""
    h = BV.find_nearest(Vector(p)); n = np.array(h[1]); return np.array(h[0]), n, (np.asarray(p) - np.array(h[0])) @ n
# target envelope: half width, depth in front and behind the axis at each height, read off the four head masters (eye to chin = %.3f m)
CHIN = EZ - .108
HZ = [EZ + .134, EZ + .124, EZ + .102, EZ + .060, EZ + .020, EZ - .03, EZ - .07, EZ - .105, EZ - .128]
HW = [.012, .046, .079, .102, .113, .128, .138, .137, .119]; HB = [.012, .052, .084, .109, .121, .131, .134, .127, .108]; HF = [.015, .054, .083, .095, .095, .084, .077, .077, .074]      # wider towards the hem, like the master
def env(a, z):
    """Point of the outer envelope at azimuth a (0 = front, +90 = her left) and height z."""
    w = np.interp(-z, [-q for q in HZ], HW); b = np.interp(-z, [-q for q in HZ], HB); f = np.interp(-z, [-q for q in HZ], HF); d = np.where(np.cos(a) > 0, f, b); q = 2.35; r = (np.abs(np.sin(a) / w) ** q + np.abs(np.cos(a) / d) ** q) ** (-1 / q)
    return np.array([C[0] + np.sin(a) * r, C[1] - np.cos(a) * r, z])
PF, PB = np.array([-.016, C[1] - .058, crown + .012]), np.array([-.004, C[1] + .030, crown + .012])      # the parting: a short line a little to her right
def root(a, j): f = np.clip(.5 + .5 * math.cos(a) + j, 0, 1); q = PB * (1 - f) + PF * f; return q + np.array([.0015 * np.sign(math.sin(a)), 0, 0])
def lock(name, a0, a1, z1, wid, thick, lift, wave, ph, r0=.0, tipw=.12, zs=None, bow=0.0, start=0.0, flick=0.0, near=1.0):
    """One lock from the parting: azimuth from a0 to a1 on the way down to z1."""
    part_ = root(a0, rng.uniform(-.12, .12)); n = 46; t = np.linspace(start, 1, n); zt = EZ + .134; pts = []
    fr_ = np.clip((PB[1] - part_[1]) / (PB[1] - PF[1]), 0, 1); zw = EZ + .035; Hh = crown + .018 - .014 * fr_ ** 2 - .005 * (1 - fr_) ** 2 - zw; arc = 1.45 * .115; down = max(zw - z1, .0); full = arc + down
    for q in t:                                             # over the dome, then down along the envelope; a ends at a1
        a = a0 + (a1 - a0) * ss(.0, 1, q) + bow * math.sin(math.pi * q); l = q * (full if z1 < zw else arc * math.acos(min(1, max(0, (z1 - zw) / Hh))) / (math.pi / 2))
        if l < arc: f_ = l / arc * math.pi / 2; e_ = env(a, zw); g_ = math.sin(f_) ** .92; p = np.array([part_[0] * (1 - g_) + e_[0] * g_, part_[1] * (1 - g_) + e_[1] * g_, zw + Hh * math.cos(f_)])
        else: p = env(a, zw - (l - arc)); g_ = 1 - (1 - near) * ss(0, .06, l - arc); p[0] = C[0] + (p[0] - C[0]) * g_
        pts.append(p)
    c = spline(pts, n); out = c - C; out[:, 2] *= .55; out /= np.linalg.norm(out, axis=1)[:, None]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; b = np.cross(T, out); b /= np.linalg.norm(b, axis=1)[:, None]; nn = np.cross(b, T)
    q = np.linspace(0, 1, n); c = c + nn * (lift * ss(.1, .5, q) - thick * .7 * ss(0, .3, q))[:, None] + b * (wave * np.sin(q * 8.5 + ph) * ss(.25, .8, q))[:, None] + nn * (.5 * wave * np.sin(q * 11 + ph * 2) * ss(.3, .8, q))[:, None] + nn * (flick * ss(.72, 1, q))[:, None]
    for i in range(n):                                    # not inside the head
        s0, sn, h = skull(c[i]); need = thick * .55 + .001
        if c[i][2] > EZ - .06 and h < need: c[i] += sn * (need - h)
    w = wid * np.interp(q, [0, .12, .45, .75, .9, .97, 1], [.35, .62, 1, .95, .62, .28, tipw]); h_ = thick * np.interp(q, [0, .1, .5, .85, 1], [.55, .8, 1, .85, .25]); a = np.linspace(0, 2 * math.pi, 26, endpoint=False); rows = []
    for i in range(n):
        st = 1 + .10 * np.sin(6 * a + ph + 3 * q[i]) + .07 * np.sin(10 * a - 2 * ph + 2 * q[i]) + .05 * np.sin(17 * a + 3 * ph); x = np.cos(a); y = np.sin(a); rows.append(c[i] + np.outer(x * w[i], b[i]) + np.outer((np.sign(y) * np.abs(y) ** .9 * h_[i] * st - .25 * h_[i] * x * x * w[i] / wid), nn[i]))
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, 'hair'))
k = 0; deg = math.radians; hem_ = EZ - .118
# under layer: broad, even, closes the mass
for a in np.linspace(84, 276, 19): lock(f'u{k}', deg(a * .85 + 27), deg(a), hem_ - .001 + .003 * math.sin(a * .1), .032, .016, -.004, .002, k, tipw=.95); k += 1
# side and back locks over it, wavy, uneven ends
for a in np.linspace(88, 272, 17): lock(f's{k}', deg(a * .9 + 18 + rng.uniform(-8, 8)), deg(a + rng.uniform(-6, 6)), hem_ + rng.uniform(-.008, .008), rng.uniform(.020, .028), rng.uniform(.010, .014), rng.uniform(.001, .006), rng.uniform(.005, .0095), rng.uniform(0, 6), tipw=.55, bow=deg(rng.uniform(-10, 10)), flick=rng.uniform(-.008, .006)); k += 1
# seven broad locks make the outline: each stands off a little, leans, and ends in a point of its own at the hem
BROAD = [(-80, .010, 6), (-107, .004, -7), (-137, .011, 6), (-168, .005, -6), (163, .010, 7), (133, .004, -7), (104, .011, 6), (79, .005, -5)]      # azimuth, how far the tip hangs under the hem, lean
for i, (a, d, ln) in enumerate(BROAD): lock(f't{k}', deg(a * .92 - ln), deg(a + ln * .5), hem_ - d, .031, .017, (.007, .004)[i % 2], .006, i * 1.7, tipw=.6, bow=deg(ln * 1.6), flick=(.002, -.004)[i % 2]); k += 1
# face frame: from the parting past the temple, over the ear, to the jaw
for s in (1, -1):
    for a0, a1, z1, w, l in ((44, 86, hem_ - .008, .022, .004), (36, 77, hem_ - .006, .014, .002), (52, 97, hem_ - .008, .022, .005)): lock(f'f{k}', deg(s * a0), deg(s * a1), z1, w, .0115, l, .0065, k * 1.3, tipw=.6, bow=deg(-s * 7)); k += 1
# hair that hugs the cheek and closes the space between face and mass
for s in (1, -1):
    for a0, a1, z1, w, nr in ((44, 72, hem_ - .004, .017, .80), (52, 80, hem_ - .006, .020, .82), (40, 67, hem_ - .006, .012, .92), (50, 77, hem_ - .006, .017, .93), (57, 84, hem_ - .008, .019, .97), (62, 91, hem_ - .004, .022, .88), (66, 97, hem_ - .002, .022, .78)): lock(f'c{k}', deg(s * a0), deg(s * a1), z1, w, .011, .001, .003, k * 1.1, tipw=.6, near=nr); k += 1
# fringe: a closed under layer with an even, soft edge, over it broad strands swept to both sides from the parting; a few uneven points hang a little lower
FR = [(-54, .000, 14), (-33, .010, 13), (-10, .0075, 11.5), (8, .0145, 9), (25, .0085, 9.5), (42, .0125, 9), (57, .000, 13)]      # the locks of the fringe: azimuth, height of the tip over the eye, half width; parted a little to her left
SKEW = [.0, .42, -.38, .45, -.40, .40, .0]                                                      # every lock ends in a slanted point: the flank towards + is wider or narrower
def tipline(a, c, t, w, k): u = (a - c) / (w * (1 + k if a > c else 1 - k)); return t + .021 * abs(u) ** 1.25
def hf(a): return EZ + .004 + min(np.interp(a, [-50, -21, -2, 21, 48], [.024, .025, .024, .028, .024]), min(tipline(a, *l, k) for l, k in zip(FR, SKEW)))
for i, a in enumerate(np.linspace(-64, 64, 17)): lock(f'b{k}', deg(a * .62), deg(a), min(hf(a), EZ + .030) - .014, .0175, .0052, -.0010, .0006, i, tipw=.85, flick=-.002); k += 1
for i, (c, t, w) in enumerate(FR): lock(f'b{k}', deg(c * .45 + 1), deg(c), EZ + t - .003, (.024, .022, .021, .017, .018, .018, .024)[i], .0085, (.0020, .0046, .0024, .0048, .0024, .0042, .0036)[i], .0015, i * 1.9, tipw=.30, bow=deg(-6 if c < 0 else 6), flick=-.001); k += 1
# scalp cap under everything
v = np.array([x.co[:] for x in body.data.vertices]); f = np.array([[q for q in p.vertices][:3] for p in body.data.polygons] + [[p.vertices[0], p.vertices[2], p.vertices[3]] for p in body.data.polygons if len(p.vertices) == 4]); n = normals(v, f)
ed = lambda q: np.interp(q[:, 1], [yf, C[1] - .03, C[1] + .01, yb], [EZ + .060, EZ + .035, EZ - .01, EZ - .075]); v, f, n = clip(v, f, v[:, 2] - ed(v), n); v, f, n = biggest(v, f, n); m_ = len(v); L_ = loops(f)[0]; V = np.concatenate([v + n * .010, v - n * .004]); F = [*map(tuple, f), *[(a + m_, c + m_, b + m_) for a, b, c in f]]
for i in range(len(L_)): a, b = L_[i], L_[(i + 1) % len(L_)]; F += [(a, a + m_, b + m_), (a, b + m_, b)]
fix(mesh('cap', V, F, 'hair'))
H = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Body']; bpy.ops.object.select_all(action='DESELECT')
for o in H: o.select_set(True)
bpy.context.view_layer.objects.active = H[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = 'Hair'; o.pop('grid', None)
m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0016; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 5; bpy.ops.object.modifier_apply(modifier='s')
# cut with scissors: one clean line for the fringe (three soft points, open over her left brow) and one for the hem, then melted once more
def edge(a): return hf(a) - .16 * ss(43, 58, abs(a))         # it runs out into the hair at the temples
def hem(a): return hem_ + .004 - max((d + .006) * math.exp(-(((a - c + 180) % 360 - 180) / 13) ** 2) for c, d, _ in BROAD)
v = np.array([x.co[:] for x in o.data.vertices]); az = np.degrees(np.arctan2(v[:, 0] - C[0], -(v[:, 1] - C[1])))
v[:, 2] = np.maximum(v[:, 2], [edge(a) if abs(a) < 58 else hem(a) for a in az]); o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update()
m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0014; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 5; bpy.ops.object.modifier_apply(modifier='s')
bm = bmesh.new(); bm.from_mesh(o.data)                      # inner voids go, the outer skin stays
seen = set(); P_ = []
for q in bm.faces:
    if q in seen: continue
    st = [q]; seen.add(q); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y not in seen: seen.add(y); st.append(y)
    P_.append(c)
P_.sort(key=len); print('shells', [len(c) for c in P_][-5:])
for c in P_[:-1]: bmesh.ops.delete(bm, geom=c, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(mat('hair'))
for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
# the broad locks as shape: a sharp valley between each two of them from the crown into the hem, so that they survive on the game mesh
v = np.array([x.co[:] for x in o.data.vertices]); az = np.degrees(np.arctan2(v[:, 0] - C[0], -(v[:, 1] - C[1]))); low_ = np.clip((crown - .012 - v[:, 2]) / .075, 0, 1); cs = sorted((a % 360, ln) for a, _, ln in BROAD); mv = 0
VAL = [((cs[i][0] + cs[i + 1][0]) / 2, .8 * (cs[i][1] - cs[i + 1][1])) for i in range(len(cs) - 1)] + [(cs[0][0] - 13, 5), (cs[-1][0] + 13, -5)]      # azimuth at the hem and how much it leans on the way
for i, q in enumerate(v):
    if az[i] % 360 < 58 or az[i] % 360 > 302: continue
    t_ = np.clip((q[2] - hem_) / .20, 0, 1); d_ = min(abs((az[i] - a - ln * t_ + 180) % 360 - 180) for a, ln in VAL); h_ = max(0, 1 - d_ / 9.5) ** 1.3 * .0085 * low_[i]
    if h_ < 1e-4: continue
    s0, sn, h = skull(q); h_ = min(h_, max(0, h - .006)) if q[2] > EZ - .05 else h_; r_ = q - C; r_[2] = 0; rr = np.linalg.norm(r_); v[i] = q - r_ / rr * h_ if rr > .06 else q; mv += 1
o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update(); print('valleys', len(VAL), 'moved', mv); (P / 'work/valleys.json').write_text(__import__('json').dumps(dict(C=C.tolist(), hem=float(hem_), crown=float(crown), val=[[float(a), float(l)] for a, l in VAL])))
v = np.array([x.co[:] for x in o.data.vertices]); print('HAIR', len(o.data.polygons), v.min(0).round(3), v.max(0).round(3)); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
