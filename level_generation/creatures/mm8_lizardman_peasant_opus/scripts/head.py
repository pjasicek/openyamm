"""Step 1b: head and neck, eyes, fangs, teeth, mouth, ear fins. The skull is a loft whose rows and columns follow the head masters (pixels of references_head/left.png and
front.png); the mouth is a slit along one column with a pocket behind it, so the jaw can open. Writes work/head.blend:
HeadPlain (smooth surface for the game mesh), Head (with scale relief), Fin.L/R (membrane), FinSpine.L/R, FinRib.*, Eye.L/R, Fang.*, Tooth.*"""
exec(open(__file__.replace('head.py', 'helpers.py')).read()); bpy.ops.wm.read_factory_settings(use_empty=True); s_ = 4.4e-4; f_ = 3.4e-4
Yp = lambda px: -.2 + (np.asarray(px, float) - 30) * s_
Zp = lambda py: 1.615 - (np.asarray(py, float) - 290) * s_
#        T(px,py)   B(px,py)   M(px,py)   wm  wc  fc  wb  fb  wj  fj
ROW = [[34, 548, 40, 606, 32, 590, 60, 58, .35, 40, .75, 45, .5],
       [46, 512, 52, 622, 38, 597, 108, 106, .35, 70, .78, 85, .5],
       [72, 474, 80, 640, 62, 601, 142, 146, .35, 92, .80, 112, .55],
       [120, 436, 130, 652, 115, 598, 168, 172, .35, 104, .82, 132, .55],
       [185, 400, 195, 659, 185, 590, 192, 197, .35, 120, .82, 150, .55],
       [250, 369, 255, 663, 250, 581, 213, 220, .35, 146, .82, 165, .55],
       [315, 342, 300, 672, 318, 572, 234, 242, .36, 176, .82, 180, .52],
       [380, 319, 332, 690, 385, 565, 254, 262, .38, 200, .80, 192, .50],
       [445, 302, 354, 718, 445, 563, 266, 276, .40, 212, .78, 200, .48],
       [505, 293, 368, 748, 492, 568, 268, 280, .42, 214, .76, 206, .46],
       [560, 293, 375, 778, 520, 588, 258, 274, .42, 206, .76, 208, .45],
       [604, 312, 378, 806, 536, 620, 246, 258, .42, 190, .76, 208, .45],
       [632, 380, 379, 836, 544, 662, 236, 240, .42, 176, .76, 206, .45],
       [650, 476, 376, 868, 545, 712, 230, 226, .42, 166, .76, 204, .45],
       [676, 580, 370, 904, 545, 768, 226, 216, .42, 160, .76, 204, .45],
       [710, 685, 362, 952, 548, 832, 226, 214, .42, 160, .76, 206, .45],
       [752, 785, 352, 1004, 555, 900, 230, 220, .42, 164, .76, 210, .45],
       [798, 880, 345, 1060, 575, 975, 240, 232, .42, 174, .76, 218, .45],
       [842, 975, 340, 1120, 590, 1050, 254, 248, .42, 188, .76, 230, .45]]
NR, CU, CL = 230, 44, 26                                   # rows; columns from top to mouth, mouth to bottom (one side)
T = ctl(ROW, NR); yz = lambda a, b: np.c_[Yp(a), Zp(b)]; TT, BB, MM = yz(T[:, 0], T[:, 1]), yz(T[:, 2], T[:, 3]), yz(T[:, 4], T[:, 5]); W = T[:, 6:] * 1.0; NECK = 1 - .13 * ss(9, 13, np.linspace(0, len(ROW) - 1, NR))
def half(k):
    """Section k, his left side: CU+1 points from the top to the mouth, CL more to the bottom, (x, y, z)."""
    wm, wc, fc, wb, fb, wj, fj = W[k]; g = f_ * NECK[k]; t, b, m = TT[k], BB[k], MM[k]; p = lambda w, q: np.array([w * g, *q])
    up = np.array([p(0, t), p(wb * .58, t + (m - t) * .075), p(wb, m + (t - m) * (fb - .05)), p(wc, m + (t - m) * fc), p(wm, m)]); lo = np.array([p(wm, m), p(wj, m + (b - m) * fj), p(wj * .52, m + (b - m) * .93), p(0, b)])
    full = np.vstack([up[1] * [-1, 1, 1], up, lo[1:], lo[-2] * [-1, 1, 1]]); d = []
    def seg(i, j, n, last):
        out = []; 
        for a in range(i, j):
            p0, p1, p2, p3 = full[a - 1], full[a], full[a + 1], full[min(a + 2, len(full) - 1)]; u = np.linspace(0, 1, 20, endpoint=False)[:, None]; out.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
        out.append(full[j:j + 1]); q = np.vstack(out); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(x, L, q[:, c]) for c in range(3)], 1)
    return seg(1, 5, CU, 0), seg(5, 8, CL, 1)
H = [half(k) for k in range(NR)]; L_ = np.array([np.vstack([u, l[1:]]) for u, l in H]); n1 = CU + CL + 1                # (NR, n1, 3) from top to bottom, his left
for c in range(3):                                         # smooth along the rows
    for _ in range(6): L_[1:-1, :, c] = .5 * L_[1:-1, :, c] + .25 * (L_[:-2, :, c] + L_[2:, :, c])
S = 2 * (n1 - 1); full = np.concatenate([L_, (L_[:, 1:-1] * [-1, 1, 1])[:, ::-1]], 1)                                     # ring: top, his left side, bottom, his right side
pole = np.array([0, Yp(29.0), Zp(594)]); corner = int(np.argmin(np.abs(T[:, 4] - 478)))
# --- features on the ring grid: displacement along the normals
def normals(g):
    a = np.roll(g, -1, 1) - np.roll(g, 1, 1); b = np.gradient(g, axis=0); n = unit(np.cross(b, a)); c = g.mean(1, keepdims=True); return n * np.sign(((g - c) * n).sum(-1).mean())
def pt(px, py, side=1):
    """Surface point seen in the left profile at a pixel."""
    q = np.abs(full[:, :n1, 1] - Yp(px)) + np.abs(full[:, :n1, 2] - Zp(py)); i = np.unravel_index(q.argmin(), q.shape); p = full[i[0], i[1]].copy(); p[0] *= side; return p
ax = np.abs(full[..., 0]); G = lambda p, r, e=(1, 1, 1): np.exp(-(((ax - abs(p[0])) / r / e[0]) ** 2 + ((full[..., 1] - p[1]) / r / e[1]) ** 2 + ((full[..., 2] - p[2]) / r / e[2]) ** 2)); N0 = normals(full); D = np.zeros(full.shape[:2])
def line(pts, r):
    """A soft ridge along a polyline of profile pixels, both sides, fading out at its ends."""
    q = np.array([pt(*p) for p in pts]); q = spline(q, 60); am = np.minimum(1, 4 * np.minimum(np.linspace(0, 1, 60), np.linspace(1, 0, 60)) + .12); return np.max([m * np.exp(-((ax - abs(a[0])) ** 2 + (full[..., 1] - a[1]) ** 2 + (full[..., 2] - a[2]) ** 2) / r ** 2) for a, m in zip(q, am)], 0)
EYE_R = .0158; en = unit([.80, -.58, .10]); eye = np.array([.0730, Yp(304), Zp(453)]); ec = eye - en * (EYE_R + .0035)
D += .0060 * line([(170, 462), (215, 440), (255, 412), (310, 396), (375, 392), (430, 398), (500, 385)], .0140)      # base of the brow; the ridge itself comes after the lids
D -= .0045 * line([(150, 500), (200, 490), (245, 480)], .010); D -= .0025 * line([(235, 525), (330, 532), (430, 505)], .010)
D += .0075 * line([(425, 480), (480, 495), (535, 480)], .022) + .0095 * line([(500, 500), (522, 550), (512, 612)], .024); D += .0060 * line([(410, 618), (465, 620), (520, 604)], .019)       # full cheeks behind the mouth, jaw muscle
no = pt(84, 520); D += .0040 * G(no, .0125); D -= .0125 * G(no + [.001, -.001, .0005], .0066, (1, 1.25, .9)); D += .0022 * line([(60, 575), (150, 577), (260, 560), (400, 545), (480, 548)], .0062) + .0022 * line([(60, 618), (150, 618), (260, 604), (400, 590), (480, 592)], .0070)      # lips
g_ = full + N0 * D[..., None]
sg = np.where(np.arange(S) <= n1 - 1, 1, -1); cen = np.stack([sg * ec[0], np.full(S, ec[1]), np.full(S, ec[2])], -1)[None]; q = g_ - cen; q[..., 0] *= sg; r_ = np.linalg.norm(q, axis=-1); q = q / r_[..., None]
e1 = unit(np.cross([0, 0, 1], en)); e1 *= np.sign(e1[1]); e2 = np.cross(en, e1); e2 *= np.sign(e2[2]); rE = r_; cf = q @ en; ha, va = np.degrees(np.arctan2(q @ e1, cf)), np.degrees(np.arctan2(q @ e2, cf)); va = va - .10 * ha          # angles seen from the eyeball; the outer corner a little higher
op = np.sqrt((ha / 56) ** 2 + ((va + 2) / np.where(va > -2, 27, 31)) ** 2); lidw = 1 - ss(1.30, 2.05, op); lidw = np.where((cf > -.15) & (r_ < .055) & (ax > .02), lidw, 0)
want = EYE_R + .0012 + .0030 * np.exp(-((op - 1.16) / .13) ** 2) + .0012 * np.exp(-((op - 1.62) / .14) ** 2) - .0012 * np.exp(-((op - 1.40) / .08) ** 2) - .009 * (1 - ss(.86, 1.0, op)); w_ = (lidw * (1 - ss(.0245, .034, r_)))[..., None]; g_ = g_ * (1 - w_) + (cen + (q * np.stack([sg, np.ones(S), np.ones(S)], -1)[None]) * want[..., None]) * w_
zone = (np.exp(-(r_ / .034) ** 6) * ss(1.30, 1.75, op) * (ax > .02))[..., None]          # even out the skin round the lids
for _ in range(40): m_ = .25 * (np.roll(g_, 1, 1) + np.roll(g_, -1, 1) + np.concatenate([g_[:1], g_[:-1]]) + np.concatenate([g_[1:], g_[-1:]])); g_ = g_ + .55 * zone * (m_ - g_)
# the brow: a heavy ridge from the nostril over the eye to the root of the fin, hanging over the socket
N1 = normals(g_); ax = np.abs(g_[..., 0]); full = g_.copy(); br = .0105 * line([(92, 486), (140, 468), (195, 446), (245, 421), (300, 404), (355, 398), (415, 401), (475, 395), (535, 372)], .0118) + .0045 * line([(235, 432), (268, 418), (312, 411), (358, 414), (392, 424)], .0070); br = br * np.where(r_ < .05, ss(1.05, 1.75, np.where(va > 0, op, 9)), 1) * np.where((va < 0) & (r_ < .04) & (ax > .02), 0, 1)
g_ = g_ + unit(N1 * .85 + np.stack([sg * .45 * np.ones_like(ax), -.10 * np.ones_like(ax), -.12 * np.ones_like(ax)], -1)) * br[..., None]
for _ in range(4): m_ = .25 * (np.roll(g_, 1, 1) + np.roll(g_, -1, 1) + np.concatenate([g_[:1], g_[:-1]]) + np.concatenate([g_[1:], g_[-1:]])); g_ = g_ + .4 * ((br > .0008) & (op > 1.3))[..., None] * (m_ - g_)
# --- vertices with the mouth slit: columns CU (his left) and S-CU (his right) are doubled from the snout to the corner
V = [pole + [0, 0, .0004]]; idU = np.zeros((NR, S), int); idL = np.zeros((NR, S), int); ISLO = [0]
for r in range(NR):
    for s in range(S): idU[r, s] = idL[r, s] = len(V); V.append(g_[r, s]); ISLO.append(1 if CU < s < S - CU else 0)
V.append(pole - [0, 0, .0004]); ISLO.append(1); pl = len(V) - 1
for r in range(corner):
    for s in (CU, S - CU): idL[r, s] = len(V); V.append(g_[r, s] - [0, 0, .0006]); ISLO.append(1)
F, MI = [], []; up = lambda s: s < CU or s >= S - CU
for s in range(S):
    t = (s + 1) % S; I = idU if up(s) else idL; F.append((0 if up(s) else pl, I[0, t], I[0, s])); MI.append(0)
    for r in range(NR - 1): F.append((I[r, s], I[r, t], I[r + 1, t], I[r + 1, s])); MI.append(0)
# the pocket: palate and mouth floor, from the lips inwards to the middle, joined at the corner line
K = 9; mid = [0, 0]; rowsP = {}; IDS = {}
for kind, I, dz in ((0, idU, 1), (1, idL, -1)):
    ids = []
    for r in list(range(0, corner)) :
        a, b = np.array(V[I[r, CU]]), np.array(V[I[r, S - CU]]); row = [I[r, CU]]; dep = (.015 if kind == 0 else .011) * (ss(4, 34, r) if kind == 0 else ss(14, 50, r)) * (1 - ss(corner - 26, corner - 1, r))
        for k in range(1, K): u = k / K; row.append(len(V)); arch = min(1, 3.2 * min(u, 1 - u)) ** .7; V.append(a * (1 - u) + b * u + np.array([0, .003, dz * (dep * arch + .0005)])); ISLO.append(kind)
        row.append(I[r, S - CU]); ids.append(row)
    ids = np.array(ids); IDS[kind] = ids; pole_i = 0 if kind == 0 else pl
    for k in range(K):
        F.append((pole_i, ids[0, k], ids[0, k + 1])); MI.append(1)
        for r in range(len(ids) - 1): F.append((ids[r, k], ids[r, k + 1], ids[r + 1, k + 1], ids[r + 1, k])); MI.append(1)
    rowsP[kind] = ids[-1]
a, b = rowsP[0], rowsP[1]; F += [(a[k], a[k + 1], b[k + 1], b[k]) for k in range(K)]; MI += [1] * K; F += [(idU[corner, CU], a[0], b[0]), (idU[corner, S - CU], b[-1], a[-1])]; MI += [1, 1]
V = np.array(V); o = obj('HeadPlain', V, F, ['skin', 'mouth'], fix=False); o.data.polygons.foreach_set('material_index', MI); at = o.data.attributes.new('lower', 'INT', 'POINT'); at.data.foreach_set('value', np.array(ISLO, 'i4'))
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); e_ = [e for e in o.data.polygons]
v = verts(o); n = norms(o); far = v[np.argmax(v[:, 2])]; 
if n[np.argmax(v[:, 2])][2] < 0: o.data.flip_normals(); n = norms(o)
# --- the head of the game mesh: chosen rows and columns of the same skull, a ring patch round each eye, a small pocket
PV = np.array(V); BV = BVHTree.FromPolygons(PV.tolist(), [tuple(int(x) for x in f) for f in F]); c0 = corner; RW = [0, 5, 11, 18, 26, 34, 42, 50, 58, 66, 74, 82, 90, 98, c0 - 7, c0 + 1] + [int(x) for x in np.linspace(c0 + 1, NR - 1, 12)[1:]]; CW = [0, 7, 13, 17, 20, 23, 26, 29, 33, 38, 44, 48, 54, 62]; CW = CW + [70] + [S - c for c in CW[:0:-1]]; nd = sum(r < c0 for r in RW)
GV, GF, GM, gi = [], [], [], {}
def gv(i):
    if i not in gi: gi[i] = len(GV); GV.append(PV[i])
    return gi[i]
holeq = {1: [], -1: []}
for a, r in enumerate(RW[:-1]):
    for b, s in enumerate(CW):
        t, r2 = CW[(b + 1) % len(CW)], RW[a + 1]; I = idU if up(s) else idL; q = (int(I[r, s]), int(I[r, t]), int(I[r2, t]), int(I[r2, s])); c_ = PV[list(q)]; k = 1 if c_[:, 0].mean() > 0 else -1; d_ = c_ * [k, 1, 1] - ec; l_ = np.linalg.norm(d_, axis=1); m_ = (d_.mean(0)); cc = np.linalg.norm(m_)
        if ((np.vstack([d_, m_]) @ e1 / .0205) ** 2 + (np.vstack([d_, m_]) @ e2 / .0155) ** 2).min() < 1 and m_ @ en > 0 and abs(c_[:, 0].mean()) > .02: holeq[k].append(q)
        else: GF.append([gv(x) for x in q]); GM.append(0)
for b, s in enumerate(CW): t = CW[(b + 1) % len(CW)]; I = idU if up(s) else idL; GF.append([gv(0 if up(s) else pl), gv(int(I[0, t])), gv(int(I[0, s]))]); GM.append(0)
for k in (1, -1):
    ed = {}
    for q in holeq[k]:
        for a, b in zip(q, q[1:] + q[:1]): ed[(a, b)] = 1
    bd = {a: b for a, b in ed if (b, a) not in ed}; st_ = next(iter(bd)); loop = [st_]
    while bd[loop[-1]] != st_: loop.append(bd[loop[-1]])
    if len(loop) != len(bd): print('EYE HOLE not one loop', len(loop), len(bd))
    M_ = np.array([k, 1, 1]); fi_ = []
    for i in loop: d_ = PV[i] * M_ - ec; fi_.append(math.atan2(d_ @ e2, d_ @ e1))
    fi_ = np.unwrap(fi_); n_ = len(loop); un_ = np.linspace(fi_[0], fi_[0] + np.sign(fi_[-1] - fi_[0]) * 2 * math.pi, n_, endpoint=False); fi_ = .5 * fi_ + .5 * un_; prev = [gv(i) for i in loop]
    def seen(a, ro): p_ = ec + e1 * math.cos(a) * ro + e2 * math.sin(a) * ro; h_ = BV.ray_cast(Vector((p_ + en * .09) * M_), Vector(-en * M_), .2); return np.array(h_[0]) * M_ if h_[0] else None
    lid, inn_, mid_ = [], [], []                           # the outline of the eye as seen from the side: where the skin starts to cover the ball
    for a, i in zip(fi_, loop):
        for ro in np.arange(.002, EYE_R, .0004):
            h_ = seen(a, ro)
            if h_ is not None and (h_ - ec) @ en > math.sqrt(EYE_R ** 2 - ro ** 2): break
        lid.append(ro)
    lid = np.array(lid); print('eye opening mm', (lid * 1000).round(1).tolist()); lid = .25 * np.roll(lid, 1) + .5 * lid + .25 * np.roll(lid, -1)
    for a, i, ro in zip(fi_, loop, lid): q_ = lambda x, dz: ec + e1 * math.cos(a) * x + e2 * math.sin(a) * x + en * dz; inn_.append(q_(ro * .96, math.sqrt(max(0, EYE_R ** 2 - (ro * .96) ** 2)) - .0022) * M_)
    lp = [seen(a, ro + .0018) * M_ for a, ro in zip(fi_, lid)]; mid_ = [np.array(BV.find_nearest(Vector(.45 * PV[i] + .55 * p_))[0]) for i, p_ in zip(loop, lp)]
    for ring_ in (mid_, lp, inn_):
        cur = []
        for p_ in ring_: cur.append(len(GV)); GV.append(p_)
        for i in range(n_): j = (i + 1) % n_; GF.append([prev[i], prev[j], cur[j], cur[i]]); GM.append(0)
        prev = cur
    print('eye patch', k, n_, 'columns')
KW = [0, 3, 6, 9]; rw = RW[:nd]
for kind in (0, 1):
    I = IDS[kind]; pi_ = 0 if kind == 0 else pl
    for x, y in zip(KW, KW[1:]):
        GF.append([gv(pi_), gv(int(I[rw[0], x])), gv(int(I[rw[0], y]))]); GM.append(1)
        for a, b in zip(rw, rw[1:]): GF.append([gv(int(I[a, x])), gv(int(I[a, y])), gv(int(I[b, y])), gv(int(I[b, x]))]); GM.append(1)
A_, B_ = IDS[0][rw[-1]], IDS[1][rw[-1]]
for x, y in zip(KW, KW[1:]): GF.append([gv(int(A_[x])), gv(int(A_[y])), gv(int(B_[y])), gv(int(B_[x]))]); GM.append(1)
r2 = RW[nd]; GF += [[gv(int(idU[r2, CU])), gv(int(A_[0])), gv(int(B_[0]))], [gv(int(idU[r2, S - CU])), gv(int(B_[-1])), gv(int(A_[-1]))]]; GM += [1, 1]
go = obj('HeadGame', GV, GF, ['skin', 'mouth'], fix=False); go.data.polygons.foreach_set('material_index', GM); bm = bmesh.new(); bm.from_mesh(go.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(go.data); bm.free(); gv_ = verts(go)
if norms(go)[np.argmax(gv_[:, 2])][2] < 0: go.data.flip_normals()
print('HeadGame tris', sum(len(p.vertices) - 2 for p in go.data.polygons))
# --- scale relief: seeds in staggered rows on the ring grid, big plates on the skull, small ones on the cheeks, broad bands down the throat
arc = np.cumsum(np.r_[0, np.linalg.norm(np.diff(g_[:, 0], axis=0), axis=1)]) * .5 + np.cumsum(np.r_[0, np.linalg.norm(np.diff(g_[:, CU], axis=0), axis=1)]) * .5; seeds, size, tip = [], [], []; NG = normals(g_); thr = np.zeros(len(V))
pos = 0.004; row = 0
while pos < arc[-1]:
    r = int(np.searchsorted(arc, pos)); ring = g_[min(r, NR - 1)]; per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1))]; base = np.interp(pos, [0, .06, .16, .28, .5], [.0085, .0105, .0135, .0155, .0195]); x = (row % 2) * .5 * base
    while x < per[-1] - .4 * base:
        i = int(np.searchsorted(per, x)) % S; p = ring[i]; j = min(i, S - i) / (S / 2); sz = base * (1.22 if j < .24 else .80 if j < .72 and pos < .30 else 1.0)      # j: 0 top, 1 bottom
        if not (j > .80 and pos > .2): seeds.append(p); size.append(sz); d = g_[min(r + 3, NR - 1), i] - g_[max(r - 3, 0), i]; tip.append(unit(d))
        x += sz * 1.02
    pos += base * .84; row += 1
keep_ = [i for i, p in enumerate(seeds) if np.linalg.norm(p * [np.sign(p[0]) or 1, 1, 1] - ec) > .040 and p[1] > Yp(74)]; seeds, size, tip = ([q[i] for i in keep_] for q in (seeds, size, tip)); rng = np.random.default_rng(2); cand = [i for i in range(len(v)) if (.019 < np.linalg.norm(v[i] * [np.sign(v[i][0]), 1, 1] - ec) < .043 and abs(v[i][0]) > .02) or v[i][1] < Yp(80)]; rng.shuffle(cand)
for i in cand:                                             # round the eye: small even scales
    p = v[i]; z = .0062 + .10 * max(0, np.linalg.norm(p * [np.sign(p[0]) or 1, 1, 1] - ec) - .022) if p[1] > Yp(80) else .0086
    if np.min(np.linalg.norm(np.array(seeds) - p, axis=1)) > z * .92: seeds.append(p); size.append(z); tip.append(np.array([0, 1., -.2]))
seeds = np.array(seeds); size = np.array(size); me = o.data; inn = np.zeros(len(V))
rr = np.zeros(len(V)); jj = np.zeros(len(V)); rr[1:1 + NR * S] = np.repeat(arc, S); jj[1:1 + NR * S] = np.tile(np.minimum(np.arange(S), S - np.arange(S)) / (S / 2), NR)
for r in range(NR):
    for s in (CU, S - CU): rr[idL[r, s]] = arc[r]; jj[idL[r, s]] = CU / (S / 2)
for p in me.polygons:
    if p.material_index == 1:
        for i in p.vertices: inn[i] = 1
hi = o.copy(); hi.data = o.data.copy(); hi.name = 'Head'; bpy.context.scene.collection.objects.link(hi)          # twice finer for the relief
for k, x in (('rr', rr), ('jj', jj), ('inn', inn)): c_ = hi.data.attributes.new(k, 'FLOAT', 'POINT'); c_.data.foreach_set('value', x.astype('f4'))
bm = bmesh.new(); bm.from_mesh(hi.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True, smooth=0); bm.to_mesh(hi.data); bm.free(); v2 = verts(hi); v2 = lap(v2, neigh(hi), 4, taubin=True); setv(hi, v2); n2 = norms(hi)
def at_(k): x = np.empty(len(v2), 'f4'); hi.data.attributes[k].data.foreach_get('value', x); return x.astype(float)
rr, jj, inn = at_('rr'), at_('jj'), at_('inn'); h, _ = cells(v2, seeds, size, np.array(tip)); th = ss(.76, .82, jj) * ss(.17, .22, rr); band = (rr / .021 - 1.6 * (1 - jj) ** 1.5) % 1.0; bh = np.clip(np.minimum((1 - band) * 1.0 + .25, band * 14), 0, 1)
dist = lambda c, r, p: np.exp(-(np.minimum(np.linalg.norm(v2 - c, axis=1), np.linalg.norm(v2 - c * [-1, 1, 1], axis=1)) / r) ** p); amp = .0027 * (1 - dist(ec, .0225, 8) * .8) * (1 - dist(no, .008, 4)) * (1 - np.clip(inn * 1.5, 0, 1)) * np.interp(rr, [0, .03, .1], [.40, .75, 1]); rel = h * (1 - th) + bh * th * 1.25; setv(hi, v2 + n2 * ((rel - .75) * amp)[:, None])
for k in ('rr', 'jj', 'inn'): hi.data.attributes.remove(hi.data.attributes[k])
c_ = hi.data.attributes.new('throat', 'FLOAT', 'POINT'); c_.data.foreach_set('value', th.astype('f4')); hi.data.polygons.foreach_set('use_smooth', [True] * len(hi.data.polygons)); print('HEAD', len(V), len(v2), 'verts,', len(seeds), 'scales; corner row', corner, 'bbox', v.min(0).round(3), v.max(0).round(3))
# --- eyes
for sd, k in (('L', 1), ('R', -1)):
    c = ec * [k, 1, 1]; look = unit(en * [k, 1, 1] + np.array([0, -.25, 0])); u_ = unit(np.cross([0, 0, 1], look)); w_v = np.cross(look, u_); a = np.linspace(0, 2 * math.pi, 48, endpoint=False); rows = [c + look * EYE_R * math.cos(t) + (np.outer(np.cos(a), u_) + np.outer(np.sin(a), w_v)) * EYE_R * math.sin(t) for t in np.linspace(.02, 1.75, 28)]; vv, ff = grid(np.array(rows), cap0=True); eo = obj(f'Eye.{sd}', vv, ff, ['eye', 'pupil'])
    for p in eo.data.polygons: q_ = np.mean([vv[i] for i in p.vertices], 0) - c; a_1, b_1 = q_ @ u_, q_ @ w_v; p.material_index = 1 if (a_1 / .0022) ** 2 + (b_1 / .0085) ** 2 < 1 else 0
# --- fangs and small teeth, rooted under the upper lip
def lip(px, side): i = int(np.argmin(np.abs(MM[:corner, 0] - Yp(px)))); return g_[i, CU if side > 0 else S - CU].copy()
for i, (px, L, r) in enumerate(((33.2, .072, .0108), (50, .062, .0094))):
    for sd, k in (('L', 1), ('R', -1)): b = lip(px, k) + [-k * .0025, .0135, .0060]; claw(f'Fang{i}.{sd}', b, (k * (.02 + .10 * i), .12, -1), (0, 1, .1), L, r, S=12, N=12, flat=.9)
for i, (px, L) in enumerate(((195, .013), (262, .014), (330, .011), (386, .015))):
    for sd, k in (('L', 1), ('R', -1)): b = lip(px, k) + [-k * .0030, 0, .0035]; claw(f'Tooth{i}.{sd}', b, (k * .05, .1, -1), (0, 1, 0), L, .0034, S=8, N=6)
# --- ear fins: five ribs from one root line, a membrane with scalloped edge between them
RIB = [([560, 640, 780, 930, 1080, 1220], [345, 262, 155, 95, 96, 170], [.050, .066, .100, .140, .182, .226]), ([592, 690, 830, 950, 1110], [350, 286, 248, 240, 285], [.060, .082, .118, .148, .186]), ([596, 690, 800, 930, 1030], [395, 362, 355, 385, 430], [.066, .090, .118, .150, .176]),
       ([592, 680, 800, 890, 952], [432, 434, 480, 545, 598], [.071, .092, .122, .145, .160]), ([606, 680, 742, 782], [468, 520, 594, 660], [.074, .092, .112, .126]), ([640, 664, 684], [520, 590, 655], [.074, .077, .081])]
SWEEP = [(10, 1.12), (9, 1.12), (6, 1.10), (1, 1.06), (-3, 1.02), (0, 1)]                  # swept further back and a little larger than in the masters, as in the sprite
def swept(r_, w):
    a, b, x = (np.array(q, float) for q in r_); c, s = math.cos(math.radians(w[0])), math.sin(math.radians(w[0])); dx, dy = (a - a[0]) * w[1], (b - b[0]) * w[1]; return a[0] + dx * c - dy * s, b[0] + dx * s + dy * c, x[0] + (x - x[0]) * (1 + (w[1] - 1) * .6)
RIB = [swept(r_, w) for r_, w in zip(RIB, SWEEP)]
NU, NV = 40, 13; ribs = [spline(np.c_[x, Yp(a), Zp(b)], NU) for a, b, x in RIB]; dense = []
for i in range(len(ribs) - 1):
    for j in range(NV):
        t = j / NV; sc_ = 1 - (.25 if i < 4 else .16) * (4 * t * (1 - t)) ** .62; row = []
        for u in np.linspace(0, 1, NU) * sc_: k0 = u * (NU - 1); a = int(min(k0, NU - 2)); fr = k0 - a; A = ribs[i][a] * (1 - fr) + ribs[i][a + 1] * fr; B = ribs[i + 1][a] * (1 - fr) + ribs[i + 1][a + 1] * fr; row.append(A * (1 - t) + B * t)
        dense.append(np.array(row))
dense.append(ribs[-1]); mem = np.array(dense); jn = np.arange(len(mem)) / NV; bil = np.abs(np.sin(np.pi * jn)) ** .8
def sheet_normals(g): return unit(np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)))
nm = sheet_normals(mem); nm *= np.sign(nm[..., 0].mean()); uu = np.linspace(0, 1, NU); mem = mem - nm * (bil[:, None] * .0055 * np.sin(np.pi * np.clip(uu * 1.1, 0, 1)) ** .8)[..., None]; nm = sheet_normals(mem); nm *= np.sign(nm[..., 0].mean())
crease = .0006 * np.sin(jn[:, None] * 2 * np.pi * 5 + 3 * uu)
np.savez(P / 'work/fin.npz', mem=mem, nm=nm, ribs=np.array(ribs), nv=NV)
for sd, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); A = (mem + nm * (.0013 + crease)[..., None]) * M; B = (mem - nm * (.0013 - crease)[..., None]) * M; R_, C_ = mem.shape[:2]; va = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); m_ = R_ * C_; f = []
    for r in range(R_ - 1):
        for c in range(C_ - 1): a, b, d, e = r * C_ + c, r * C_ + c + 1, (r + 1) * C_ + c + 1, (r + 1) * C_ + c; f += [(a, b, d, e), (m_ + e, m_ + d, m_ + b, m_ + a)]
    per = [(0, c) for c in range(C_)] + [(r, C_ - 1) for r in range(1, R_)] + [(R_ - 1, c) for c in range(C_ - 2, -1, -1)] + [(r, 0) for r in range(R_ - 2, 0, -1)]
    for i in range(len(per)): a, b = (per[i][0] * C_ + per[i][1], per[(i + 1) % len(per)][0] * C_ + per[(i + 1) % len(per)][1]); f.append((b, a, m_ + a, m_ + b))
    obj(f'Fin.{sd}', va, f, 'membrane'); r0 = ribs[0] * M; u = np.linspace(0, 1, NU); r0 = spline(np.vstack([r0[0] + (r0[0] - r0[1]) * 2.2, r0]), 220); u = np.linspace(0, 1, 220); tube(f'FinSpine.{sd}', r0, .0135 * (1 - u) ** .55 * (1 + .30 * np.exp(-(u / .10) ** 2)) * (1 + .07 * np.abs(np.sin(u * 62)) ** .5) + .0009, 'skin', S=16)
    for i in range(1, 5): c = ribs[i] * M; tube(f'FinRib{i}.{sd}', c, .0060 * (1 - np.linspace(0, 1, NU)) ** .6 + .0008, 'skin', S=10)
save('head')
