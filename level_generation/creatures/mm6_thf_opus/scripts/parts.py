"""Step 1c: every garment but the hooded cloak: tight trousers, boots with a turned top, jerkin (vest and slit skirt) with studs, green undershirt
(sleeves and skirt), belt, buckle, dagger in its sheath, pouch on its strap, bracers. Each part is one surface function sampled finely for the detailed
model ('X') and coarsely for the game mesh ('X_low'); trousers, vest and boots are thinned by low.py. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
from math import pi, sin, cos
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a_, b_): b_.objects = ['Suit', 'Torso']
SU = b_.objects[0]; TO = b_.objects[1]; tv = np.array([v.co[:] for v in TO.data.vertices]); tf = [tuple(p.vertices) for p in TO.data.polygons]; TB_ = BVHTree.FromPolygons(tv.tolist(), tf); sv = np.array([v.co[:] for v in SU.data.vertices]); sf = [tuple(p.vertices) for p in SU.data.polygons]; SB = BVHTree.FromPolygons(sv.tolist(), sf)
un = lambda v: np.asarray(v, float) / np.linalg.norm(v); Z = np.array([0, 0, 1.])
R_ = lambda n: np.linspace(0, 1, n); A_ = lambda n, o=0: np.linspace(0, 1, n, endpoint=False) + o / n
def part(name, surf, hi, lo, m, close_u=True, close_v=False, cap0=False, cap1=False, mats=None):
    """surf(p, q) -> (len(p), len(q), 3): p runs along, q round. mats(p) names the material per row."""
    out = []
    for tag, (p, q) in (('', hi), ('_low', lo)):
        p, q = np.asarray(p, float), np.asarray(q, float); v, f = grid(np.asarray(surf(p, q)), close_u, close_v, cap0, cap1); LAST.clear(); o = obj(name + tag, v, f, m)
        if mats:
            names = list(dict.fromkeys(mats(x) for x in p)); o.data.materials.clear(); [o.data.materials.append(mat(n)) for n in names]; S = len(q); k = S if close_u else S - 1; mid = [(p[i] + p[i + 1]) / 2 for i in range(len(p) - 1)]
            for i, pl in enumerate(o.data.polygons): pl.material_index = names.index(mats(mid[min(i // k, len(mid) - 1)] if i < k * len(mid) else p[0] if i < k * len(mid) + S and cap0 else p[-1]))
        out.append(fix(o) if (close_u and ((cap0 and cap1) or close_v)) else o)
    return out
def outward(names, c, flip=1):
    for n in names:
        me = bpy.data.objects[n].data; q = np.array([p.center[:] for p in me.polygons]); k = np.array([p.normal[:] for p in me.polygons])
        if ((q - np.asarray(c)) * k).sum() * flip < 0: me.flip_normals(); me.update()
def dome(name, c, n, r, h, m='steel', S=10):               # a stud, only on the detailed surface
    n = un(n); x = un(np.cross(n, (0.3, .2, 1))); y = np.cross(n, x); a = np.linspace(0, 2 * pi, S, endpoint=False); rows = np.array([c + np.outer(np.cos(a) * r * cr, x) + np.outer(np.sin(a) * r * cr, y) + n * h * k for cr, k in ((1.05, -.4), (1, .25), (.75, .75), (.35, 1))]); v, f = grid(rows, cap1=True); LAST.clear(); return fix(obj(name, v, f, m))
def from_suit(name, keep, m, disp=None, lv=1, sv=sv, sf=sf):
    """A piece of the even skin round the body, moved out by disp(v, n)."""
    F = [f for f in sf if keep(sv[list(f)].mean(0))]; ix = {i: k for k, i in enumerate(sorted({i for f in F for i in f}))}; o = obj(name, sv[list(ix)], [[ix[i] for i in f] for f in F], m); LAST.clear(); me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):                                     # an even cut line
        rim = {v: [e.other_vert(v).co.copy() for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary}
        for v, q in rim.items():
            if len(q) == 2: v.co = v.co * .4 + (q[0] + q[1]) * .3
    bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o; mm = o.modifiers.new('s', 'SUBSURF'); mm.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; me.update()
    v = np.array([x.co[:] for x in me.vertices]); n = np.array([x.normal[:] for x in me.vertices]); v = v + n * (disp(v, n)[:, None] if disp else 0); me.vertices.foreach_set('co', v.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    return o
NZ = J['neck01'][0][2]; AX = np.array([0, -.004]); S = 240; u = np.linspace(0, 2 * pi, S, endpoint=False)      # u = 0 at his left side (+x), -pi/2 in front
def rad(z, n=9, reach=.255):
    r = np.empty(S)
    for i, a in enumerate(u): h = TB_.ray_cast(Vector((*AX, z)) + Vector((cos(a), sin(a), 0)) * reach, Vector((-cos(a), -sin(a), 0))); r[i] = reach - h[3] if h[0] else np.nan
    r = np.where(np.isnan(r), np.nanmean(r), r); F = np.fft.rfft(r); F[n:] = 0; return np.fft.irfft(F, S)
# ------------------------------------------------------------ trousers: thin leather, wrinkled only at knee, crotch and above the boots
KN, AN = J['lowerleg01.L'][0], J['foot.L'][0]
def tr(v, n):
    k = np.sign(v[:, 0]); x = np.abs(v[:, 0]); z = v[:, 2]; a = np.arctan2(v[:, 1] - KN[1], x - KN[0]); kn = np.exp(-((z - KN[2]) / .045) ** 2) * np.clip(np.sin(a), 0, 1); low = ss(.40, .29, z); cr = np.exp(-((z - .86) / .05) ** 2) * np.exp(-(x / .10) ** 2)
    return -.0015 + kn * .0016 * np.sin(z * 260 + 2 * np.cos(a)) + low * .0016 * np.sin(z * 190 + 1.6 * np.cos(a + .5 * k)) + cr * .0014 * np.sin(150 * (z + .5 * x)) + .0008 * noise(a * 2, z * 16, 3)
from_suit('Trousers', lambda c: .185 < c[2] < 1.085 and abs(c[0]) < .27, 'black', tr)
# ------------------------------------------------------------ vest: quilted leather from the belt up to the shoulders, armholes over the sleeves
ARM = J['upperarm01.L'][0]
def vkeep(c): return 1.05 < c[2] < NZ - .030 and (abs(c[0]) < .158 + .035 * float(ss(1.36, 1.46, c[2])) or c[2] < 1.315)
VT = lambda v: .0085 - .003 * np.clip((v[:, 2] - 1.40) / .1, 0, 1)
def vd(v, n):
    a = np.arctan2(v[:, 1], v[:, 0]); seam = np.exp(-(v[:, 0] / .0035) ** 2) * (v[:, 1] < 0); q = np.abs(np.sin(pi * (v[:, 2] - 1.05) / .0475)); return VT(v) + .0016 * noise(a * 3, v[:, 2] * 22, 8) + .0012 * q ** .5 - .004 * seam
from_suit('Vest', vkeep, 'jerkin', vd, 2, tv, tf)
from_suit('Under', lambda c: abs(c[0]) > .112 and 1.20 < c[2] < 1.505, 'green', lambda v, n: np.full(len(v), .0015), 1, tv, tf)      # the undershirt in the armholes: a lifted arm shows cloth, not a hole
# ------------------------------------------------------------ jerkin skirt with a slit in front, and the green skirt under it
BZ = 1.098; HB = .0215; HEM, HEM2 = .845, .775
rb, rh = rad(BZ), np.maximum.reduce([rad(z, 6) for z in (.98, .95, .92, .89)]); rl = np.maximum(rad(HEM, 5) * .5 + rh * .5, rh * .97)
def cone(z, a, ease, seed, amp):
    """Radius of a skirt at height z: from the waist over the hips into a slight flare with soft folds."""
    a = np.asarray(a) % (2 * pi); I = lambda r: np.interp(a, u, r, period=2 * pi); t = np.clip((BZ - z) / (BZ - .95), 0, 1); r = I(rb) * (1 - ss(0, 1, t)) + I(rh) * ss(0, 1, t); d = np.clip((.95 - z) / .11, 0, 2); f = np.clip((BZ - z) / .25, 0, 1.4) ** 1.4
    return r + ease + d * (.010 + .006 * np.sin(a) ** 2) + f * amp * (np.sin(7 * a + seed) + .6 * np.sin(11 * a - 1.7 * seed + 3 * z) + .5 * np.sin(4 * a + .6 * seed))
SL = lambda z: .004 + .024 * np.clip((BZ - z) / (BZ - HEM), 0, 1) ** 1.1      # half width of the slit
def skirt(p, q):
    """q: from his right edge of the slit round the back to the left edge; the rows run down outside, round the hem and up inside."""
    h = np.interp(p, [0, .86, .90, .94, 1], [0, .985, 1, .985, .60])[:, None]; ins = np.interp(p, [0, .86, .90, .94, 1], [0, 0, .0030, .0062, .0062])[:, None]; b0 = -pi / 2
    zz = BZ + .006 - (BZ + .006 - HEM) * h; r0 = .15; a0 = np.arcsin(np.clip(SL(zz) / r0, 0, .9)); a = b0 + a0 + (2 * pi - 2 * a0) * q[None]; wave = .006 * np.sin(3 * a + 1.1) + .004 * np.sin(8 * a); z = zz + wave * h ** 3; r = cone(z, a, .0115, .7, .0022) - ins; e = np.minimum(q, 1 - q)[None]; r = r - .0045 * ss(.006, 0, e) + .0025 * np.exp(-((e - .018) / .012) ** 2) * h
    return np.stack([AX[0] + np.cos(a) * r, AX[1] + np.sin(a) * r, z], -1)
eq = np.r_[0, .003, .010, .02]; part('Skirt', skirt, (np.r_[np.linspace(0, .86, 60), .88, .90, .92, .94, .97, 1], np.r_[eq, np.linspace(.03, .97, 220), 1 - eq[::-1]]), ([0, .30, .60, .90, 1], np.r_[0, .02, np.linspace(.075, .925, 20), .98, 1]), 'jerkin', close_u=False)
def tunic(p, q):
    h = np.interp(p, [0, .80, .84, .88, 1], [0, .99, 1, .99, .55])[:, None]; ins = np.interp(p, [0, .80, .84, .88, 1], [0, 0, .0012, .0026, .0026])[:, None]; a = 2 * pi * q[None] - pi / 2; z = BZ - .03 - (BZ - .03 - HEM2) * h + (.007 * np.sin(2 * a + .6) + .005 * np.sin(5 * a + 1) - .012 * np.exp(-((q[None] - .985) % 1 - .0) ** 2 / .0006)) * h ** 3
    r = cone(np.maximum(z, .78), a, .0025, 2.9, .0012 + .0030 * ss(HEM, HEM2, z)) - ins - .004 * np.exp(-(np.minimum(q, 1 - q)[None] / .010) ** 2) * h - .0045 * ss(HEM - .025, HEM + .015, z); return np.stack([AX[0] + np.cos(a) * r, AX[1] + np.sin(a) * r, z], -1)
part('Tunic', tunic, (np.r_[np.linspace(0, .80, 60), .82, .84, .86, .88, .94, 1], A_(240)), ([0, .40, .60, .84, 1], A_(24)), 'green')
for n in ('Skirt', 'Skirt_low', 'Tunic', 'Tunic_low'):     # outside rows look out
    o = bpy.data.objects[n]; me = o.data; q = np.array([p.center[:] for p in me.polygons]); k = np.array([p.normal[:] for p in me.polygons]); m = np.arange(len(q)) < len(q) * .35
    if (((q - [0, 0, 1.0]) * [1, 1, 0] * k).sum(1)[m]).sum() < 0: me.flip_normals()
# trim along slit, hem and front seam; studs in rows: relief for the bake
VB = BVHTree.FromObject(bpy.data.objects['Vest'], bpy.context.evaluated_depsgraph_get())
def ribbon3(name, c, nrm, hw, th_, m, S=7):
    c = np.asarray(c); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.asarray(nrm, float); n = n - T * (n * T).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(T, n); w = np.linspace(-1, 1, S); hh = np.array([-.3, .7, 1, 1, 1, .7, -.3]) * th_; v, f = grid(c[:, None] + b[:, None] * w[None, :, None] * hw + n[:, None] * hh[None, :, None], close_u=False); LAST.clear(); o = obj(name, v, f, m); outward([name], (0, 0, 1.1)); return o
zc = np.linspace(1.115, 1.40, 60)
for k in (1, -1):
    c = np.array([VB.ray_cast(Vector((k * .0085, -.5, z)), Vector((0, 1, 0)))[0][:] for z in zc]); ribbon3(f'Trim_vest{k}', c, np.tile([k * .1, -1, 0.], (60, 1)), .0038, .0010, 'trim')
    e = np.array([.0125 if k > 0 else 1 - .0125]); c = skirt(np.linspace(.03, .845, 50), e)[:, 0]; ribbon3(f'Trim_slit{k}', c, np.tile([k * .1, -1, 0.], (50, 1)), .0040, .0010, 'trim')
c = skirt(np.array([.842]), np.linspace(.0125, .9875, 260))[0]; ribbon3('Trim_hem', c, (c - [0, 0, 1]) * [1, 1, 0], .0040, .0010, 'trim')
st = []                                                    # large steel studs in straight rows and columns, 20 round the body, evenly spaced along the cloth of one middle row; one row runs close above the hem
def even(ring, first, n=20):                               # places of n columns along an open ring of points: `first` metres from both ends, the rest at equal distances
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]; return np.interp(np.linspace(first, s[-1] - first, n), s, np.linspace(0, 1, len(s)))
HP_ = lambda z: .86 * (BZ + .006 - z) / (BZ + .006 - HEM) / .985
QS = even(skirt(np.array([HP_(.935)]), np.linspace(0, 1, 400))[0], .034)
for z in (1.034, .985, .935, .884):
    for q in QS: p = HP_(z); g = skirt(np.array([p, p + .01]), np.array([q, q + .004])); x = g[0, 0]; n = np.cross(g[0, 1] - x, g[1, 0] - x); n *= np.sign(n @ (x * [1, 1, 0])); st.append((x, n))
def round_(z, a): return VB.ray_cast(Vector((AX[0], AX[1], z)), Vector((cos(a), sin(a), 0)), .3)
QV = even(np.array([round_(1.24, -pi / 2 + 2 * pi * k / 400)[0][:] for k in range(401)]), .0265)
for z in 1.169 + .0475 * np.arange(6):
    for q in QV:
        a = 2 * pi * q - pi / 2; h = round_(z, a)
        if h[0]: st.append((np.array(h[0]), np.array(h[1]) * np.sign(np.array(h[1]) @ np.array([cos(a), sin(a), 0]))))
def rim(name, c, n, r0, r1, S=20):                         # the dark ring round a stud: flat on the leather
    n = un(n); x = un(np.cross(n, (.3, .2, 1))); y = np.cross(n, x); a = np.linspace(0, 2 * pi, S, endpoint=False); v, f = grid(np.array([c + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, y) + n * h for r, h in ((r1, -.0004), (r1 * .97, .0005), (r0, .0005))])); LAST.clear(); return fix(obj(name, v, f, 'rim'))
for i, (x, n) in enumerate(st): dome(f'Stud.{i}', x, n, .0080, .0040, 'pale', 20); rim(f'Stud.r{i}', x, n, .0078, .0103)
# ------------------------------------------------------------ sleeves: full above the bracers, rooted deep in the armholes
for s, k in (('.L', 1), ('.R', -1)):
    a_, e, w = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; root = a_ + np.array([-k * .062, 0, .012]); c0 = spline([root, a_ * .6 + root * .4, a_ * .62 + e * .38, a_ * .25 + e * .75, e, e * .72 + w * .28, e * .35 + w * .65, w - (w - e) * .10], 90); T, N1, N2 = frames(c0, (0, -1, 0)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c0, axis=0), axis=1))]; L /= L[-1]; iE = np.linalg.norm(c0 - e, axis=1).argmin(); LE = L[iE]; tab = np.empty((90, 48)); an = np.linspace(0, 2 * pi, 48, endpoint=False)
    for i in range(90):
        for j, b in enumerate(an): d = Vector(N1[i] * cos(b) + N2[i] * sin(b)); h = BV.ray_cast(Vector(c0[i]), d, .11); tab[i, j] = h[3] if h[0] else np.nan
    for i in range(90): r = tab[i]; tab[i] = np.where(np.isnan(r) | (r > .085), np.nanmin(r) if np.isfinite(np.nanmin(r)) else .05, r)
    for _ in range(6): tab[1:-1] = (tab[:-2] + 2 * tab[1:-1] + tab[2:]) / 4; tab = (np.roll(tab, 1, 1) + 2 * tab + np.roll(tab, -1, 1)) / 4
    tab[:14] = np.minimum(tab[:14], np.linspace(.040, .056, 14)[:, None])
    def sleeve(p, q, c0=c0, N1=N1, N2=N2, tab=tab, L=L, LE=LE, k=k):
        a = 2 * pi * q; C, X, Y = (np.stack([np.interp(p, L, A[:, i]) for i in range(3)], -1) for A in (c0, N1, N2)); r = np.array([np.interp(a, an, [np.interp(t, L, tab[:, j]) for j in range(48)], period=2 * pi) for t in p]); P_, A = p[:, None], a[None]
        ease = np.interp(P_, [0, .15, .3, LE - .05, LE + .10, .80, .86, 1], [.0, .005, .010, .015, .021, .019, .006, .002]); f1 = np.exp(-((P_ - LE) / .13) ** 2); f2 = np.exp(-((P_ - .76) / .06) ** 2); f3 = np.exp(-((P_ - .30) / .16) ** 2)
        fold = f1 * (.0050 * np.sin(64 * P_ + 2.2 * np.cos(A - .4 * k) + .8 * np.sin(2 * A)) * (.6 + .4 * np.cos(A - 2.6))) + f2 * .0040 * np.sin(95 * P_ + 1.5 * np.sin(2 * A + k)) + f3 * .0042 * np.sin(3 * A + 9 * P_ + k) + .0018 * noise(np.broadcast_to(A * 2, (len(p), len(q))), np.broadcast_to(P_ * 22, (len(p), len(q))), 21 + k)
        sag = -.007 * np.exp(-((P_ - .70) / .12) ** 2); r = r + ease + fold * ss(.0, .12, P_) * ss(.90, .82, P_); return C[:, None] + (np.cos(a)[None] * r)[..., None] * X[:, None] + (np.sin(a)[None] * r)[..., None] * Y[:, None] + sag[..., None] * Z
    lp = np.array([0, .16, .30, LE - .12, LE - .045, LE + .035, LE + .13, .80, .90]); part('Sleeve' + s, sleeve, (R_(130), A_(72)), (lp, A_(9)), 'green', cap0=True)
    for nm in ('Sleeve' + s, 'Sleeve' + s + '_low'):
        me = bpy.data.objects[nm].data; q = np.array([p.center[:] for p in me.polygons]); nn = np.array([p.normal[:] for p in me.polygons]); i = np.array([np.linalg.norm(c0 - x, axis=1).argmin() for x in q])
        if ((q - c0[i]) * nn).sum() < 0: me.flip_normals()
    # bracers: stiff leather, a flared top edge, a steel splint outside, two straps
    d = un(w - e); X = un(np.array([k, 0, 0]) - d * (d[0] * k)); Y = np.cross(d, X); H0, H1 = -.128, -.012; bt = np.array([[(lambda h: h[3] if h[0] else .035)(BV.ray_cast(Vector(w + d * t), Vector(X * cos(b) + Y * sin(b)), .09)) for b in an] for t in np.linspace(H0, H1, 14)])
    F = np.fft.rfft(bt, axis=1); F[:, 4:] = 0; bt = np.fft.irfft(F, 48, axis=1); KP = np.array([0, .035, .10, .5, .90, .965, 1]); KT = np.array([H0 + .010, H0, H0 + .003, (H0 + H1) / 2, H1 - .003, H1, H1 - .010]); KO = np.array([.0045, .0095, .0105, .0062, .0072, .0068, .0015])
    def brac(p, q, d=d, X=X, Y=Y, w=w, bt=bt, k=k):
        t = np.interp(p, KP, KT); o_ = np.interp(p, KP, KO)[:, None]; a = 2 * pi * q; tt = np.linspace(H0, H1, 14); r = np.array([np.interp(a, an, [np.interp(x, tt, bt[:, j]) for j in range(48)], period=2 * pi) for x in t]); A = a[None]; r = r + o_ + .0008 * noise(np.broadcast_to(A * 3, r.shape), np.broadcast_to(p[:, None] * 12, r.shape), 5 + k); spl = ss(.50, .40, np.abs((A + pi) % (2 * pi) - pi)) * ss(.08, .13, p)[:, None] * ss(.93, .88, p)[:, None]; r = r + .0032 * spl; return w + t[:, None, None] * d + (np.cos(a)[None] * r)[..., None] * X + (np.sin(a)[None] * r)[..., None] * Y
    for o in part('Bracer' + s, brac, (np.r_[0, .01, .02, np.linspace(.035, .965, 70), .98, .99, 1], A_(96)), ([0, .035, .5, .965, 1], A_(10, .5)), 'leather'):
        me = o.data; q = np.array([p.center[:] for p in me.polygons]); nn = np.array([p.normal[:] for p in me.polygons]); r = (q - w) - np.outer((q - w) @ d, d); t = (q - w) @ d; m = (t > H0 + .02) & (t < H1 - .02)
        if (r * nn).sum(1)[m].sum() < 0: me.flip_normals()
        me.materials.append(mat('steel'))
        for p_ in me.polygons:
            x = np.array(p_.center) - w; aa = math.atan2(x @ Y, x @ X)
            if abs(aa) < .44 and H0 + .013 < x @ d < H1 - .013: p_.material_index = 1
    for z_ in (.20, .80):
        a = np.linspace(0, 1, 90, endpoint=False); c = brac(np.array([z_]), a)[0]; tube(f'BracerStrap{z_}' + s, c + un(X) * 0, .0036, 'dark', up=d, S=8, closed=True)
# ------------------------------------------------------------ belt and buckle
base = np.maximum.reduce([rad(z) for z in (BZ - .018, BZ, BZ + .018)]) + .0125; AXB = (*AX, BZ)
BP = np.array([(-1, -.006), (-1, .0032), (-.86, .0046), (0, .0050), (.86, .0046), (1, .0032), (1, -.006)]); BU = R_(7)
def belt(p, q):
    h, o_ = (np.interp(p, BU, BP[:, i])[:, None] for i in (0, 1)); a = 2 * pi * q[None]; r = np.interp(a % (2 * pi), u, base, period=2 * pi) + o_ + .0008 * np.sin(3 * a + 1); z = BZ + h * HB + .003 * np.sin(2 * a + .7) - .005 * np.cos(a); return np.stack([AX[0] + np.cos(a) * r, AX[1] + np.sin(a) * r, np.broadcast_to(z, r.shape)], -1)
part('Belt', belt, (R_(43), A_(240)), (BU[[0, 1, 5, 6]], A_(24)), 'belt'); outward(['Belt', 'Belt_low'], AXB)
def on_belt(a, z=BZ, off=.006): a = a % (2 * pi); r = np.interp(a, u, base, period=2 * pi) + off; n = np.array([cos(a), sin(a), 0]); return np.array([*AX, z]) + n * r, n, np.array([-sin(a), cos(a), 0])
c, n, t = on_belt(-pi / 2, BZ, .0065)
def ring(p, q):
    a, b = 2 * pi * p[:, None], 2 * pi * q[None]; sg = lambda v, e: np.sign(v) * np.abs(v) ** e; cx, cz = sg(np.cos(a), .35), sg(np.sin(a), .35); ce = c + (cx * .0235)[..., None] * t + (cz * .0215)[..., None] * Z; ra = un(np.array([1., 0, 0])); ra = np.cos(a)[..., None] * t + np.sin(a)[..., None] * Z; return ce + (np.cos(b) * .0042)[..., None] * ra + (np.sin(b) * .0036 + .001)[..., None] * n
part('Buckle', ring, (A_(80), A_(12)), (A_(8, .5), A_(3)), 'pale', close_v=True)
def tongue(p, q): a = 2 * pi * q[None]; x = (.024 - .046 * p)[:, None]; w = np.interp(p, [0, .06, .9, 1], [.0015, .0030, .0026, .001])[:, None]; return c + x[..., None] * t + (np.cos(a) * w)[..., None] * Z + (np.sin(a) * w * .8 + .0048)[..., None] * n
part('Tongue', tongue, (R_(24), A_(10)), (R_(2), A_(3)), 'pale', cap0=True, cap1=True)
# ------------------------------------------------------------ dagger in its sheath at his left front
def lathe(name, O, D, X, Y, prof, hi, lo, m, ex=1.0, mats=None):
    """prof: rows (t, half width, half depth) along D."""
    pr = np.array(prof, float); pu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; pu /= pu[-1]
    def surf(p, q): t, a_, b_ = (np.interp(p, pu, pr[:, i])[:, None] for i in range(3)); a = 2 * pi * q[None]; sg = lambda v: np.sign(v) * np.abs(v) ** ex; return O + t[..., None] * D + (sg(np.cos(a)) * a_)[..., None] * X + (sg(np.sin(a)) * b_)[..., None] * Y
    return part(name, surf, (np.unique(np.r_[R_(hi[0]), pu]), A_(hi[1])), (pu[list(lo[0])], A_(lo[1], .5)), m, cap0=True, cap1=True, mats=(lambda x: mats(np.interp(x, pu, pr[:, 0]))) if mats else None)
aS = -pi / 2 + .60; c, n, t = on_belt(aS, BZ, .0145); D = un(-Z + t * .10 + n * .10); Xs = un(t - D * (t @ D)); Ys = np.cross(D, Xs); Ys *= np.sign(Ys @ n)
lathe('Sheath', c, D, Xs, Ys, [(-.022, .0120, .0068), (-.021, .0150, .0092), (-.004, .0150, .0092), (-.003, .0135, .0080), (.092, .0100, .0066), (.093, .0118, .0080), (.112, .0100, .0072), (.124, .0040, .0036), (.127, .0008, .0008)], (60, 28), ((0, 1, 4, 6, 8), 6), 'belt', .8, lambda x: 'pale' if x < -.0035 or x > .0925 else 'belt')
lathe('Hilt', c, -D, Xs, Ys, [(.020, .0050, .0045), (.024, .0062, .0052), (.040, .0075, .0062), (.060, .0060, .0052), (.063, .0085, .0080), (.070, .0100, .0092), (.077, .0070, .0065), (.080, .0010, .0010)], (40, 16), ((0, 2, 3, 5, 7), 6), 'dark', 1., lambda x: 'dark' if x < .0605 else 'steel')
lathe('Guard', c - D * .024 - Xs * .027, Xs, D, Ys, [(0, .0015, .0015), (.003, .0056, .0056), (.010, .0040, .0045), (.022, .0050, .0055), (.027, .0075, .0085), (.032, .0050, .0055), (.044, .0040, .0045), (.051, .0056, .0056), (.054, .0015, .0015)], (50, 14), ((0, 1, 4, 7, 8), 5), 'steel'); dome('Gem', c - D * .024 + Ys * .0062, Ys, .0060, .0052, 'gem', 16)
# the loop of the belt round the sheath
def loop(p, q): h = (p[:, None] * 2 - 1) * .0105; a = pi * q[None]; return c + Ys * .0012 + D * .010 + h[..., None] * D + (np.cos(a) * .0178)[..., None] * Xs + (np.sin(a) * .0112)[..., None] * Ys
part('SheathLoop', loop, (R_(20), R_(40)), (R_(2), R_(5)), 'leather', close_u=False); outward(['SheathLoop', 'SheathLoop_low'], c - Ys * .05)
# ------------------------------------------------------------ box pouch at his right hip, its strap over the left shoulder
def rbox(name, c, ax, half, m, bev=.25, hi=(26, 48), flap=None, belly=.06):
    """Rounded box: ax = (right, out, up). p runs from the bottom to the top; q round a rounded rectangle."""
    c = np.asarray(c, float); ax = np.asarray(ax); hx, hy, hz = half; bx = bev * min(hx, hy)
    def sec(q): x = np.array([-hx + bx, hx - bx, hx, hx, hx - bx, -hx + bx, -hx, -hx, -hx + bx]); y = np.array([-hy, -hy, -hy + bx, hy - bx, hy, hy, hy - bx, -hy + bx, -hy]); s_ = np.arange(9) / 8; return np.interp(q, s_, x), np.interp(q, s_, y)
    def surf(p, q):
        h = np.interp(p, [0, .001, .12, .5, .88, .999, 1], [-1, -1, -.90, 0, .90, 1, 1])[:, None]; sc_ = (.84 + (.16 + belly) * np.clip(1 - np.abs(h[:, 0]) ** 7, 0, 1) ** .5 * (1 - .25 * h[:, 0] ** 2 * belly / .06))[:, None]; x, y = sec(q); f = 0
        if flap: edge = flap[0] + .16 * np.abs(x[None] / hx) ** 2; f = flap[1] * ss(edge - .015, edge + .015, h) * (y[None] > 0)
        return c + (x[None] * sc_)[..., None] * ax[0] + (y[None] * sc_ + f)[..., None] * ax[1] + np.broadcast_to(h * hz, (len(p), len(q)))[..., None] * ax[2]
    part(name, surf, (np.r_[.001, np.linspace(.04, .96, hi[0]), .999], A_(hi[1])), ([.001, .12, .88, .999], np.arange(8) / 8), m, cap0=True, cap1=True)
aP = -pi / 2 - .66; zP = 1.0; dP = np.array([cos(aP), sin(aP), 0]); cP = np.array([*AX, 0]) + dP * (float(cone(np.array([.94]), np.array([aP]), .0115, .7, .0022)[0]) + .024) + Z * zP; tP = np.array([-sin(aP), cos(aP), 0]); uP = un(Z - dP * .10 + tP * .10); xP = un(np.cross(dP, uP)); nP = np.cross(uP, xP); POUCH = (.056, .0205, .066)
rbox('Pouch', cP, (xP, nP, uP), POUCH, 'pouch', bev=.45, flap=(-.10, .0030), belly=.05, hi=(60, 96))
rbox('PouchTongue', cP + nP * .0225 - uP * .014, (xP, nP, uP), (.0085, .0042, .024), 'leather', bev=.6)
# strap: a loop in a plane through the pouch's top and the left side of the neck, lying on vest and belt
CT = BVHTree.FromPolygons(*(lambda V, F: (V, F))(*[sum((g for g in q), []) for q in zip(*[(([v.co[:] for v in bpy.data.objects[n].data.vertices]), [[i + k for i in p.vertices] for p in bpy.data.objects[n].data.polygons]) for n, k in (('Vest', 0), ('Belt', len(bpy.data.objects['Vest'].data.vertices)))])]))
SH, HP = np.array([.118, .006, NZ - .02]), cP + uP * .058 - nP * .012; mid = (SH + HP) / 2 + [0, .020, 0]; along = un(SH - HP); fwd = np.array([0, -1., 0]); fwd = un(fwd - along * (fwd @ along)); BN = np.cross(along, fwd); M = 200; th = np.linspace(0, 2 * pi, M, endpoint=False); rr = np.full(M, np.nan)
for i, a in enumerate(th):
    dr = Vector(along * cos(a) + fwd * sin(a)); hits = [h[3] for h in (CT.ray_cast(Vector(mid + BN * o_), dr, .5) for o_ in (-.012, 0, .012)) if h[0]]; rr[i] = max(hits) if hits else np.nan
print('strap rays without cloth', int(np.isnan(rr).sum())); rr = np.where(np.isnan(rr), np.interp(th, th[~np.isnan(rr)], rr[~np.isnan(rr)], period=2 * pi), rr); top = lambda x: (x - mid)
r0 = rr.copy()
for _ in range(60): rr = np.maximum(rr * .5 + (np.roll(rr, 1) + np.roll(rr, -1)) * .25, r0 - .003)
F = np.fft.rfft(rr); F[22:] = 0; rr = np.fft.irfft(F, M) + .002; gp = np.exp(-((((th - pi) + pi) % (2 * pi) - pi) / .30) ** 2); rp = np.linalg.norm(HP - mid); rr = rr * (1 - gp) + np.maximum(rr, rp) * gp
SPS = np.array([(-1, -.002), (-1, .0022), (-.8, .0032), (0, .0035), (.8, .0032), (1, .0022), (1, -.002)]); HW = .0125
def strap(p, q):
    a = 2 * pi * p; r = lambda x: np.interp(x % (2 * pi), th, rr, period=2 * pi); C = lambda x: mid + (np.cos(x) * r(x))[:, None] * along + (np.sin(x) * r(x))[:, None] * fwd; T = C(a + .02) - C(a - .02); T /= np.linalg.norm(T, axis=1)[:, None]; c_ = C(a); N = np.array([np.array(CT.find_nearest(Vector(x))[1]) for x in C(th)]); o_ = C(th) - mid; N *= np.sign((N * o_).sum(1))[:, None]
    for _ in range(8): N = np.roll(N, 1, 0) + 2 * N + np.roll(N, -1, 0); N /= np.linalg.norm(N, axis=1)[:, None]
    n = np.stack([np.interp(a, th, N[:, i], period=2 * pi) for i in range(3)], -1); n -= T * (n * T).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(T, n); w, h = (np.interp(q, BU, SPS[:, i])[None, :, None] for i in (0, 1)); return c_[:, None] + b[:, None] * w * HW + n[:, None] * h
part('Strap', strap, (A_(300), R_(19)), (A_(26), BU[[0, 1, 5, 6]]), 'leather', close_u=False, close_v=True); outward(['Strap', 'Strap_low'], mid)
# ------------------------------------------------------------ ankle boots of soft leather with a broad turned top and a row of studs
def boot(s, k):
    kn, an_ = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * pi, S, endpoint=False); yaw = math.atan2(k * .30, 1.0); T_ = .262; fw = np.array([sin(yaw), -cos(yaw), 0.]); sd = np.array([cos(yaw), sin(yaw), 0.]); rows = []; CZ = []
    def ctr(z): c = kn + (an_ - kn) * min(1, (kn[2] - z) / (kn[2] - an_[2])) + [0, .010, 0]; c[2] = z; return c
    for z in np.linspace(T_, .085, 50):
        w = float(np.interp(z, [.085, .115, .15, .20, .27], [.0390, .0430, .0440, .0470, .0500])); dp = w * float(np.interp(z, [.085, .115, .2, .30], [1.0, 1.10, 1.12, 1.08])); sl_ = ss(.235, .19, z) * ss(.10, .125, z); ph = 2 * pi * (z - .1) / .034
        f = sl_ * (.0042 * np.sin(ph + 1.3 * np.cos(u - .8 * k) + .7 * np.sin(2 * u + 1)) + .0024 * np.sin(ph * 1.63 + 2 * np.cos(u) + k)) + .0010 * noise(u, np.full(S, z * 60), 4 + k, 5, 1, 3); rows.append(np.stack([np.cos(u) * (w + f), np.sin(u) * (dp + f)], 1)); CZ.append(ctr(z))
    Q = np.array(rows); CZ = np.array(CZ); D_ = Q / np.linalg.norm(Q, axis=2)[..., None]; R_b = np.zeros(Q.shape[:2])
    for i in range(50):
        for j in range(S): h = SB.ray_cast(Vector(CZ[i]), Vector(sd * D_[i, j, 0] + fw * D_[i, j, 1]), .12); R_b[i, j] = h[3] if h[0] and CZ[i][2] > .13 else 0
    R1 = np.maximum(np.linalg.norm(Q, axis=2), R_b + .004); v, f = grid((CZ[:, None] + (D_ * R1[..., None])[..., :1] * sd + (D_ * R1[..., None])[..., 1:] * fw)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot')); L = .205; heel = -.076; secs = []
    for x in np.linspace(0, 1, 50):                        # the foot: a round, slightly pointed toe
        y = heel + (L - heel + .012) * x; hw = np.interp(x, [0, .03, .12, .30, .48, .66, .80, .90, .965, 1], [.016, .031, .040, .041, .043, .0500, .0480, .0390, .0240, .005]); top = np.interp(x, [0, .03, .10, .25, .38, .50, .62, .76, .88, .96, 1], [.070, .118, .142, .146, .124, .100, .086, .074, .060, .046, .034]); bot = .018
        a = np.linspace(0, 2 * pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = np.sign(ca) * np.abs(ca) ** .78 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h; cr = .0024 * np.exp(-((x - .54) / .09) ** 2) * np.sin((x - .5) * 135) * np.clip(sa, 0, 1); secs.append(np.array([an_[0], an_[1], 0]) + np.outer(px - .008 * sin(pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot')); LAST.clear(); bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .003; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 6; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    out = [(heel - .004 + (L - heel + .019) * x, np.interp(x, [0, .02, .10, .30, .48, .66, .80, .90, .965, 1], [.015, .030, .041, .041, .044, .0525, .0510, .0425, .0275, .007]), -.008 * sin(pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, lo, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an_[0], an_[1], 0]) + a * sd + b * fw for a, b in loop])
        for tag, lq, zs in (('', lp, (z0, z0 + .002, z1 - .002, z1)), ('_low', lp[np.unique(np.r_[np.linspace(0, len(r) - 1, lo), len(r) + np.linspace(0, len(r) - 1, lo)].round().astype(int))], (z0, z1))):
            rows = np.array([np.c_[lq[:, :2], np.full(len(lq), z)] for z in zs]); n_ = len(lq); v = rows.reshape(-1, 3); f = [(i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j) for i in range(len(zs) - 1) for j in range(n_)] + [tuple(range(n_))[::-1], tuple((len(zs) - 1) * n_ + j for j in range(n_))]; fix(obj(name + nm + tag, v, f, 'sole'))
    slab('_sole', .006, .021, lambda x: True, 7); slab('_heel', 0, .008, lambda x: x < .30, 3, .002)
    KP = np.array([0, .10, .16, .22, .55, .88, .94, 1]); KZ = np.array([.236, .264, .269, .265, .232, .199, .197, .204]); KO = np.array([-.002, .0015, .0060, .0105, .0115, .0125, .0090, .0030])
    def cuff(p, q):
        z = np.interp(p, KP, KZ)[:, None]; a = 2 * pi * q[None]; o_ = np.interp(p, KP, KO)[:, None]; r = np.array([[np.interp(b % (2 * pi), u, [np.interp(zz_, CZ[::-1, 2], R1[::-1, j]) for j in range(0, S, 1)], period=2 * pi) for b in a[0]] for zz_ in np.clip(z[:, 0], .10, .26)]); wv = np.interp(p, [0, .2, .9, 1], [0, .4, 1, 1])[:, None]; r = r + o_ + wv * (.0022 * np.sin(2 * a + k) + .0014 * np.sin(5 * a + 2 * k)); z = z + wv * (.0045 * np.sin(a + 1.2 * k) + .0022 * np.sin(4 * a + k)); C = np.array([ctr(x) for x in np.interp(p, KP, KZ)]); C[:, 2] = 0
        return C[:, None] + (np.cos(a) * r)[..., None] * sd + (np.sin(a) * r)[..., None] * fw + z[..., None] * Z
    for o2 in part('BootCuff' + s, cuff, (np.unique(np.r_[R_(50), KP]), A_(96)), (KP[[0, 2, 3, 5, 7]], A_(12)), 'boot'):
        me = o2.data; q = np.array([p.center[:] for p in me.polygons]); nn = np.array([p.normal[:] for p in me.polygons]); m = np.abs(q[:, 2] - .232) < .02; ce = ctr(.232)
        if (((q - ce) * [1, 1, 0] * nn).sum(1)[m]).sum() < 0: me.flip_normals()
    for j in range(13): g = cuff(np.array([.80, .82]), np.array([(j + .3) / 13, (j + .3) / 13 + .004])); x = g[0, 0]; nn = np.cross(g[0, 1] - x, g[1, 0] - x); nn *= np.sign(nn @ ((x - ctr(.21)) * [1, 1, 0])); dome(f'BootStud{s}.{j}', x, nn, .0042, .0030, 'gold')
    LAST.clear()
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
bpy.data.objects.remove(body); print('PARTS', {o.name[:-4]: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.name.endswith('_low')}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
