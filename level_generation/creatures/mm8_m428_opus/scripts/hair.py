"""Step 1f: white hair: four closed sheets (fringe, two front locks, the long back) that share one surface at the crown, so there is
no seam there, and part lower down. Relief and pointed ends come from a table of locks. Also skin, eyeballs. Writes work/hair.blend."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read()); exec(open(__file__.replace('hair.py', 'trunk.py')).read())
T = json.loads((P / 'scripts/tune.json').read_text())['hair']; rng = np.random.default_rng(5)
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ = eL[2]; co = np.array([v.co[:] for v in body.data.vertices]); hd = co[co[:, 2] > EZ - .02]; crown = hd[:, 2].max(); sk = hd[np.abs(hd[:, 0]) < .06]; C = np.array([0, (sk[:, 1].min() + sk[:, 1].max()) / 2 + .004, EZ + .024]); print('EZ', EZ.round(3), 'crown', crown.round(3), 'C', C.round(3))
def skull(d): h = BV.ray_cast(Vector(C), Vector(d), .3); return h[3] if h[0] else .1            # from inside, so the ears do not count
NA, NE = 180, 90; az_ = np.linspace(-math.pi, math.pi, NA, endpoint=False); el_ = np.linspace(-.9, math.pi / 2, NE)
RS = np.array([[skull((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in az_] for e in el_]); RS = np.minimum(RS, .135); RS = gaussian_filter1d(gaussian_filter1d(RS, 2, axis=0), 3, axis=1, mode='wrap')
def rs(a, e):
    fa = (a + math.pi) / (2 * math.pi) * NA; i = int(math.floor(fa)); w = fa - i; fe = np.clip((e + .9) / (math.pi / 2 + .9) * (NE - 1), 0, NE - 1.001); k = int(fe); v = fe - k; g = lambda k_: RS[k_, i % NA] * (1 - w) + RS[k_, (i + 1) % NA] * w; return g(k) * (1 - v) + g(k + 1) * v
def at_head(a, e, off): d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); return C + d * (rs(a, e) + off)
D2 = math.radians; E1 = D2(89.2)
def vol(a, e): return T['vol'] * (.75 + .25 * abs(math.sin(a))) + .004 * float(ss(.3, 1.2, e)) + .004 * float(ss(D2(100), D2(180), abs(a))) + .007 * float(ss(.75, 1.45, e))
def surf(x, z, front):                                     # body or dress surface below: front or back
    q = np.linspace(0, 0, 1); h = BV.ray_cast(Vector((x, -.6 if front else .6, z)), Vector((0, 1 if front else -1, 0)), 1.2); y = h[0][1] if h[0] else (-.05 if front else .05); return y
XG, ZG = np.arange(0, .20, .01), np.arange(1.08, 1.60, .01); YG = np.array([[max(surf(x * q, z, False) for q in (1, -1)) for x in XG] for z in ZG]); YG = np.maximum(gaussian_filter1d(gaussian_filter1d(YG, 2, axis=0), 2, axis=1), YG - .006) + .016
def backy(x, z):                                           # smoothed back outline, with the dress
    a, b = np.clip(abs(x) / .01, 0, len(XG) - 1.01), np.clip((z - ZG[0]) / .01, 0, len(ZG) - 1.01); i, k = int(a), int(b); u, w = a - i, b - k; return (YG[k, i] * (1 - u) + YG[k, i + 1] * u) * (1 - w) + (YG[k + 1, i] * (1 - u) + YG[k + 1, i + 1] * u) * w
N = 120
def resample(p, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, p[:, c]) for c in range(3)], 1)
def strand(a, kind, L):
    """Middle line of the hair at angle a (0 = front, + her left) from the crown to its end; L = how low it reaches (z)."""
    p = []; k = 1 if a > 0 else -1; A = abs(a)
    if kind == 'fringe':
        e1 = math.atan2(EZ + T['fringe_z'] - C[2], .105); es = np.linspace(E1, e1 - .10, 60); p = [at_head(a * (1 + .07 * ss(.8, .3, e)), e, vol(a, e) + T['fringe_out'] * float(ss(.75, .2, e))) for e in es]; p = np.array(p); z0 = L; p = p[p[:, 2] > z0 - 1e-4]
        return resample(p, N)
    if kind == 'lock':                                     # over the temple, past the cheek, down onto the collarbone
        es = np.linspace(E1, .02, 50); u = (A - D2(T['split'][0])) / (D2(T['split'][1]) - D2(T['split'][0])); p = [at_head(k * (A + .02 * float(ss(.9, .1, e)) * (1 - u)), e, vol(a, e) + .003 * float(ss(.8, .1, e))) for e in es]; q0 = p[-1]
        for t in np.linspace(0, 1, 60)[1:]:
            z = q0[2] + (L - q0[2]) * t; x = k * np.interp(t, [0, .25, .55, 1], [abs(q0[0]) + .001, np.interp(u, [0, 1], [.070, .094]), np.interp(u, [0, 1], [.072, .104]), np.interp(u, [0, 1], [.066, .100])]); y = np.interp(t, [0, .3, 1], [q0[1], q0[1] + .004 - .010 * (1 - u), q0[1] - .006 + .010 * u]); yf = surf(x, z, True) - .011 if z < 1.50 else 9; p.append(np.array([x, min(y, yf), z]))
        p = np.array(p)
    else:                                                  # back: starts under the side lock, sweeps behind the ear and falls
        b0 = D2(T['back_a']); edge = float(ss(b0 + D2(26), b0, A)); es = np.linspace(E1, -.12, 60); p = []
        for e in es: aa = A + (math.pi - (math.pi - D2(T['behind'])) * (math.pi - A) / (math.pi - b0) - A) * float(ss(D2(T['ear_top'] + 56), D2(T['ear_top'] - 6), e)); p.append(at_head(k * aa, e, vol(a, e) * (1 - T['sink'] * edge)))
        q0 = p[-1]; u = (math.pi - A) / (math.pi - b0); tt = np.linspace(0, 1, 70)[1:]; z = q0[2] + (L - q0[2]) * tt; tz = (q0[2] - z) / (q0[2] - T['back_z']); h_ = ss(0, .6, tz); x = q0[0] * (1 - h_) + k * u * T['width'] * h_; x = x * (1 - T['taper'] * ss(.30, 1, tz))      # u: 0 in the middle of the back, 1 at the ear
        yb = np.array([backy(a_, b_) for a_, b_ in zip(x, z)]) - .004 * edge; y0 = q0[1] + .010 * tz; g_ = ss(1.56, 1.47, z); y = np.maximum(y0, y0 * (1 - g_) + yb * g_); y = np.maximum(gaussian_filter1d(y, 4, mode='nearest'), np.where(z < 1.47, yb - .003, -9)); y = gaussian_filter1d(y, 2.5, mode='nearest'); p = np.array(p + list(np.c_[x, y, z]))
    for c in (0, 1): p[8:, c] = gaussian_filter1d(p[:, c], T['relax'] * (2.5 if kind == 'back' and c == 0 else 1), mode='nearest')[8:]
    if kind == 'back':                                     # rows at one height for all locks down to the shoulders, then on to each lock's own end
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; i = np.nonzero(p[:, 2] < 1.46)[0]; i = i[0] if len(i) else len(p) - 1; h = d[i - 1] + (d[i] - d[i - 1]) * (p[i - 1, 2] - 1.46) / max(p[i - 1, 2] - p[i, 2], 1e-6); q = np.linspace(0, 1, N); q = np.where(q < .7, q / .7 * h, h + (q - .7) / .3 * (d[-1] - h)); return np.stack([np.interp(q, d, p[:, c]) for c in range(3)], 1)
    return resample(p, N)
def locked(a, L, cuts):
    """A side lock draws together towards its end."""
    g = strand(a, 'lock', L); c = (cuts[0] + cuts[-1]) / 2; m = strand(c, 'lock', L); k = np.linspace(0, 1, N); w = T['draw'] * ss(.25, 1, k); return g + (m - g) * w[:, None] * [.45, 1, 0]
def sheet(name, a0, a1, kind, cuts, lens, nj=None, sk=None, nb=None, lift=None):
    """cuts: lock borders in degrees; lens: how low each lock reaches. Per lock 14 columns; a closed loop of outer and inner side."""
    M = 14; cols, wt, idx = [], [], []; cuts = np.radians(cuts); t = np.linspace(0, 1, N)
    guides = {}
    def mid(a, L):
        return locked(a, L, cuts) if kind == 'lock' else strand(a, kind, L)
    ends = [lens[0] + T['notch'][kind], *(max(lens[i], lens[i + 1]) + T['notch'][kind] * (nj[i] + nj[i + 1] if nj is not None else 2) / 2 for i in range(len(lens) - 1)), lens[-1] + T['notch'][kind]]; ends = ends if nb is None else [max(lens[max(i - 1, 0)], lens[min(i, len(lens) - 1)]) + x for i, x in enumerate(nb)]; outer = np.zeros((N, 0, 3)); prof = []; thk = []      # neighbours share the strand between them: one closed sheet above the notch
    for j in range(len(cuts) - 1):
        ac = (cuts[j] + cuts[j + 1]) / 2; s_ = sk[j] if sk is not None else 0.; n_ = nj[j] if nj is not None else 1.; gc = mid(ac + s_ * (cuts[j + 1] - cuts[j]) / 2, lens[j])
        for m in range(M):
            v = m / (M - 1) * 2 - 1; a = ac + (cuts[j + 1] - cuts[j]) / 2 * v; L = lens[j] + (ends[j + (v > s_)] - lens[j]) * (abs(v - s_) / (1 + (-s_ if v > s_ else s_))) ** T.get('blunt', {}).get(kind, 1.5); g = mid(a, L); e_ = ends[j + (v > s_)]; w = ss(0, 1, (e_ - g[:, 2]) / max(e_ - lens[j], 1e-3))[:, None] * .9; g = g * (1 - w) + (gc + (g - gc) * [T['tip'][kind][j] if isinstance(T['tip'][kind], list) else T['tip'][kind], 1, 1]) * w; outer = np.concatenate([outer, g[:, None]], 1); prof.append((1 - v * v) ** .5 if abs(v) < 1 else 0.0); thk.append(v)
    S = outer.shape[1]; prof = np.array(prof)
    du = np.gradient(outer, axis=1); dt = np.gradient(outer, axis=0); n = np.cross(du, dt); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; ref = outer - C; ref[..., 2] = np.where(outer[..., 2] < C[2], 0, ref[..., 2]); n *= np.sign((n * ref).sum(2))[..., None]
    n = gaussian_filter1d(gaussian_filter1d(n, 2.0, axis=0), 3.0, axis=1); n /= np.linalg.norm(n, axis=2)[..., None]
    grow = np.interp(t, [0, .12, .4, 1], [.05, .35, .8, 1.0])[:, None]; u = np.arange(S)[None] / M; tt = t[:, None]
    rel = T['relief'][kind] * grow * (prof[None] - .5) + .0011 * grow * np.sin(u * 2 * math.pi * 2.0 + 2.2 * np.sin(5 * tt + u * 1.7) + 1) ; fine = .00045 * np.sin(u * 2 * math.pi * 5 + 3 * np.sin(4 * tt + u) + 6 * tt) * ss(0, .1, tt)
    if lift is not None: rel = rel + np.repeat(np.array(lift), M)[None] * grow * ss(.12, .5, tt) + .0016 * np.array(prof)[None] * grow      # masses lie over each other like shingles
    calm_ = np.maximum(ss(1.6, .3, np.arange(S) / M), ss(1.6, .3, (S - 1 - np.arange(S)) / M))[None]      # the lock at the ear is smooth
    end = (.3 + .7 * np.sqrt(np.clip(1 - ((t - .80) / .20).clip(0) ** 2.2, 0, 1)))[:, None]; border = np.ones(S)
    e = np.minimum(np.arange(S), S - 1 - np.arange(S)) / M; border = np.sqrt(np.clip(1 - (1 - np.clip(e / .55, 0, 1)) ** 2, 0, 1)); border = np.maximum(border, .6) if kind == 'back' else border; up = ss(.30, .55, t)[:, None]; bo = 1 - (1 - border[None]) * up      # full thickness at the crown, rounded edges where the sheets have parted
    th = T['thick'][kind] * end * bo * ((.45 + .85 * np.sin(np.linspace(0, 1, S) * math.pi) ** .8)[None] if kind == 'lock' else 1); O = outer + n * (rel * end + fine + th * .5)[..., None]; I = outer - n * (th * .5 + (.003 * up * bo if kind == 'back' else 0))[..., None]; O = np.where(kind == 'back', O - n * (rel * .7 * calm_)[..., None], O)
    top_ = C + np.array([0, 0, rs(0., math.pi / 2 - .02) + vol(0, 1.5) + .010]); O[0] = top_; I[0] = top_ - [0, 0, .012]; rows = np.concatenate([O, I[:, ::-1]], 1); v, f = grid(rows); R_ = N - 1; W2 = rows.shape[1]; f = list(f) + [(R_ * W2 + i, R_ * W2 + i + 1, R_ * W2 + W2 - 2 - i, R_ * W2 + W2 - 1 - i) for i in range(S - 1)]; o = fix(obj(name, v, f, 'hair')); q_ = o.data.polygons; w_ = [p for p in q_ if len(p.vertices) == 4 and all(i % W2 < S for i in p.vertices) and max(p.vertices) < R_ * W2]
    if sum(Vector(n[p.vertices[0] // W2, p.vertices[0] % W2]).dot(p.normal) * p.area for p in w_) < 0: o.data.flip_normals(); print('turned out', name)      # an open sheet: recalculated normals may face in
    o['cols'] = [M, len(cuts) - 1]; o['tips'] = [int(round((s_ + 1) / 2 * (M - 1))) for s_ in (sk if sk is not None else [0] * (len(cuts) - 1))]; print(name, rows.shape, 'z', rows[..., 2].min().round(3)); return o
s0, s1 = T['split']; r = lambda n, a: rng.uniform(-a, a, n)
fz = EZ + T['fringe_z']; fw = np.array(T['fringe_w']); c = -s0 + 2 * s0 * np.r_[0, np.cumsum(fw)] / fw.sum(); m_ = (c[1:] + c[:-1]) / 2 / s0; o_ = sheet('Hair_fringe', -s0, s0, 'fringe', c, fz + np.array(T['fringe_l']) + .012 * np.abs(m_) ** 3, None, T['fringe_s'], T['fringe_b'], T['fringe_h']); o_['cpl'] = T['fringe_c']      # four overlapping masses, each ending in one to three points; the parting between the second and the third shows her left eyebrow
for s, k in (('.L', 1), ('.R', -1)):
    n = T['n']['lock']; c = np.linspace(s0, s1, n + 1) + np.r_[0, r(n - 1, 1.5), 0]; l = T['lock_z'] + r(n, .006) + np.array(T['lock_l']); sheet('Hair_lock' + s, 0, 0, 'lock', c if k > 0 else -c[::-1], l if k > 0 else l[::-1])
bw_ = np.array(T['back_w']); c = T['back_a'] + (360 - 2 * T['back_a']) * np.r_[0, np.cumsum(bw_)] / bw_.sum()      # five locks, each ending in two or three points of different length; the outer edge is one line
strand0 = strand
def strand(a, kind, L):                                    # the back runs from 78 over 180 to 282 degrees
    return strand0(a if a <= math.pi else a - 2 * math.pi, kind, L)
sheet('Hair_back', 0, 0, 'back', c, np.array(T['back_l']), None, T['back_s'], T['back_b'])
# ---- skin: head, neck, shoulders; hands with forearms; eyeballs
RAD = {}
def cutout(name, keep, lev):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = lev; bpy.ops.object.modifier_apply(modifier='s')
    if name == 'Skin':                                     # lid crease, cheeks; colours for the clay pictures
        sculpt(o, eye, TB); d_ = o.copy(); d_.data = o.data.copy(); sc.collection.objects.link(d_); EB = eyeballs(d_, eye, TB); tint(d_, EB, eye, P / 'work/face_tint.png'); RAD['r'] = {s: float(np.linalg.norm(np.array(EB[s].data.vertices[0].co) - eye[s])) for s in 'LR'}; (P / 'work/eyes.json').write_text(json.dumps({s: list(map(float, eye[s])) for s in 'LR'}))
        for x in (d_, *EB.values()): bpy.data.objects.remove(x)
        bpy.context.view_layer.objects.active = o
    o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
from mathutils.kdtree import KDTree
exec((P / 'scripts/face_sculpt.py').read_text()); eye = {'L': eL, 'R': eR}; TB = json.loads((P / 'scripts/tune.json').read_text())['body']
cutout('Skin', lambda c: c.z > (1.345 if abs(c.x) < .100 and c.y < -.02 else 1.255) and abs(c.x) < .215, 2)
for s, k in (('.L', 1), ('.R', -1)):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = Vector((w - e) / np.linalg.norm(w - e)); ev = Vector(e); cutout('Hand' + s, lambda c, k=k, d=d, ev=ev: c.x * k > .27 and (c - ev).dot(d) > .035, 2)
for s, e in (('.L', eL), ('.R', eR)):
    r_ = RAD['r'][s[1]]; th = np.linspace(0, math.pi, 25); a = np.linspace(0, 2 * math.pi, 32, endpoint=False); vv, f = grid(np.array([e + np.c_[np.cos(a) * math.sin(q) * r_, np.full(32, -math.cos(q) * r_), np.sin(a) * math.sin(q) * r_] for q in th[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye'))
bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
