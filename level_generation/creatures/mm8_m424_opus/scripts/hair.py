"""Step 1g: the white hair, after trim.py. Seven broad strands swept back from the forehead over the crown; behind the ears they fall onto collar and
vest and end in points at shoulder height. One surface function gives the detailed mesh ('Hair', with fine locks) and the game mesh ('HairPlain'):
columns are circles about an axis through both ears (beta: how far to the side, phi: from the forehead over the crown to the back), then they hang
down and lie on the clothes. No holes by construction. Writes work/hair.blend."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
EAR = np.load(P / 'work/ear_w.npy'); me = body.data; co = np.array([v.co[:] for v in me.vertices]); EZ = J['eye.L'][0][2]
fs = [tuple(p.vertices) for p in me.polygons if max(EAR[list(p.vertices)]) < .85 and co[list(p.vertices)][:, 2].mean() > 1.30 and abs(co[list(p.vertices)][:, 0].mean()) < .30]
S = BVHTree.FromPolygons(co.tolist(), fs); hd = co[(co[:, 2] > EZ + .03) & (EAR < .1)]; CY = (hd[:, 1].min() + hd[:, 1].max()) / 2; ear = co[(EAR > .6) & (co[:, 0] > 0)]; ear = ear[ear[:, 0] < np.percentile(ear[:, 0], 40)]
C = np.array([0, ear[:, 1].mean() + .004, EZ - .004]); print('axis', C.round(3), 'ear root', ear.min(0).round(3), ear.max(0).round(3), 'eye z', round(EZ, 3))
def az_of(p): return np.degrees(np.arctan2(np.abs(p[0]), -(p[1] - CY)))
HL = ([0, 7, 16, 28, 40, 50, 58, 66, 74, 86, 92, 104, 180], [.052, .055, .062, .062, .052, .036, .024, .013, .005, .001, 0, -.01, -.02])      # hairline height over the eyes: a slight point in front
def hz(a): return EZ + np.interp(a, *HL)
BM = math.radians(72); NB, NP, NH = 141, 90, 80; beta = np.linspace(-BM, BM, NB)
hv = co[(EAR < .1) & (co[:, 2] > EZ - .045)]; bm = bmesh.new(); [bm.verts.new(x) for x in hv]; r_ = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[x for x in set(r_['geom_interior']) | set(r_['geom_unused']) if isinstance(x, bmesh.types.BMVert)], context='VERTS'); bm.normal_update(); HU = BVHTree.FromBMesh(bm); bm.free()
def ray(b, f, w=0.0):                                      # the scalp at the hairline, further back the skull's convex hull: smooth, and closed where the ears are
    d = np.array([math.sin(b), -math.cos(b) * math.cos(f), math.cos(b) * math.sin(f)]); o_ = Vector(C + d * .3); q = HU.ray_cast(o_, Vector(-d))[3]; h = S.ray_cast(o_, Vector(-d))[3]; h = q if h is None or h > q + .010 else h; return C + d * (.3 - h * (1 - w) - q * w)
PHI1 = math.radians(176); f0 = np.empty(NB)
for i, b in enumerate(beta): f0[i] = next(f for f in np.radians(np.arange(28, 150, .5)) if (lambda p: p[2] > hz(az_of(p)))(ray(b, f)))
f0 = (f0 + f0[::-1]) / 2
for _ in range(30): f0[1:-1] = (f0[:-2] + 2 * f0[1:-1] + f0[2:]) / 4
print('hairline phi', np.degrees(f0[::20]).round()); G = np.empty((NB, NP + NH, 3)); TOP = np.empty((NB, NP))
for i, b in enumerate(beta):
    for j, f in enumerate(np.linspace(f0[i], PHI1, NP)): G[i, j] = ray(b, f, float(ss(0, .3, j / NP)))
# --- hanging part: down from the back of the head, kept off the neck, then lying on collar and vest
cl = []
for f_, n_ in (('cloth_vest', 'vest'), ('trim', 'Lapel'), ('trim', 'Collar')):
    with bpy.data.libraries.load(str(P / f'work/{f_}.blend')) as (a, b_): b_.objects = [n_]
    m_ = b_.objects[0].data; cl.append((BVHTree.FromPolygons([v.co[:] for v in m_.vertices], [p.vertices[:] for p in m_.polygons]), .0045))
def off(p, neck):
    for _ in range(3):
        for t, c in [(S, neck)] + cl:
            h = t.find_nearest(Vector(p), .06)
            if h[0] is None: continue
            q, n = np.array(h[0]), np.array(h[1]); d = p - q; k = d @ n
            if np.linalg.norm(d - n * k) < .012 and k < c: p = p + n * (c - k)
    return p
LEN = np.interp(np.abs(beta) / BM, [0, .35, .7, 1], [.200, .195, .170, .138]); XE = np.sin(beta) / math.sin(BM) * .089
for i in range(NB):
    p = G[i, NP - 1].copy(); st = LEN[i] / NH; v = np.array([0, .1, -1.])
    for j in range(NH):
        u = (j + 1) / NH; w = np.array([(XE[i] - p[0]) * 9, (.10 if abs(beta[i]) < .5 else .22) * (1 - u), -1.]); v = .7 * v + .3 * w / np.linalg.norm(w); v /= np.linalg.norm(v); q = off(p + v * st, .002 + .013 * float(ss(0, .45, u))); d = q - p; q = p + d / np.linalg.norm(d) * st; v = .5 * v + .5 * d / np.linalg.norm(d); G[i, NP + j] = p = q
for _ in range(10):
    G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; k = slice(NP - 14, NP + NH - 1); G[:, k] = (G[:, NP - 15:NP + NH - 2] + 2 * G[:, k] + G[:, NP - 13:NP + NH]) / 4; G = (G + G[::-1] * [-1, 1, 1]) / 2
for i in range(NB):
    for j in range(NP + 2, NP + NH): G[i, j] = off(G[i, j], .002 + .010 * float(ss(0, .45, (j - NP) / NH)))
for _ in range(3): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; k = slice(NP - 14, NP + NH - 1); G[:, k] = (G[:, NP - 15:NP + NH - 2] + 2 * G[:, k] + G[:, NP - 13:NP + NH]) / 4
for _ in range(25): k = slice(NP - 18, NP + 22); G[:, k] = (G[:, NP - 19:NP + 21] + 2 * G[:, k] + G[:, NP - 17:NP + 23]) / 4
def nrm(G):
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; return n * np.sign((n * (G - [0, C[1], 0]) * [1, 1, .6]).sum())
for _ in range(12):                                        # the ends lie evenly
    k = slice(NP + 20, NP + NH - 1); G[1:-1, k] = (G[:-2, k] + 2 * G[1:-1, k] + G[2:, k]) / 4; G[:, k] = (G[:, NP + 19:NP + NH - 2] + 2 * G[:, k] + G[:, NP + 21:NP + NH]) / 4
N_ = nrm(G)
for _ in range(25): k = slice(NP + 10, NP + NH - 1); N_[1:-1, k] = (N_[:-2, k] + 2 * N_[1:-1, k] + N_[2:, k]) / 4; N_[:, k] = (N_[:, NP + 9:NP + NH - 2] + 2 * N_[:, k] + N_[:, NP + 11:NP + NH]) / 4; N_[:, -1] = N_[:, -2]
N_ /= np.linalg.norm(N_, axis=2)[..., None]; G[:, NP:] += N_[:, NP:] * (.003 * ss(0, .6, np.arange(NH) / NH))[None, :, None] * (1 + 1.3 * np.abs(np.linspace(-1, 1, NB)) ** 2)[:, None, None]
L_ = np.concatenate([np.zeros((NB, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); LS = L_[:, NP - 1]; print('scalp length', LS[NB // 2].round(3), 'ends', G[::20, -1].round(3).tolist())
def look(A, b, r):                                         # bilinear in (beta, row)
    x = np.clip((b + BM) / (2 * BM) * (NB - 1), 0, NB - 1.001); y = np.clip(r, 0, NP + NH - 1.001); i, j = x.astype(int), y.astype(int); s, t = (x - i)[..., None], (y - j)[..., None]; return A[i, j] * (1 - s) * (1 - t) + A[i + 1, j] * s * (1 - t) + A[i, j + 1] * (1 - s) * t + A[i + 1, j + 1] * s * t
K = 7; DB = 2 * BM / K; g = np.random.default_rng(424); SH = np.r_[.955, 1.0, .94, 1.02, .965, .99, .95]; WV = g.uniform(0, 6.28, K); FA = g.uniform(0, 6.28, (K, 12)); SPLIT = .58
# every lock ends in two blunt tongues of unequal length, not in a blade: how much shorter it is at each column (share of the hanging length)
FT = [-1, -.66, -.33, 0, .33, .66, 1]; FE = [[.15, .05, .03, .11, .02, .00, .09], [.10, .00, .01, .10, .05, .04, .14], [.14, .06, .04, .11, .01, .00, .10], [.11, .00, .01, .09, .04, .03, .13], [.12, .04, .03, .10, .00, .01, .11], [.14, .05, .04, .10, .01, .00, .10], [.09, .00, .02, .11, .04, .05, .15]]
def strand(k, t, r, fine):
    """Outside and inside of strand k at t (-1..1 across) and row r (0 hairline, NP the back of the head, NP + NH the tip)."""
    u = np.clip((r - NP) / NH, 0, 1); s = np.clip(r / NP, 0, 1); lat = 1 - .40 * ss(SPLIT, 1.04, u) ** 1.5; fork = np.interp(t, FT, FE[k]); sway_ = .22 * DB * np.sin(5.5 * u + 2.6 * (k + t / 2 * (1 - ss(SPLIT - .02, SPLIT + .16, u)))) * ss(.15, .7, u)
    edge = (k == 0) & (t < 0) | (k == K - 1) & (t > 0); bc = -BM + (k + .5) * DB; b = bc + t * DB / 2 * lat + sway_ + .10 * DB * np.sin(math.pi * 2 * s) * np.sin(1.3 * k) * (1 - np.abs(t)) * (1 - s)
    r2 = np.where(r > NP, NP + (r - NP) * (1 + (SH[k] - 1) * ss(SPLIT, 1, u)) * (1 - fork * ss(SPLIT, 1, u)), r); p = look(G, b, r2); n = look(N_, b, r2); n /= np.linalg.norm(n, axis=-1)[..., None]
    lift = ss(0, .20, s) * (1 - .30 * ss(.55, 1.0, s)); body_ = .0085 * lift * (1 - .72 * ss(.55, 1, u)); bump = .0066 * ss(0, .24, s) * (1 - .55 * ss(.50, 1, u)); pr = np.clip(1 - np.abs(t) ** 2.3, 0, 1) ** .62; pr = pr * (1 + .10 * np.sin(3 * t + WV[k])); h = body_ + bump * pr
    h = np.where(edge, h * np.clip(1 - np.abs(t) ** 4 * (1 - ss(.0, .25, u)), 0, 1), h); h = h * (1 - .75 * ss(.90, 1, u)) - .0012 * (s < .02)
    if fine:
        x = (t + .10 * np.sin(7 * s + 5 * u + WV[k])) * 1.0; d = sum(a * np.sin(f * x + FA[k, i] + (2.0 + .5 * i) * np.sin(1.7 * s + 2.2 * u + FA[k, i + 6])) for i, (f, a) in enumerate(((5, .0013), (9, .0010), (17, .0006), (29, .0004), (47, .0003), (71, .0002)))); h = h + d * (1 - np.abs(t) ** 12) * ss(0, .10, s) * (1 - .6 * ss(.85, 1, u))
    h = np.where(~(edge & (np.abs(t) > .8)), np.maximum(h, -.0030 + .0064 * ss(0, .026, s)), h); h = np.where(s < 1e-6, -.0030, h)
    return p + n * h[..., None], p + n * (.0006 + .0002 * u)[..., None]
def build(name, T, TI, rows_, fine, r_in, few=None, fr=0):      # few: the columns used above row fr
    V_, F_ = [], []
    def put(a): o = len(V_); V_.extend(a.reshape(-1, 3).tolist()); return o + np.arange(a.shape[0] * a.shape[1]).reshape(a.shape[:2])
    for k in range(K):
        r, t = np.meshgrid(rows_, T, indexing='ij'); A, _ = strand(k, t, r, fine); a = put(A); ri = rows_[rows_ >= r_in]; r, t = np.meshgrid(ri, TI, indexing='ij'); _, B = strand(k, t, r, False); b = put(B); o = len(rows_) - len(ri)
        for i in range(len(rows_) - 1):
            if few is None or i >= fr: F_.extend((a[i, j], a[i + 1, j], a[i + 1, j + 1], a[i, j + 1]) for j in range(len(T) - 1))
            else: F_.extend(tuple([a[i, j]] + [a[i + 1, x] for x in (range(j, j2 + 1) if i == fr - 1 else (j, j2))] + [a[i, j2]]) for j, j2 in zip(few[:-1], few[1:]))
        for i in range(len(ri) - 1): F_.extend((b[i, j], b[i, j + 1], b[i + 1, j + 1], b[i + 1, j]) for j in range(len(TI) - 1))
        sp = NP + (SPLIT - .02) * NH
        for i in range(len(ri) - 1):                       # sides: after the strands part, and the outer edge all the way
            for j, jj, out_ in ((0, 0, k == 0), (len(T) - 1, len(TI) - 1, k == K - 1)):
                if out_ or ri[i + 1] > sp: q = (a[i + o, j], b[i, jj], b[i + 1, jj], a[i + 1 + o, j]); F_.append(q if j == 0 else q[::-1])
        for j in range(len(TI) - 1):                       # the tip
            m = (len(T) - 1) // (len(TI) - 1); w = [a[-1, x] for x in range(j * m, (j + 1) * m + 1)]; F_.append(tuple([b[-1, j], b[-1, j + 1]] + w[::-1]))
    o = obj(name, V_, F_, 'hair'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); f = bm.faces; bm.normal_update(); q = sum((x.normal.dot(x.calc_center_median() - Vector((0, C[1], C[2])))) * x.calc_area() for x in f if x.calc_center_median().z > EZ + .03)
    if q < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); print(name, 'quads', len(bm.faces), 'open edges', sum(e.is_boundary for e in bm.edges), 'tris', sum(len(x.verts) - 2 for x in bm.faces)); bm.free(); return o
for p_ in [x for x in bpy.data.objects if x.type == 'MESH' and x is not body]: bpy.data.objects.remove(p_)
build('Hair', np.linspace(-1, 1, 65), np.linspace(-1, 1, 9), np.r_[np.linspace(0, NP, 190)[:-1], np.linspace(NP, NP + NH, 150)], True, NP * .72)
lowt = np.array(FT); rl = np.r_[np.array([0, .027, .10, .20, .33, .48, .63, .76, .89]) * NP, NP + np.array([.02, .16, .30, .44, .58, .74, .88, 1.0]) * NH]
build('HairPlain', lowt, np.array([-1, 0, 1]), rl, False, NP * .75, few=[0, 1, 3, 5, 6], fr=13)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
