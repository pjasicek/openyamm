"""Step 1e: belt, skirt, apron, bindings, scarf, feathers, gold rings. Every part is built twice from the same curves: detailed (X) and for the game (X_lo).
Writes work/garments.blend. Needs body.blend (joints), skin.blend and tunic.blend."""
exec(open(__file__.replace('garments.py', 'helpers.py')).read()); bpy.ops.wm.read_factory_settings(use_empty=True); J = {k: np.array(v) for k, v in json.loads((P / 'work/body_joints.json').read_text()).items()}
def load(f, n):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n]
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); return o
skin, tunic, head = load('skin', 'SkinPlain'), load('tunic', 'Tunic'), load('head', 'HeadPlain'); T = lambda o: BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); BA, BT, BH = T(skin), T(tunic), T(head); BS = BVHTree.FromPolygons([v.co[:] for v in skin.data.vertices], [p.vertices[:] for p in skin.data.polygons if abs(p.center[0]) < (.215 if p.center[2] > .72 else 9)]); LO = '_lo'
def hit(trees, p, d, far=.6):
    q = [t.ray_cast(Vector(p), Vector(d), far) for t in trees]; q = [np.array(x[0]) for x in q if x[0] is not None]; return min(q, key=lambda x: np.linalg.norm(x - p)) if q else None
C0 = np.array([0, .035]); PH = np.radians(np.arange(0, 360, 2.0))            # angle from the front towards his left
rdir = lambda a: np.array([math.sin(a), -math.cos(a), 0])
def radius(trees, z, c=C0, sm=2, only=None):
    """Distance from the axis to the outer surface at height z, for every angle."""
    r = []
    for a in PH: d = rdir(a); o = np.array([*c, z]) + d * .42; h = hit(trees, o, -d, .42); r.append(np.linalg.norm((h - [*c, z])[:2]) if h is not None else .05)
    r = np.array(r)
    for _ in range(sm): r = np.maximum(r, .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1))
    for _ in range(3): r = .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1)
    return r
per = lambda a, r: np.interp(np.mod(a, 2 * math.pi), np.r_[PH, 2 * math.pi], np.r_[r, r[0]])
def shell(name, A, B, m, close=True):
    """Two sheets (rows, columns, 3) joined along the last row (hem); open at the first row."""
    R, S = A.shape[:2]; R2 = B.shape[0]; v = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); k = R * S; f = []; n = S if close else S - 1
    for s in range(n):
        t = (s + 1) % S; f += [(r * S + s, r * S + t, (r + 1) * S + t, (r + 1) * S + s) for r in range(R - 1)]; f += [(k + (r + 1) * S + s, k + (r + 1) * S + t, k + r * S + t, k + r * S + s) for r in range(R2 - 1)]; f.append(((R - 1) * S + s, (R - 1) * S + t, k + (R2 - 1) * S + t, k + (R2 - 1) * S + s))
    if not close:
        for s, sg in ((0, 1), (S - 1, -1)):
            for r in range(R2 - 1): a = (round(r * (R - 1) / (R2 - 1)), round((r + 1) * (R - 1) / (R2 - 1))); q = [k + r * S + s, k + (r + 1) * S + s] + [x * S + s for x in range(a[1], a[0] - 1, -1)]; f.append(q[::sg])
    o = obj(name, v, f, m, fix=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
# --- belt
zB = 1.028; rb = np.max([radius([BT, BS], z) for z in (1.005, 1.02, 1.035, 1.05)], 0) + .003
def plug(name, rows, face, m='cloth'):
    """Closes an opening behind its edge: the game draws front faces only. face: per ring point the direction it must look."""
    v, f = grid(np.array(rows)); S = len(rows[0]); f = [q if np.cross(v[q[1]] - v[q[0]], v[q[3]] - v[q[0]]) @ face[q[0] % S] > 0 else q[::-1] for q in f]; obj(name, v, f, m, fix=False); obj(name + LO, v, f, m, fix=False)
def belt(lo):
    a = np.linspace(0, 2 * math.pi, 24 if lo else 300, endpoint=False); s = np.array([0, .08, .92, 1]) if lo else np.linspace(0, 1, 60); wob = .0045 * np.sin(3 * a + .6) + .0025 * np.sin(5 * a + 2); hh = .0255 + .002 * np.sin(2 * a + 1); rows = []
    for q in s:
        w = 3 * q + .55 * np.sin(a + .4) + .25 * np.sin(2 * a); wrap = np.abs(np.sin(np.pi * w)) ** .55; edge = min(1, min(q, 1 - q) / .07); off = -.006 + (.0085 + (0 if lo else .0042 * wrap) + (.0025 if lo else 0)) * edge ** .5 + (0 if lo else .0007 * np.sin(24 * a + 9 * q) * edge); r = per(a, rb) + off; rows.append(np.c_[C0[0] + np.sin(a) * r, C0[1] - np.cos(a) * r, zB + wob + hh * (1 - 2 * q)])
    v, f = grid(np.array(rows)); return obj('Belt' + LO * lo, v, f, 'trim')
belt(0); belt(1)
# --- skirt: ragged hem with points, side slits, folds that grow towards the hem
HEM = [(0, .800), (12, .790), (23, .730), (30, .765), (45, .808), (62, .818), (76, .800), (85, .762), (87.5, .815), (89, .905), (90.5, .905), (92, .800), (95, .770), (104, .790), (114, .796), (127, .738), (140, .792), (154, .730), (166, .778), (180, .682)]
hx = np.radians([a for a, z in HEM] + [360 - a for a, z in HEM[-2:0:-1]] + [360]); rng = np.random.default_rng(7); hz_ = np.array([z for a, z in HEM] + [z for a, z in HEM[-2:0:-1]] + [HEM[0][1]]); jit = rng.uniform(-.008, .008, len(hz_)); jit[0] = jit[-1] = 0; hz_ = hz_ + jit; hemz = lambda a: np.interp(np.mod(a, 2 * math.pi), hx, hz_)
lv = np.linspace(1.015, .67, 12); leg = np.array([radius([BS], z, sm=4) if z > .72 else np.full(len(PH), .05) for z in lv]); ell = lambda a, x, y0, y1: 1 / np.sqrt((np.sin(a) / x) ** 2 + (np.cos(a) / np.where(np.cos(a) > 0, C0[1] - y0, y1 - C0[1])) ** 2)
_TB = {}
def blur(q, s, ax, wrap):
    k = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); n = 3 * s; w = [(0, 0), (0, 0)]; w[ax] = (n, n); return np.apply_along_axis(lambda x: np.convolve(x, k, 'valid'), ax, np.pad(q, w, mode='wrap' if wrap else 'edge'))
def skirt_r(a, z):
    """Radius of the skirt: a cone eased over hips and thighs (a blurred envelope, so no ledges), then hanging folds."""
    if not _TB:
        A_, Z_ = np.linspace(0, 2 * math.pi, 240, endpoint=False), np.linspace(1.03, .60, 90); G = skirt_0(*np.meshgrid(A_, Z_)); q = G.copy()
        for _ in range(12): q = blur(blur(np.maximum(q, G), 5, 1, True), 4, 0, False)
        q = q + blur(blur(np.maximum(G - q, 0), 6, 1, True), 5, 0, False) * 2.0; k = ss(.985, .925, Z_)[:, None]; q = (skirt_0(*np.meshgrid(A_, Z_ * 0 + 1.012)) + (1.012 - Z_)[:, None] * .28) * (1 - k) + q * k; _TB['q'] = q;      # under the belt it follows the belt
        print('skirt envelope below the legs mm', ((G - q).max() * 1000).round(1))
    u = np.mod(np.asarray(a, float), 2 * math.pi) / (2 * math.pi) * 240; w = np.clip((1.03 - np.asarray(z, float)) / .43 * 89, 0, 88.999); i, j = np.floor(u).astype(int), np.floor(w).astype(int); fu, fw = u - i, w - j; q = _TB['q']; r = (q[j, i % 240] * (1 - fu) + q[j, (i + 1) % 240] * fu) * (1 - fw) + (q[j + 1, i % 240] * (1 - fu) + q[j + 1, (i + 1) % 240] * fu) * fw
    t = np.clip((1.012 - np.asarray(z, float)) / (1.012 - .76), 0, 1.4); fold = np.sin(9 * a + .8 * np.sin(2 * a)) + .5 * np.sin(14 * a + 1.3) + .35 * np.sin(5 * a - .7); return r + .0085 * fold * np.clip(t, 0, 1.2) ** 1.1
def gathers(a, z):
    """Detail only: small creases from the belt that run out downwards, drag folds over the thighs."""
    t = np.clip((1.012 - z) / .25, 0, 1.4); return .0021 * np.sin(33 * a + 2.2 * np.sin(3 * a) + 1.5 * t) * np.exp(-t / .34) + .0016 * np.sin(21 * a + 1.7 * np.sin(4 * a + 1) - 2.5 * t) * t * np.exp(-t * .8) + .0009 * np.sin(12 * a + 26 * t + 2 * np.sin(5 * a)) * np.clip(t * (1.2 - t), 0, 1)
def skirt_0(a, z):
    t = np.clip((1.012 - z) / (1.012 - .76), 0, 1.4); base = per(a, rb) - .004; want = ell(a, .222, -.088, .182); r = base + (want - base) * np.clip(t, 0, 1.15) ** .82
    lg = np.array([np.interp(-zz, -lv, [np.interp(np.mod(aa, 2 * math.pi), np.r_[PH, 2 * math.pi], np.r_[q, q[0]]) for q in leg]) for aa, zz in zip(np.ravel(a), np.ravel(z))]).reshape(np.shape(a)); return np.maximum(r, lg + .011)
def skirt(lo):
    if lo: a = np.unique(np.r_[hx[:-1], np.radians([53, 69, 109, 120, 133, 147, 160, 173, 187, 200, 213, 227, 240, 251, 291, 307])]); a = a[(np.abs(a - math.radians(89)) > .004) & (np.abs(a - math.radians(271)) > .004)]; s, s2 = np.array([0, .3, .62, 1]), np.array([.13, .55, 1])
    else: a = np.unique(np.r_[np.linspace(0, 2 * math.pi, 420, endpoint=False), hx[:-1]]); s = s2 = np.linspace(0, 1, 60)
    hz = hemz(a); out = []
    for q, off in ((s, 0), (s2, -.0085 if lo else -.0045)):
        rows = []
        for x in q: z = 1.014 + (hz - 1.014) * x; r = skirt_r(a, z) + off * min(1, .2 + x) + (.0011 * math.exp(-((x - .965) / .02) ** 2) if off == 0 and not lo else 0) + (0 if lo else gathers(a, z)); rows.append(np.c_[C0[0] + np.sin(a) * r, C0[1] - np.cos(a) * r, z])
        out.append(np.array(rows))
    if lo: top = out[1][0]; ctr = top * [0, 0, 1] + [0, .035, .012]; plug('PlugSkirt', [top, top * .01 + ctr * .99], np.tile([0, 0, -1.], (len(top), 1)))
    return shell('Skirt' + LO * lo, out[0], out[1], 'cloth')
skirt(0); skirt(1)
# --- apron: hangs from under the belt, checked stripes come with the paint
def apron(lo):
    n, m = (9, 4) if lo else (110, 40); u = np.linspace(0, 1, n); x = np.linspace(-1, 1, m); z = 1.012 + (.612 - 1.012) * u; y0 = np.array([C0[1] - max(float(skirt_r(np.array([a]), np.array([max(zz, .80)]))[0]) * math.cos(a) for a in np.linspace(-.35, .35, 7)) for zz in z]); y0 = np.minimum.accumulate(y0) - .009; y0 = np.convolve(np.r_[[y0[0]] * 6, y0, [y0[-1]] * 6], np.ones(13) / 13, 'valid') if not lo else y0
    w = np.interp(u, [0, .08, .5, 1], [.066, .072, .065, .056]); A, B = [], []
    for i in range(n):
        pl = .0036 * u[i] ** .7 * np.sin(4.4 * x + .5 + 1.1 * u[i]) + .0018 * np.sin(9 * x - 1 + 2 * u[i]) * ss(0, .3, u[i]); q = np.c_[x * w[i] + .003 * math.sin(3 * u[i]), np.full(m, y0[i]) - .004 * (1 - x ** 2) - pl + .004 * math.sin(2.5 * u[i]), z[i] + .004 * np.sin(5 * x) * u[i] * (u[i] > .97)]; hemm = .0012 * (np.abs(x) > .90) + .0012 * (u[i] > .975); A.append(q - np.c_[np.zeros(m), .0018 + np.zeros(m) + (0 if lo else hemm), np.zeros(m)]); B.append(q + [0, .0018, 0])
    A, B = np.array(A), np.array(B); return shell('Apron' + LO * lo, A, B[::2] if lo else B, 'apron', close=False)
apron(0); apron(1)
# --- bindings along the cut edges of the tunic
bm = bmesh.new(); bm.from_mesh(tunic.data); loops = []; todo = {e for e in bm.edges if e.is_boundary}
while todo:
    e = todo.pop(); a, b = e.verts; L = [a, b]
    while True:
        nx = [q for q in L[-1].link_edges if q in todo]
        if not nx: break
        todo.discard(nx[0]); L.append(nx[0].other_vert(L[-1]))
    if len(L) > 20: loops.append(np.array([v.co[:] for v in (L[:-1] if L[0] is L[-1] else L)]))
bm.free(); print('loops', [(len(l), l.mean(0).round(2).tolist()) for l in loops])
def binding(name, L, w, lo, n):
    c = spline(L, n if lo else 420, closed=True); 
    if 'neck' in name: k_ = np.clip(1 - np.abs(c[:, 0]) / .024, 0, 1) * (c[:, 2] < 1.24); c[:, 2] -= .016 * k_
    if 1:
        for _ in range(1 if lo else 4): c = .25 * np.roll(c, 1, 0) + .5 * c + .25 * np.roll(c, -1, 0)
    t = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); N, D = [], []
    for p, tt in zip(c, t):
        h = BT.find_nearest(Vector(p)); nn = np.array(h[1]); nn *= 1 if nn @ (p - [0, .04, p[2]]) > 0 else -1; d = unit(np.cross(tt, nn)); q = [BT.find_nearest(Vector(p + d * k * .012))[3] for k in (1, -1)]; N.append(nn); D.append(d if q[0] < q[1] else -d)
    N, D = np.array(N), np.array(D)
    for _ in range(2 if lo else 14): N, D = (unit(.25 * np.roll(q, 1, 0) + .5 * q + .25 * np.roll(q, -1, 0)) for q in (N, D))
    prof = [(-.0022, -.0030), (-.0022, .0080), (w, .0070), (w, -.0070)] if lo else [(-.0008, -.0045), (-.0030, -.0015), (-.0030, .0025), (-.0010, .0050), (.0025, .0058), (w * .35, .0056), (w * .7, .0054), (w - .003, .0056), (w - .0008, .0050), (w - .0004, .0036), (w, .0010)]; rows = []
    if lo: plug('Plug_' + name[5:], [c + D * .002 - N * .0025, c + D * .008 - N * .042], -D)
    for f, o in prof:
        q = c + D * f
        if f > .004: q = np.array([np.array(BT.find_nearest(Vector(x))[0]) for x in q])
        if not lo:
            for _ in range(24): q = .25 * np.roll(q, 1, 0) + .5 * q + .25 * np.roll(q, -1, 0)
        rows.append(q + N * (o + (0 if lo else .0020 * (o > -.002) + .0004 * np.sin(np.arange(len(c)) * .9 + f * 300))[..., None] if not lo else o))
    v, f = grid(np.array(rows)); return obj(name + LO * lo, v, f, 'trim')
for L in loops:
    m = L.mean(0)
    if L[:, 2].max() < 1.12: continue
    nm, w, n = ('Bind_neck', .020, 40) if abs(m[0]) < .03 else (f'Bind_arm.{"L" if m[0] > 0 else "R"}', .0155, 24)
    for lo in (0, 1): binding(nm, L, w, lo, n)
# --- scarf: a loose cowl of four rolls, high at the back, dipping in front
def scarf(lo):
    a = np.linspace(0, 2 * math.pi, 20 if lo else 300, endpoint=False); cs, sn = np.cos(a), np.sin(a); K = 4; hh = np.interp(cs, [-1, 0, 1], [.030, .033, .041]); zc = np.interp(cs, [-1, -.3, .4, 1], [1.422, 1.408, 1.372, 1.338]); ax, by = .088, np.where(cs > 0, .100, .094); cy = .040; fl = np.interp(cs, [-1, 0, 1], [.004, .012, .006]); sag = .62 * np.sin(a - .5) + .38 * np.sin(2 * a + .6)
    if lo: S = [np.clip((w - sag * min(1, w, K - w)) / K, 0, 1) for w in [0] + [i + q for i in range(K) for q in (.28, .72, 1)]]
    else: S = [np.full(len(a), s) for s in np.linspace(0, 1, 110)]
    rows = []
    for s in S:
        env = np.minimum(1, np.minimum(s, 1 - s) * K); w = K * s + sag * env; j_ = np.floor(w); dp = .55 + .45 * np.sin(1.0 * a + 2.1 * j_ + .4) * np.cos(2 * a - 1.3 * j_); q_ = np.sin(np.pi * w) ** 2; b = q_ ** .42 * (.62 + .38 * dp); tk = .0185 * (1 + .14 * np.sin(3 * a + 5 * s) + .06 * np.sin(8 * a + 2 + 4 * s)); out = .003 + (fl * 1.6 + .012) * s + tk * b - .006 * (1 - np.minimum(1, s * 9)) - .012 * (1 - np.minimum(1, (1 - s) * 9)); up = hh * (1 - 2 * s) + .004 * (s < .02)
        rows.append(np.c_[(ax + out) * sn, cy - (by + out) * cs, zc + up])
    rows += [np.c_[(ax - .036) * sn, cy - (by - .036) * cs, zc - hh * .75], np.c_[(ax - .010) * sn, cy - (by - .010) * cs, zc + hh * .50]]; v, f = grid(np.array(rows), close_v=True); return obj('Scarf' + LO * lo, v, f, 'scarf')      # a closed ring: its inside runs into the neck
scarf(0); scarf(1); BC = T(bpy.data.objects['Scarf'])
# --- feathers
def feather(name, c, nr, W, lo, seed=0, st=(0, .38, .72), back=True, cup=.16, root=.22):
    """c: centre line (n,3), nr: face normals along it, W: half width."""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6)
    prof = lambda u: W * (np.clip(u / .30, root, 1) ** .7) * np.clip((1 - u) / .62, 0, 1) ** .60
    u = np.array([*st, 1.0]) if lo else np.linspace(0, 1, 44); q = np.linspace(0, 1, len(c)); C = np.stack([np.interp(u, q, c[:, k]) for k in range(3)], 1); N = unit(np.stack([np.interp(u, q, nr[:, k]) for k in range(3)], 1)); t = unit(np.gradient(C, axis=0)); N = unit(N - t * (N * t).sum(1)[:, None]); s = np.cross(t, N); w = prof(u) * (1.28 if lo else 1); x = np.array([-1, 0, 1.]) if lo else np.linspace(-1, 1, 21); A, B = [], []
    for i in range(len(u)):
        ww = w[i] * (1 - (0 if lo else .10 * max(0, math.sin(u[i] * 19 + ph)) ** 8 * (u[i] > .3))); off = -cup * ww * x ** 2 + (0 if lo else .0016 * np.exp(-(x * ww / .0016) ** 2) + .00035 * np.sin((np.abs(x) * ww * 1.0 - u[i] * .10) * 2600) * (np.abs(x) > .06)); th = .0007 + .0009 * (1 - u[i]); base = C[i] + np.outer(x * ww, s[i]); A.append(base + np.outer(off + th, N[i])); B.append(base + np.outer(-cup * ww * x ** 2 - th, N[i]))
    A, B = np.array(A), np.array(B)
    if lo:
        n = len(u); v = [p for i in range(n - 1) for p in A[i]] + [A[-1][1]]; tip = len(v) - 1; f = []
        for i in range(n - 2): b0, b1 = 3 * i, 3 * i + 3; f += [(b0, b0 + 1, b1 + 1, b1), (b0 + 1, b0 + 2, b1 + 2, b1 + 1)] + ([(b0 + 2, b0, b1, b1 + 2)] if back else [])
        b0 = 3 * (n - 2); f += [(b0, b0 + 1, tip), (b0 + 1, b0 + 2, tip)] + ([(b0 + 2, b0, tip)] if back else []); return np.array(v), f
    return np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]), None if False else (lambda R, S: [(r * S + s_, r * S + s_ + 1, (r + 1) * S + s_ + 1, (r + 1) * S + s_) for r in range(R - 1) for s_ in range(S - 1)] + [(R * S + (r + 1) * S + s_, R * S + (r + 1) * S + s_ + 1, R * S + r * S + s_ + 1, R * S + r * S + s_) for r in range(R - 1) for s_ in range(S - 1)] + [(r * S, (r + 1) * S, R * S + (r + 1) * S, R * S + r * S) for r in range(R - 1)] + [(R * S + r * S + S - 1, R * S + (r + 1) * S + S - 1, (r + 1) * S + S - 1, r * S + S - 1) for r in range(R - 1)])(len(u), 21)
def bunch(name, items, m='feather', dark=()):
    v, f, k = [], [], 0; fid = []; mi = []
    for i, (a, b) in enumerate(items): mi += [int(i in dark)] * len(b); v.append(a); f += [tuple(x + k for x in q) for q in b]; k += len(a); fid += [i] * len(a)
    o = obj(name, np.concatenate(v), f, [m, 'featherdark'] if len(dark) else m, fix=False); o.data.polygons.foreach_set('material_index', mi); at = o.data.attributes.new('fid', 'INT', 'POINT'); at.data.foreach_set('value', fid); return o
G_ = []                                                    # gorget: nine feathers fanned over the chest
for i, k in enumerate((-4, 4, -3, 3, -2, 2, -1, 1, 0)):
    x0 = k * .0148; L = (.118, .108, .090, .072, .052)[abs(k)]; an = math.radians(5.5 * k); zb = 1.322 + .0016 * k * k; c, nr = [], []
    for u in np.linspace(0, 1, 9):
        x, z = x0 + math.sin(an) * L * u, zb - math.cos(an) * L * u; h = hit([BS, BT, BH], np.array([x, -.30, z]), np.array([0, 1., 0]), .5); c.append([x, h[1] - .0065 - .0012 * (4 - abs(k)) - .004 * (1 - u), z])
    c = np.array(c); 
    for _ in range(3): c[1:-1, 1] = np.minimum(c[1:-1, 1], .5 * (c[:-2, 1] + c[2:, 1]))
    sl = np.gradient(c[:, 1], c[:, 2]); nr = unit(np.c_[np.full(9, .10 * k / 4), -np.ones(9), sl]); G_.append((c, nr, .0135 - .0007 * abs(k), i))
for lo in (0, 1): bunch('Gorget' + LO * lo, [feather('', c, n, W * (1.0), lo, i) for c, n, W, i in G_])
for sd, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); A, B = J['upperarm01.L'], J['lowerarm01.L']; t = unit(B - A); L = np.linalg.norm(B - A); e1 = unit(np.cross(t, [0, 1, 0])); e2 = np.cross(t, e1)
    def rad(cc, ax, e1, e2, K=40, lim=.074): r = np.array([np.linalg.norm((hit([BA], cc + (e1 * math.cos(g) + e2 * math.sin(g)) * lim, -(e1 * math.cos(g) + e2 * math.sin(g)), lim) if hit([BA], cc + (e1 * math.cos(g) + e2 * math.sin(g)) * lim, -(e1 * math.cos(g) + e2 * math.sin(g)), lim) is not None else cc) - cc) for g in np.linspace(0, 2 * math.pi, K, endpoint=False)]); return r
    q0, q1 = .36, .70; rr = [rad(A + t * L * q, t, e1, e2) for q in (q0, .53, q1)]; fit = lambda g, r: np.interp(np.mod(g, 2 * math.pi), np.linspace(0, 2 * math.pi, 41), np.r_[r, r[0]])
    f0 = [np.array([np.mean(r * np.cos(np.linspace(0, 2 * math.pi, 40, endpoint=False) - g) ** 2) * 2 for g in np.linspace(0, 2 * math.pi, 40, endpoint=False)]) for r in rr]; f0 = [np.maximum(a, r.max() * .93) for a, r in zip(f0, rr)]      # rings are nearly round, so they stand off a little where the arm is flat
    for lo in (0, 1):
        g = np.linspace(0, 2 * math.pi, 12 if lo else 120, endpoint=False); pr = [(0, -.014), (.01, .0065), (.29, .0070), (.335, .0015), (.38, .0070), (.62, .0070), (.665, .0015), (.71, .0070), (.99, .0065), (1, -.014)] if lo else [(s, .0005 + .0072 * (1 - abs(((s * 3) % 1) * 2 - 1) ** 5) ** .5) for s in np.linspace(0, .9999, 90)]; pr = pr if lo else [(0, -.014)] + pr + [(1, -.014)]; rows = []
        for s, o_ in pr: q = q0 + (q1 - q0) * s; r = np.array([np.interp(q, [q0, .53, q1], [fit(x, f) for f in f0]) for x in g]) + o_ + .0015; rows.append((A + t * L * q + (np.outer(np.cos(g), e1) + np.outer(np.sin(g), e2)) * r[:, None]) * M)
        v, f = grid(np.array(rows)); obj(f'Rings.{sd}' + LO * lo, v, f, 'gold')
    it = []; nF = 13
    for row, (n_, L0, dq, o_) in enumerate(((nF, .052, .02, .0030), )):
        for i in range(n_):
            g = 2 * math.pi * (i + .5 * row) / n_; r0 = float(fit(g, f0[0])) + o_; d = e1 * math.cos(g) + e2 * math.sin(g); Lf = L0 * (1 + .18 * math.sin(i * 2.7)); c = [];
            for u in np.linspace(0, 1, 7): p = A + t * (L * (q0 + dq) - Lf * u); h = hit([BA], p + d * .07, -d, .07); rs = np.linalg.norm(h - p) if h is not None else r0; c.append(p + d * (max(rs + .003, r0 * (1 - .06 * u)) + .010 * u ** 1.5))
            it.append((np.array(c) * M, np.repeat([d * M], 7, 0), .0200, i))
    for lo in (0, 1): bunch(f'Ruff.{sd}' + LO * lo, [feather('', c, n, W, lo, i, st=(0, .34)) for c, n, W, i in it])
    # below the knee: two cords and a double row of long feathers
    A, B = J['lowerleg01.L'], J['foot.L']; t = unit(B - A); L = np.linalg.norm(B - A); tl = unit(t + np.array([0, .22, 0]) - 0); e1 = unit(np.cross(tl, [0, 1, 0])); e2 = np.cross(tl, e1); cc = A + t * L * .155; rr = rad(cc, tl, e1, e2, lim=.12); rr = np.convolve(np.r_[rr[-3:], rr, rr[:3]], np.ones(7) / 7, 'valid')
    for lo in (0, 1):
        g = np.linspace(0, 2 * math.pi, 12 if lo else 140, endpoint=False); pr = [(-.012, -.001), (-.010, .0085), (.010, .0085), (.012, .000)] if lo else [(.0062 * k_ - .0058 * math.cos(x), .0012 + .0062 * max(0, math.sin(x)) + .0005) for k_ in (-1, 1) for x in np.linspace(.02, math.pi - .02, 24)]; r = fit(g, rr); rows = [(cc + tl * h_ + (np.outer(np.cos(g), e1) + np.outer(np.sin(g), e2)) * (r + o_ + (0 if lo else .0008 * np.sin(38 * g + h_ * 260)))[:, None]) * M for h_, o_ in pr]; v, f = grid(np.array(rows)); obj(f'Cord.{sd}' + LO * lo, v, f, 'trim')
    it, dark = [], []
    for row, (n_, L0, W, o0, fl) in enumerate(((13, .122, .0235, -.0030, .010), (15, .160, .0250, .0020, .030), (6, .196, .0085, .0050, .040))):      # short ones on the leg, long uneven ones over them, a few thin dark quills
        for i in range(n_):
            g = 2 * math.pi * (i + (.5 * row if row < 2 else .3)) / n_ + .06 * math.sin(5 * i + row); d = e1 * math.cos(g) + e2 * math.sin(g); d = unit(d * [1, 1, .3]); r0 = float(fit(g, rr)); Lf = L0 * (1 + (.10, .22, .12)[row] * math.sin(i * 2.3 + row) + .08 * math.cos(i * 4.1)); c = []
            for u in np.linspace(0, 1, 9): p = cc + (e1 * math.cos(g) + e2 * math.sin(g)) * (r0 + o0) + unit(tl * .5 + np.array([0, 0, -.8])) * Lf * u * .96 + d * fl * (1 - (1 - u) ** 1.8) * (.75 + .35 * math.sin(i * 1.7 + row)); a0 = cc + tl * ((p - cc) @ tl); dr = unit(p - a0); h = hit([BA], a0 + dr * .13, -dr, .13); p = p if h is None else a0 + dr * max(np.linalg.norm(p - a0), np.linalg.norm(h - a0) + (.0030, .0065, .0095)[row] * min(1, .25 + 3 * u)); c.append(p)
            if row == 2 or (row == 1 and i % 4 == 1): dark.append(len(it))
            c = np.array(c); nr = unit(d - 0 * t); it.append((c * M, np.repeat([nr * M], 9, 0), W, i + 20 * row, (0, .30, .68) if row == 1 else (0, .40)))
    for lo in (0, 1): bunch(f'Fringe.{sd}' + LO * lo, [feather('', c, n, W, lo, i, st=st, root=.45) for c, n, W, i, st in it], dark=dark)
for x in (skin, tunic, head): bpy.data.objects.remove(x)
for o in bpy.data.objects:
    if not o.name.endswith(LO): print(o.name, len(o.data.polygons), 'lo tris', sum(len(p.vertices) - 2 for p in bpy.data.objects[o.name + LO].data.polygons))
save('garments')
