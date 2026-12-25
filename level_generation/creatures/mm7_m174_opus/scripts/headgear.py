"""Step 1d: the golden sun mask with its beaded rim and seven flame rays (sprites sa0 to sa4), the grey cap with its strap, the man's skin behind them (eyes in the holes, ears, jaw, neck).
Writes work/high_headgear.npz and work/low_headgear.npz (built from the detailed parts by a weighted collapse, rays, rim and strap from their own rows)."""
exec(open(__file__.replace('headgear.py', 'helpers.py')).read()); sys.path.insert(0, str(P / 'scripts')); from interp import CubicSpline, PchipInterpolator, near
HI, LO = {}, {}; EC = J['eye.L'][0]; EZ = EC[2]; ZC = .0065      # height of the cap's front edge over the eye line is set below
def tri_of(o): o.data.calc_loop_triangles(); return coords(o), np.array([t.vertices[:] for t in o.data.loop_triangles]).reshape(-1, 3)
def put(D, name, v, f, m):
    v = np.asarray(v, float).reshape(-1, 3); f = np.asarray(f, int).reshape(-1, 3); m = np.array([m] * len(f)) if isinstance(m, str) else np.asarray(m); D[name + '|v'], D[name + '|f'], D[name + '|m'], D[name + '|c'] = v, f, m, np.array([COL[x] for x in m]).reshape(-1, 3)
def dec(o, n, dens, fac=.6):
    o.data.calc_loop_triangles(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(o.data.loop_triangles); m.use_collapse_triangulate = True; m.use_symmetry = True; m.symmetry_axis = 'X'; o.vertex_groups.clear(); g = o.vertex_groups.new(name='d'); [g.add([i], float(np.clip(dens(c), 0, 1)), 'REPLACE') for i, c in enumerate(coords(o))]
    m.vertex_group = 'd'; m.invert_vertex_group = True; m.vertex_group_factor = fac; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
def piece(name, lv):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); keep = set(np.load(P / 'scripts/skin_faces.npy').tolist()); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); o.vertex_groups.clear(); apply(o, 'SUBSURF', levels=lv); o.data.materials.clear(); return o
def edit(o, fn): bm = bmesh.new(); bm.from_mesh(o.data); fn(bm); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def clip(bm, co, no): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True)
def loops(o):
    """Border loops as index lists, longest first."""
    bm = bmesh.new(); bm.from_mesh(o.data); E = {}
    for e in bm.edges:
        if e.is_boundary: a, b = (v.index for v in e.verts); E.setdefault(a, []).append(b); E.setdefault(b, []).append(a)
    bm.free(); out = []; left = set(E)
    while left:
        s = left.pop(); L = [s]; p = s
        while True:
            q = [x for x in E[p] if x in left]
            if not q: break
            p = q[0]; left.discard(p); L.append(p)
        out.append(L)
    return sorted(out, key=len, reverse=True)
# ---------------------------------------------------------------- the mask: a cast face over his own, wider, with a long calm lower face, a full brow, a straight nose and a faint smile
# Cast metal has one outer surface, so it is a height field round a point in the head: directions run in rings round "straight ahead". No sockets, no mouth cavity, no torn loops.
YR = -.078; EX = .0385; o = piece('Src', 3); v = coords(o); N = normals(o); x, z = v[:, 0].copy(), v[:, 2] - EZ; LIP = -.0860 / 1.13
w = v.copy(); w[:, 0] = x * (1.13 + .03 * ss(0, .06, z)); w[:, 2] = EZ + z * np.where(z < 0, 1.13, 1.0); w += N * .0065; w[:, 1] -= .003; setco(o, w); sv, sf = tri_of(o); TR = BVHTree.FromPolygons(sv.tolist(), sf.tolist()); C0 = np.array([0, -.040, EZ - .070]); L_ = LIP * 1.13
def dirs(px, pz): a = np.hypot(px, pz); k = np.where(a > 1e-9, np.sin(a) / np.maximum(a, 1e-9), 1.); return np.stack([px * k, -np.cos(a), pz * k], -1)
NG = 421; AM = 1.95; g1 = np.linspace(-AM, AM, NG); PX, PZ = np.meshgrid(g1, g1); D_ = dirs(PX, PZ); RR = np.full(PX.shape, np.nan)
for i in range(NG):
    for j in range(NG // 2, NG):
        d = Vector(D_[i, j]); h = TR.ray_cast(Vector(C0) + d * .45, -d, .449)
        if h[0]: RR[i, j] = RR[i, NG - 1 - j] = (h[0] - Vector(C0)).length
RR = np.where(np.isnan(RR), .11, RR)
def smooth(A, n):
    for _ in range(n): B = np.pad(A, 1, mode='edge'); A = (4 * A + 2 * (B[:-2, 1:-1] + B[2:, 1:-1] + B[1:-1, :-2] + B[1:-1, 2:]) + B[:-2, :-2] + B[2:, 2:] + B[:-2, 2:] + B[2:, :-2]) / 16
    return A
XYZ = lambda R: C0 + D_ * R[..., None]; Q = XYZ(RR); ex, ez = np.abs(Q[..., 0]), Q[..., 2] - EZ; m = (((ex - EX) / .0245) ** 2 + ((ez + .0005) / .0125) ** 2 < 1) & (Q[..., 1] < YR); F_ = RR.copy()      # the eyes: a taut skin over the socket ...
F_[m] = np.median(RR[m])
for _ in range(900): B = np.pad(F_, 1, mode='edge'); F_ = np.where(m, (B[:-2, 1:-1] + B[2:, 1:-1] + B[1:-1, :-2] + B[1:-1, 2:]) / 4, F_)
RR = smooth(F_, 5); Q = XYZ(RR); ax, z = np.abs(Q[..., 0]), Q[..., 2] - EZ; gs = lambda d, s: np.exp(-(d / s) ** 2)
G2 = lambda x0, z0, sx, sz: np.exp(-((ax - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
def line(pts, s, a=1.0):
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(ax[..., None] - p[:, 0], z[..., None] - p[:, 1]); i = d.argmin(-1); return a * gs(d.min(-1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
# relief in mm, cut deep because the mask has to read at play distance and the game mesh samples it
BROW = [(.004, .0060), (.014, .0100), (.028, .0168), (.044, .0236), (.058, .0238), (.070, .0150)]; SMILE = [(.0, L_), (.013, L_ + .0004), (.026, L_ + .0045), (.037, L_ + .0115), (.0455, L_ + .0205)]
UPL = [(.0, L_ + .0062), (.006, L_ + .0082), (.018, L_ + .0092), (.031, L_ + .0145)]; LOL = [(.0, L_ - .0090), (.013, L_ - .0082), (.026, L_ - .0030), (.036, L_ + .0050)]; FOLD = [(.0175, -.046), (.030, -.0565), (.0455, -.0580), (.0545, -.0720), (.0530, -.0900)]
h = line(BROW, .0058, 9.6) - 9.0 * G2(EX, .0005, .0270, .0120) - 2.2 * G2(0, .024, .010, .010) - 2.5 * G2(.013, .002, .008, .012)                                             # a hard brow that slants down to the nose, the eyes deep under it
h += 4.6 * gs(ax, .0068) * ss(-.052, -.040, z) * ss(.022, .004, z) + 1.6 * G2(.0135, -.0475, .0060, .0060)                                       # strong straight nose, its wings
h += 5.0 * G2(.0600, -.026, .0170, .0110) + 4.6 * G2(.0420, -.0480, .0120, .0100) - 3.0 * G2(.0640, -.066, .012, .018)                          # cheek bones, the apples of the cheeks pushed up by the smile, hollows below
h += line(FOLD, .0036, -3.8)                                                                                                                  # the fold from the nose round the corner of the mouth
h += line(SMILE, .0027, -6.5) + line(UPL, .0036, 3.0) + line(LOL, .0052, 4.2) + line([(.0, L_ - .0190), (.012, L_ - .0180), (.024, L_ - .0125)], .0044, -3.2)      # the broad closed smile, corners drawn up
h += 3.6 * G2(0, L_ - .036, .020, .012)                                                                                                       # chin
RR = smooth(RR + h * .001 * ss(YR, YR - .025, Q[..., 1]), 1)
def rad(px, pz):
    a = np.clip((np.asarray(px) + AM) / (2 * AM) * (NG - 1), 0, NG - 1.001); b = np.clip((np.asarray(pz) + AM) / (2 * AM) * (NG - 1), 0, NG - 1.001); i, j = b.astype(int), a.astype(int); u, w = a - j, b - i; return (RR[i, j] * (1 - u) + RR[i, j + 1] * u) * (1 - w) + (RR[i + 1, j] * (1 - u) + RR[i + 1, j + 1] * u) * w
def on(px, pz): return C0 + dirs(np.asarray(px, float), np.asarray(pz, float)) * rad(px, pz)[..., None]
# its border: behind the temples and the cheeks, forward under the chin, one smooth line
def ylim(z): return YR - .064 * ss(-.068, -.146, z) + .006 * ss(.06, .11, z)
NB = 720; be = np.arange(NB) / NB * 2 * np.pi; al = np.linspace(.25, 1.9, 500); q = on(np.sin(be)[:, None] * al, np.cos(be)[:, None] * al); out = q[..., 1] > ylim(q[..., 2] - EZ); AR = al[np.where(out.any(1), out.argmax(1), 499)]
for _ in range(120): AR = (np.roll(AR, 1) + 2 * AR + np.roll(AR, -1)) / 4
AR = (AR + np.roll(AR[::-1], 1)) / 2; RIML = on(np.sin(be) * AR, np.cos(be) * AR)
NT = 240; t = np.linspace(0, 1, NT + 1)[1:]; G = on(np.sin(be) * AR * t[:, None], np.cos(be) * AR * t[:, None]); hv = np.vstack([on(0., 0.)[None], G.reshape(-1, 3)]); r, c = np.meshgrid(np.arange(NT - 1), np.arange(NB), indexing='ij'); c2 = (c + 1) % NB; a, b, e, d = [(k + 1).ravel() for k in (r * NB + c, r * NB + c2, (r + 1) * NB + c2, (r + 1) * NB + c)]; hf = np.vstack([np.c_[a, e, d], np.c_[a, b, e], np.c_[np.zeros(NB, int), 1 + np.arange(NB), 1 + (np.arange(NB) + 1) % NB]]); fl_ = np.cross(hv[hf[:, 1]] - hv[hf[:, 0]], hv[hf[:, 2]] - hv[hf[:, 0]]); fl_ = (fl_ * (hv[hf].mean(1) - C0)).sum(1) < 0; hf[fl_] = hf[fl_][:, ::-1]
HW, HU, HD = .0225, .0098, .0098      # almond shaped holes
def almond(n):
    """Points of his left eye hole, from the inner corner over the top and back."""
    k = n // 2; u = -np.cos(np.linspace(0, np.pi, k + 1)); up = np.c_[EX + HW * u, EZ + .0034 * u + HU * (1 - u ** 2) ** .80]; dn = np.c_[EX + HW * u, EZ + .0034 * u - HD * (1 - u ** 2) ** .72]; return np.vstack([up, dn[1:-1][::-1]])
def inhole(x, z): u = (np.abs(x) - EX) / HW; k = np.clip(1 - u ** 2, 0, 1); return (np.abs(u) < 1) & (z - EZ - .0034 * u < HU * k ** .80) & (z - EZ - .0034 * u > -HD * k ** .72)
mc = hv[hf].mean(1); keep_ = ~(inhole(mc[:, 0], mc[:, 2]) & (mc[:, 1] < YR - .01)); hf = hf[keep_]; ed = np.sort(np.vstack([hf[:, [0, 1]], hf[:, [1, 2]], hf[:, [2, 0]]]), 1); ue, cn = np.unique(ed, axis=0, return_counts=True); bd = np.unique(ue[cn == 1]); bd = bd[(np.abs(np.abs(hv[bd, 0]) - EX) < .03) & (np.abs(hv[bd, 2] - EZ) < .02) & (hv[bd, 1] < YR - .01)]
al_ = almond(400)[:, :]; k = np.hypot(np.abs(hv[bd, 0])[:, None] - al_[:, 0], hv[bd, 2][:, None] - al_[:, 1]).argmin(1); hv[bd, 0] = np.sign(hv[bd, 0]) * al_[k, 0]; hv[bd, 2] = al_[k, 1]; print('mask: points on the eye rims', len(bd), 'faces', len(hf)); put(HI, 'Mask', hv, hf, 'gold')
mid_ = on(np.zeros(300), np.linspace(-1.5, 1.6, 300)); print('profile z,y mm', [(round(1000 * (a[2] - EZ)), round(1000 * a[1])) for a in mid_[::9]])
# ---- the game mask: points set by hand on the features (x, height over the eye line, mm), triangulated between fixed lines, one half and its mirror image
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
gp = np.linspace(-1.9, 1.9, 761); GX, GZ = np.meshgrid(gp, gp); GQ = on(GX, GZ).reshape(-1, 3); fr_ = (np.hypot(GX, GZ).ravel() < 1.45) & (GQ[:, 1] < -.07); GI = np.nonzero(fr_)[0]; kd = KDTree(len(GI)); [kd.insert((GQ[i, 0], 0, GQ[i, 2] - EZ), n) for n, i in enumerate(GI)]; kd.balance()
def par(x, z): i = GI[kd.find((x, 0, z))[1]]; return np.array([GX.flat[i], GZ.flat[i]])
LZ = L_ * 1000; NZ = float(1000 * (mid_[(mid_[:, 2] - EZ < -.03) & (mid_[:, 2] - EZ > -.07)][:, [1, 2]][:, 0].argmin() * 0 + mid_[(mid_[:, 2] - EZ < -.03) & (mid_[:, 2] - EZ > -.07)][mid_[(mid_[:, 2] - EZ < -.03) & (mid_[:, 2] - EZ > -.07)][:, 1].argmin(), 2] - EZ)); print('nose tip at', round(NZ, 1), 'lips', round(LZ, 1))
MIDL = [(0, 106), (0, 98), (0, 88), (0, 77), (0, 65), (0, 53), (0, 40), (0, 27), (0, 17), (0, 9), (0, -1), (0, -12), (0, -26), (0, NZ + 7), (0, NZ), (0, NZ - 8), (0, NZ - 14), (0, LZ + 11), (0, LZ + 6), (0, LZ), (0, LZ - 7), (0, LZ - 12), (0, LZ - 20), (0, LZ - 32), (0, LZ - 43), (0, LZ - 55)]
mm = lambda L, dz=0., dx=0.: [(1000 * a + dx, 1000 * b + dz) for a, b in L]
LINES = [mm(BROW[:]), [(5, 1.5), (13, 5), (20, 9.5), (30, 13), (44, 17), (57, 16), (66, 8.5)], mm(BROW, 9, 1),                                        # crest of the brow, its hard lower edge, the slope above
         [(5.5, 1), (5.5, -14), (6.5, -28), (8.5, NZ + 7), (8, NZ - 3)], [(12.5, -6), (13, -20), (17.5, NZ + 9), (19, NZ), (14, NZ - 8), (7, NZ - 9)],      # ridge and flank of the nose, its wing and base
         mm(SMILE), mm(UPL) + [(40.5, LZ + 18)], mm(LOL) + [(43, LZ + 13)], [(0, LZ - 19), (12, LZ - 18), (24, LZ - 12.5), (36, LZ - 5)],                 # closing line, both lips, crease under them
         mm(FOLD), [(24, NZ + 6), (33, NZ + 1), (42, NZ + 2), (51, NZ - 3), (59, NZ - 16)], [(48, -20), (60, -24), (72, -22)]]                             # smile fold, apple of the cheek, cheek bone
FREE = [(63, 44), (72, 38), (48, 50), (30, 47), (12, 44), (80, 22), (20, 30), (38, 36), (56, 34), (69, 24), (77, 10), (79, -10), (77, -32), (72, -52), (64, -64), (30, -24), (24, -32), (42, -28), (54, -38), (66, -40), (62, -84), (50, -104), (44, -86), (34, -100), (22, LZ - 25), (11, LZ - 28), (0, LZ - 36), (20, LZ - 40), (34, LZ - 34), (0, LZ - 47), (14, LZ - 50), (22, LZ + 17), (12, LZ + 13)]
pts, seg = [], []
def add(p, half=True):
    p = np.array(p, float)
    if half and p[0] < .004: p[0] = 0
    for i, q in enumerate(pts):
        if np.hypot(*(q - p)) < .012: return i
    pts.append(p); return len(pts) - 1
def chain(L, closed=False): i = [k for n, k in enumerate(L) if n == 0 or k != L[n - 1]]; seg.extend(zip(i, i[1:] + (i[:1] if closed else []))); return i
KR = 27; q_ = RIML[:NB // 2 + 1]; d_ = np.diff(q_, axis=0); l_ = np.linalg.norm(d_, axis=1); e_ = d_ / l_[:, None]; tu = np.r_[0, np.arccos(np.clip((e_[1:] * e_[:-1]).sum(1), -1, 1))]; g_ = np.r_[0, np.cumsum(l_ + .050 * tu)]; ri = np.interp(np.linspace(0, g_[-1], KR + 1), g_, np.arange(NB // 2 + 1)).round().astype(int);      # closer where the outline bends
rp = [np.array([np.sin(be[i]) * AR[i], np.cos(be[i]) * AR[i]]) for i in ri]; rl = [add(p) for p in rp]; chain(rl); EYE = almond(16); ey = chain([add(par(a, b - EZ)) for a, b in EYE], True)
ml = [rl[0]] + [add([0, par(0, z / 1000)[1]]) for _, z in MIDL] + [rl[-1]]; ml = sorted(set(ml), key=lambda i: -pts[i][1]); chain(ml)
o8 = np.array([[a, b - EZ] for a, b in almond(10)]); ce_ = np.array([EX, .0008]); lid = [add(par(*(ce_ + (p - ce_) * [1.28, 1.42]))) for p in o8]; chain(lid, True)
for L in LINES: chain([add(par(a / 1000, b / 1000)) for a, b in L])
for a, b in FREE: add(par(a / 1000, b / 1000))
for f, ns in ((.92, range(0, KR - 4, 2)), (.82, range(1, KR // 2 + 2, 2)), (.68, range(2, KR // 2 + 1, 3)), (.50, range(2, KR // 2, 4))): [add(p * f) for n, p in enumerate(rp) if n in ns and (f > .8 or on(*(p * f))[2] - EZ > .040)]      # the forehead in even rings: no facet
cv, ce2, cf, ov, oe, of_ = delaunay_2d_cdt([Vector(p) for p in pts], [tuple(e) for e in seg], [], 0, 1e-5); lv = np.array([p[:] for p in cv]); lf = np.array([f for f in cf]); m2 = lv[lf].mean(1); q3 = on(lv[:, 0], lv[:, 1]); q3[lv[:, 0] < 1e-6, 0] = 0
ern = [next(k for k, o_ in enumerate(ov) if i in o_) for i in ey]; q3[ern, 0] = [pts and EYE[n][0] for n in range(len(ern))]; q3[ern, 2] = [EYE[n][1] for n in range(len(ern))]; es = set(ern); lf = np.array([f for f in lf if not set(f) <= es]); mc = q3[lf].mean(1); lf = lf[~(inhole(mc[:, 0], mc[:, 2]) & (mc[:, 1] < YR - .01))]
rq = q3 - C0; used = np.unique(lf); re_ = -np.ones(len(q3), int); re_[used] = np.arange(len(used)); q3 = q3[used]; lf = re_[lf]; ern = [re_[i] for i in ern]; nL = len(q3); onm = q3[:, 0] == 0; mir = np.where(onm, np.arange(nL), 0); mir[~onm] = nL + np.arange((~onm).sum()); V2 = np.vstack([q3, q3[~onm] * [-1, 1, 1]]); F2 = np.vstack([lf, mir[lf]]); t_ = V2[F2]; n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); bad = (n_ * (t_.mean(1) - C0)).sum(1) < 0; F2[bad] = F2[bad][:, ::-1]
ex_v, ex_f = [], []; n0 = len(V2); print('low mask', len(F2), 'points', n0)
for l in (ern, [int(mir[i]) for i in ern]):                # the thickness of the metal round each eye
    c = V2[l].mean(0); I = c + (V2[l] - c) * [.95, 1, .93] + [0, .0050, 0]; m = len(l); k = n0 + len(ex_v); ex_v += I.tolist(); q = np.array([t for i in range(m) for t in ((l[i], l[(i + 1) % m], k + (i + 1) % m), (l[i], k + (i + 1) % m, k + i))]); vv = np.vstack([V2, np.array(ex_v)]); t = vv[q]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ex_f += (q if (nn * (c - t.mean(1)) * [1, 0, 1]).sum() > 0 else q[:, ::-1]).tolist()
def lips(c):
    x_, z_ = np.abs(c[:, 0]), c[:, 2] - EZ; up = np.interp(x_, *np.array(UPL + [(.0405, L_ + .018), (.0455, L_ + .0205)]).T); lo = np.interp(x_, *np.array(LOL + [(.043, L_ + .013), (.0455, L_ + .0205)]).T); return (x_ < .0455) & (z_ < up + .0004) & (z_ > lo - .0004) & (c[:, 1] < -.10)
mv, mf_ = np.vstack([V2, np.array(ex_v)]), np.vstack([F2, np.array(ex_f)]); put(LO, 'Mask', mv, mf_, np.where(lips(mv[mf_].mean(1)), 'lip', 'gold')); put(HI, 'Mask', HI['Mask|v'], HI['Mask|f'], np.where(lips(HI['Mask|v'][HI['Mask|f']].mean(1)), 'lip', 'gold'))
# the beaded rim follows the mask's border
R0 = RIML.copy()
def rim_at(ang):
    """Point of the rim in direction ang (degrees from straight up, + = his left) seen from the face's middle."""
    c = np.array([0, 0, EZ - .005]); t = np.degrees(np.arctan2(R0[:, 0], R0[:, 2] - c[2])); return R0[np.abs((t - ang + 180) % 360 - 180).argmin()]
def section(c, S, rad, flat=.8):
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; out = c - np.array([0, 0, EZ - .005]); out -= t * (out * t).sum(1)[:, None]; out /= np.linalg.norm(out, axis=1)[:, None]; b = np.cross(t, out); a_ = np.linspace(0, 2 * np.pi, S, endpoint=False) + np.pi / 4; return c[:, None] + rad * (np.cos(a_)[None, :, None] * out[:, None] + flat * np.sin(a_)[None, :, None] * b[:, None])
def ringf(R, C): r, c = np.meshgrid(np.arange(R), np.arange(C), indexing='ij'); a, b, e, f = (r * C + c).ravel(), (r * C + (c + 1) % C).ravel(), ((r + 1) % R * C + (c + 1) % C).ravel(), ((r + 1) % R * C + c).ravel(); return np.r_[np.c_[a, f, e], np.c_[a, e, b]]
def sgn(v, f, mid): t = np.asarray(v).reshape(-1, 3)[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return f if (n * (t.mean(1) - mid)).sum() > 0 else f[:, ::-1]
G = section(R0[ri_ := np.r_[ri, NB - ri[1:-1][::-1]] % NB], 3, .0064); f = ringf(len(ri_), 3); put(LO, 'Rim', G, sgn(G, f, np.repeat(R0[ri_], 3, 0)[f[:, 0]]), 'gold')
bv, bf, k = [], [], 0; ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R0, R0[:1]]), axis=0), axis=1))]; nb = round(ls[-1] / .0098); sp_ = [(math.sin(p) * math.cos(t), math.sin(p) * math.sin(t), math.cos(p)) for p in np.linspace(0, math.pi, 13) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; sf = [q for r in range(12) for c in range(16) for q in ((r * 16 + c, (r + 1) * 16 + c, (r + 1) * 16 + (c + 1) % 16), (r * 16 + c, (r + 1) * 16 + (c + 1) % 16, r * 16 + (c + 1) % 16))]
for i in range(nb): c = np.array([np.interp((i + .5) / nb * ls[-1], ls, np.r_[R0[:, j], R0[0, j]]) for j in range(3)]); bv += (c + np.array(sp_) * .0054).tolist(); bf += [[a + k for a in q] for q in sf]; k += len(sp_)
bv = np.array(bv); bf = np.array(bf); put(HI, 'Rim', bv, sgn(bv, bf, np.repeat(np.array(bv).reshape(nb, -1, 3).mean(1), len(sp_), 0)[bf[:, 0]]), 'gold')
# ---------------------------------------------------------------- seven rays: wavy flames, closed solids, leaning back and sweeping back at the sides like the sprite's
RAYS = [(0, (0, .018, 2.085), .0205, 19, 3.2), (27, (.150, .022, 1.945), .0185, 15, 2.5), (57, (.298, .050, 1.850), .0190, 17, 2.8), (86, (.268, .046, 1.722), .0175, 15, 2.6)]
def ray(ang, tip, w0, n, waves, S, sd):
    """A flat flame: rooted 3 cm inside, behind the rim, wide at the root, small even waves that die out to a sharp tip."""
    b = rim_at(ang) + [0, .006, 0]; mid = np.array([0, b[1], EZ + .01]); inn = mid - b; inn /= np.linalg.norm(inn); tip = np.array(tip, float); d = tip - b; d /= np.linalg.norm(d); b = b + (inn * .5 - d * .5) * .034; d = tip - b; L = np.linalg.norm(d); d /= L; u = np.linspace(0, 1, n) if n > 60 else np.r_[0, .06, np.linspace(.125, 1, n - 2)]
    nrm_ = np.cross(d, np.cross([0, -1., 0], d)); nrm_ /= np.linalg.norm(nrm_); side = np.cross(d, nrm_); q = 2 * np.pi * waves * u ** .95; c = b + np.outer(u * L, d) + np.outer(np.sin(q + .3) * .0062 * ss(.04, .20, u) * (1 - .45 * u), side)
    wd = w0 * (1 - u) ** .80 + .0010; th = wd * .42; a = np.linspace(0, 2 * np.pi, S, endpoint=False); G = c[:, None] + np.cos(a)[None, :, None] * wd[:, None, None] * side + np.sin(a)[None, :, None] * th[:, None, None] * nrm_; return G * [sd, 1, 1]
for i, (ang, tip, w0, n, wv) in enumerate(RAYS):
    for sd in ((1,) if ang == 0 else (1, -1)):
        nm = f'Ray{i}' + ('' if ang == 0 else '.L' if sd > 0 else '.R')
        for D, n_, S in ((LO, n, 4), (HI, 160, 24)):
            G = ray(ang, tip, w0, n_, wv, S, sd); n_ = len(G); q = G.reshape(-1, 3); r, c = np.meshgrid(np.arange(n_ - 1), np.arange(S), indexing='ij'); a, b, e, f_ = (r * S + c).ravel(), (r * S + (c + 1) % S).ravel(), ((r + 1) * S + (c + 1) % S).ravel(), ((r + 1) * S + c).ravel()
            if D is LO: q = np.vstack([q[:-S], G[-1].mean(0)[None]]); k = (n_ - 2) * S; m = f_ < k + S; f = np.r_[np.c_[a, f_, e][m], np.c_[a, e, b][m], np.array([(k + j, len(q) - 1, k + (j + 1) % S) for j in range(S)])]
            else: f = np.r_[np.c_[a, f_, e], np.c_[a, e, b]]
            mid = np.vstack([np.repeat(G.mean(1), S, 0), G[-1].mean(0)[None]])[: len(q)]; put(D, nm, q, sgn(q, f, mid[f[:, 0]]), 'gold')
# over the ears, behind them straight down under the collar
# ---------------------------------------------------------------- the cap: tight grey cloth over the skull, its edge over the ear and down behind it to the nape; a thin brown strap
CUTZ = lambda y: EZ + .020 - .215 * (np.asarray(y) > .004); NAPE = (Vector((0, .004, EZ - .03)), Vector((0, -1, .10)).normalized()); face = piece('Face', 2); fv = coords(face); e_ = (np.hypot((np.abs(fv[:, 0]) - EC[0]) / 1.35, fv[:, 2] - EZ) < .030) & (fv[:, 1] < -.09); fv[e_, 0] += np.sign(fv[e_, 0]) * (EX - EC[0]); setco(face, fv)
o = bpy.data.objects.new('Cap', face.data.copy()); sc.collection.objects.link(o)
def capcut(bm):
    clip(bm, (0, YR - .004, 0), (0, -1, 0)); 
    for co, no in ((Vector((0, 0, EZ + .020)), Vector((0, 0, 1))), NAPE): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    def keep(c): return c.z > EZ + .020 or ((c - NAPE[0]).dot(NAPE[1]) < 0 and c.z > 1.455 - .30 * (c.y + .02) + .9 * max(abs(c.x) - .05, 0))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES')
edit(o, capcut); v = coords(o); L = loops(o)[0]; bd = np.zeros(len(v), bool); bd[L] = True
ear = (np.abs(v[:, 0]) > .072) & (v[:, 2] < EZ + .035) & (v[:, 1] < .035) & ~bd; setco(o, v); N = normals(o); d = near(v, v[L]); setco(o, v + N * (-.0022 + .0072 * ss(0, .009, d))[:, None]); apply(o, 'SMOOTH', factor=.5, iterations=3); v, f = tri_of(o)
v = v + normals(o) * (.0011 * np.exp(-(v[:, 0] / .0016) ** 2) + .0009 * np.exp(-((np.abs(v[:, 0]) - .046) / .0016) ** 2))[:, None]; put(HI, 'Cap', v, f, 'cap'); dec(o, 250, lambda c: .3 + .6 * (c[2] < EZ + .03 and c[1] < .02)); v, f = tri_of(o); put(LO, 'Cap', v, f, 'cap'); CB = BVHTree.FromPolygons(HI['Cap|v'].tolist(), HI['Cap|f'].tolist())
def strap(n, S):
    a = np.radians(np.linspace(-118, 118, n)); rows = []
    for t in a:
        zz = EZ + .036 + .006 * math.cos(t); d = Vector((math.sin(t), math.cos(t), 0)); q = []
        for dz, of in S: h = CB.ray_cast(Vector((0, -.045, zz + dz)) + d * .25, -d); q.append((np.array(h[0]) if h[0] else np.array(Vector((0, -.045, zz + dz)) + d * .095)) + np.array(d) * of)
        rows.append(q)
    return np.array(rows)
for D, n, S in ((LO, 17, ((-.0048, -.001), (-.0040, .0026), (.0040, .0026), (.0048, -.001))), (HI, 200, ((-.0050, -.001), (-.0046, .0016), (-.003, .0026), (.003, .0026), (.0046, .0016), (.0050, -.001)))):
    G = strap(n, S); R, C = G.shape[:2]; r, c = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); a, b, e, f_ = (r * C + c).ravel(), (r * C + c + 1).ravel(), ((r + 1) * C + c + 1).ravel(), ((r + 1) * C + c).ravel(); put(D, 'Strap', G, sgn(G, np.r_[np.c_[a, f_, e], np.c_[a, e, b]], np.array([0, -.045, EZ + .04])), 'strap')
# ---------------------------------------------------------------- the man behind: neck, jaw, ears and a piece of skin round each eye; eyeballs
def see(c):
    a = abs(c.x); eye_ = np.hypot((a - EX) / 1.35, c.z - EZ) < .0270 and c.y < -.09; back = c.y > YR - .010 and (c.z < EZ + .032 and c.y < .016) and c.z > 1.458 - .30 * (c.y + .02) + .9 * max(a - .05, 0); under = c.z < EZ - .078 and c.y > -.150 and c.z > 1.458 - .30 * (c.y + .02) + .9 * max(a - .05, 0) and c.y <= YR - .010; return eye_ or back or under
edit(face, lambda bm: bmesh.ops.delete(bm, geom=[f for f in bm.faces if not see(f.calc_center_median())], context='FACES')); v, f = tri_of(face); put(HI, 'Skin', v, f, 'skin')
dec(face, 430, lambda c: .15 + .75 * (np.hypot(abs(c[0]) - EX, c[2] - EZ) < .028) * (c[1] < -.09) + .35 * (abs(c[0]) > .078)); v, f = tri_of(face); put(LO, 'Skin', v, f, 'skin')
for s, k in (('.L', 1), ('.R', -1)):
    r = .0140; c0 = np.array([k * EX, EC[1] + (0 if EC[1] > -.13 else .002), EC[2]])
    for D, rings, S in ((LO, (0, 13, 25, 50, 78), 10), (HI, tuple(range(0, 92, 3)), 40)):
        q = [c0 + [0, -r, 0]]; m = []
        for t in rings[1:]: a = np.linspace(0, 2 * np.pi, S, endpoint=False); t = math.radians(t); q += [c0 + r * np.array([math.sin(t) * math.cos(b), -math.cos(t), math.sin(t) * math.sin(b)]) for b in a]
        f = [(0, 1 + (j + 1) % S, 1 + j) for j in range(S)]; m = ['dark'] * S
        for i in range(len(rings) - 2): f += [t for j in range(S) for t in ((1 + i * S + j, 1 + i * S + (j + 1) % S, 1 + (i + 1) * S + (j + 1) % S), (1 + i * S + j, 1 + (i + 1) * S + (j + 1) % S, 1 + (i + 1) * S + j))]; m += ['iris' if rings[i + 2] <= 27 else 'eye'] * 2 * S
        q = np.array(q); put(D, 'Eye' + s, q, sgn(q, np.array(f), c0), m)
np.savez(P / 'work/high_headgear.npz', **HI); np.savez(P / 'work/low_headgear.npz', **LO); np.savez(P / 'work/head_lines.npz', rim=R0, tips=np.array([t[1] for t in RAYS]), ec=EC, ex=EX, lip=EZ + L_); print('LOW', {k[:-2]: len(v) for k, v in LO.items() if k.endswith('|f')}, 'sum', sum(len(v) for k, v in LO.items() if k.endswith('|f')))
