"""Step 1d: helmet with rim, spikes, cheek plates, knob and plume; hair, goatee, tusks, eyes. Writes work/headgear.blend."""
exec(open(__file__.replace('headgear.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/skin.blend')) as (a, b): b.objects = ['Skin']
FV = bvh_of(b.objects[0]); bpy.data.objects.remove(b.objects[0])      # the sculpted face: eyes, tusks, goatee and cheek plates sit on it
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ, EY = eL[2], eL[1]; co = arr(body); hd = co[(co[:, 2] > EZ - .13) & (np.abs(co[:, 0]) < .12)]
top = hd[hd[:, 2] > EZ + .03]; top = top[np.abs(top[:, 0]) < .083]; C = np.array([0, (top[:, 1].min() + top[:, 1].max()) / 2, EZ + .030]); crown = hd[:, 2].max(); print('EYE', eL, 'crown', crown, 'C', C)
def out(d, c=C): p, n = surf(c, d, reach=.3); return np.linalg.norm(p - c)
# ---- helmet: a dome of revolution fitted over the skull; the rim comes to a point between the brows
A = 128; az = np.linspace(0, 2 * math.pi, A, endpoint=False); dx, dy = np.sin(az), -np.cos(az)      # 0 = front, a quarter = his left
hw = max(out(np.array([s, 0, .15])) for s in (1, -1)) + .014; hf = out(np.array([0, -1, .22])) + .012; hb = out(np.array([0, 1, .2])) + .014; ht = crown - C[2] + .016; print('helmet half width, front, back, top', hw, hf, hb, ht)
def dome(a, e, off=0.0):
    """Point on the helmet: a angle from the front, e elevation 0..pi/2 above the level C, and its normal."""
    r = np.where(np.cos(a) > 0, hf, hb); ce, se = np.cos(e) ** .86, np.sin(e); q = np.stack([np.sin(a) * ce * hw, -np.cos(a) * ce * r, se * ht], -1); n = np.stack([np.sin(a) * np.cos(e) / hw, -np.cos(a) * np.cos(e) / r, se / ht], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return C + q + n * off, n
rim_z = lambda a: EZ + .036 - .020 * np.exp(-(np.arctan2(np.sin(a), np.cos(a)) / .13) ** 2) + .003 * np.cos(a) - .012 * ss(.4, -1, np.cos(a))
rows = []; bz = rim_z(az); base = np.stack([np.sin(az) * hw, -np.cos(az) * np.where(np.cos(az) > 0, hf, hb), bz - C[2]], -1) + C; rad = np.stack([dx, dy, 0 * az], -1)
prof = [(.0, -.009), (.0, .0), (.0, .0065), (.002, .0088), (.006, .0088), (.008, .0065), (.0095, .0045), (.022, .0045), (.0235, .0065), (.0255, .0085), (.0290, .0085), (.031, .0060), (.032, .0010)]       # height over the rim's edge, stand-off
for h, w in prof: q = base + rad * w; q[:, 2] += h; rows.append(q)
e0 = np.clip(np.arcsin(np.clip((bz + .032 - C[2]) / ht, -.2, .9)), 0, 1)
for t in np.linspace(0, 1, 30)[1:-1]: e = e0 + (math.pi / 2 - .06 - e0) * t; q, _ = dome(az, e, .0005); lift = np.clip((bz + .034 - q[:, 2]) * 1, 0, .03); q[:, 2] += lift * (1 - t) ** 3; rows.append(q)
v, f = grid(np.array(rows), cap1=True); hel = fix(obj('Helmet', v, f, 'gold'))
for k in range(4):                                         # ribs that divide the dome, very low
    pass
HB = bvh_of(hel); ID = lambda a, e: surf(C, np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]), 0, HB, .3)
sp = []
for a, e, L, r in [(0, .72, .034, .0125)] + [(s * a, e, L, r) for s in (1, -1) for a, e, L, r in ((.52, .44, .038, .0140), (1.15, .36, .036, .0135), (1.80, .40, .034, .0130), (2.50, .42, .032, .0125), (.62, .98, .034, .0125), (1.65, .95, .034, .0125), (2.55, .98, .030, .0120))]:
    p, n = ID(a, e); sp.append(cone('s', p, n * 1.0 + np.array([0, 0, .22]), r, L, bent=0))
join('Helmet_spikes', sp); st = []
for i in range(22): a = 2 * math.pi * (i + .5) / 22; p = np.array([math.sin(a) * hw, C[1] - math.cos(a) * (hf if math.cos(a) > 0 else hb), rim_z(np.array([a]))[0] + .0155]); n = np.array([math.sin(a), -math.cos(a), 0]); st.append(stud('t', p + n * .0045, n, .0036, .7, S=8))
join('Helmet_studs', st)
# brow jewel
p = np.array([0, C[1] - hf - .0045, EZ + .036]); j = [(0, .0, -.021), (.0135, .0, 0), (0, .0, .021), (-.0135, .0, 0)]; q = [p + np.array(a) + (0, .004, 0) for a in j] + [p + np.array(a) * .82 + (0, -.0035, 0) for a in j] + [p + np.array(a) * .30 + (0, -.0075, 0) for a in j]
fix(obj('Brow_jewel', q, [(i + 4 * k, (i + 1) % 4 + 4 * k, (i + 1) % 4 + 4 * k + 4, i + 4 * k + 4) for k in (0, 1) for i in range(4)] + [(8, 9, 10, 11), (3, 2, 1, 0)], 'gold', smooth=False))
# cheek plates: hang from the rim in front of the ears, curved with the cheek, toe pointing forward
for s, k in (('.L', 1), ('.R', -1)):
    out_ = [(-.052, .046), (-.050, .020), (-.041, .002), (-.042, -.010), (-.056, -.022), (-.056, -.088), (-.034, -.080), (-.006, -.064), (-.014, -.040), (-.018, -.010), (-.016, .046)]      # forward (y from C), height over the eye line
    L_ = np.array(out_); m = L_.mean(0); lay = []
    def pt(u, w, off): h = FV.ray_cast(Vector((k * .30, C[1] + u, EZ + w)), Vector((-k, 0, 0))); x0 = .30 - h[3] if h[0] else hw; return x0
    # stand-off from the head, made smooth so that the plate is a plain curve
    U, Wd = np.linspace(-.060, -.002, 9), np.linspace(-.092, .050, 13); G = np.array([[pt(a, b, 0) for b in Wd] for a in U]); A_ = np.array([[1, a, b, a * a, a * b, b * b] for a in U for b in Wd]); cf = np.linalg.lstsq(A_, G.ravel(), rcond=None)[0]; X = lambda a, b: cf @ np.array([1, a, b, a * a, a * b, b * b]); lift = max(0, (G.ravel() - A_ @ cf).max()) + .002; lift = min(lift, .012)
    dense = []
    for i in range(len(L_)): a, b = L_[i], L_[(i + 1) % len(L_)]; q = max(2, int(np.linalg.norm(b - a) / .004)); dense += [a + (b - a) * t for t in np.arange(q) / q]
    dense = np.array(dense)
    dt_ = np.roll(dense, -2, 0) - np.roll(dense, 2, 0); nin = np.c_[-dt_[:, 1], dt_[:, 0]]; nin /= np.linalg.norm(nin, axis=1)[:, None]; ar = ((dense * np.roll(dense, -1, 0)[:, ::-1]) @ [1, -1]).sum(); nin *= np.sign(ar)
    for ins, off in ((0, -.0035), (0, .0025), (.0006, .0052), (.0022, .0062), (.0048, .0062), (.0062, .0038), (.0090, .0034)):
        q = dense + nin * ins; lay.append([[k * (X(*w) + lift + off), C[1] + w[0], EZ + w[1]] for w in q])
    v, f = grid(np.array(lay), cap0=True, cap1=True); fix(obj('Cheek' + s, v, f, 'gold'))
# knob: three collars on the crown, leaning a little forward as in the sprite
kp, kn = ID(.0, math.pi / 2 - .16); ax_ = np.array([0, -.10, 1.]); ax_ /= np.linalg.norm(ax_); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); e1 = np.array([1., 0, 0]); e2 = np.cross(ax_, e1)
pr = [(-.008, .030), (.004, .030), (.009, .0275), (.012, .0215), (.018, .0205), (.021, .0235), (.025, .0240), (.029, .0232), (.031, .0195), (.041, .0190), (.044, .0230), (.048, .0245), (.053, .0245), (.056, .0225), (.057, .017)]
v, f = grid(np.array([kp + ax_ * h + np.outer(np.cos(a) * r, e1) + np.outer(np.sin(a) * r, e2) for h, r in pr]), cap0=True, cap1=True); fix(obj('Knob', v, f, 'gold')); kt = kp + ax_ * .054
# plume: a horsehair crest, flat from side to side, in six locks that leave the knob together, bend over and end at different heights
back = C[1] + hb; path = [kt, kt + (0, -.006, .034), kt + (0, .010, .072), kt + (0, .050, .100), (0, back - .010, kt[2] + .090), (0, back + .038, kt[2] + .040), (0, back + .056, kt[2] - .050), (0, back + .050, kt[2] - .150), (0, back + .036, kt[2] - .235)]
c = spline(path, 96); t, n, b = frames(c, (0, -1, 0)); q = np.linspace(0, 1, 96); np.save(P / 'work/plume_path.npy', c); hi, lo = [], []
#         out of the bend, sideways, length, width, thickness, how far the tip stands off, wave
LOCKS = [(.012, .000, 1.00, .0150, .0230, .004, .3), (.020, .0100, .86, .0130, .0200, .012, 1.7), (.000, -.0110, .93, .0140, .0215, -.002, 3.1), (-.022, .0060, .72, .0130, .0190, -.014, 4.0), (-.017, -.0070, .82, .0130, .0200, -.008, 5.2), (.036, -.0020, .70, .0110, .0155, .024, .9)]
for k_, (dn, db, le, w_, t_, tip, ph) in enumerate(LOCKS):
    m = max(20, round(95 * le)); u = np.linspace(0, 1, m); e_ = .22 + .78 * ss(0, .26, u); cl = c[:m] + n[:m] * (dn * e_ + tip * ss(.68, 1, u) + .0035 * np.sin(u * 9 + ph) * ss(.2, .5, u))[:, None] + b[:m] * (db * e_ * (1 + .35 * ss(.6, 1, u)) + .0040 * np.sin(u * 7 + 2 * ph) * ss(.25, .6, u))[:, None]
    wd = w_ * np.interp(u, [0, .08, .30, .62, .84, .94, 1], [.60, .85, 1.05, 1.15, .90, .50, .03]); th = t_ * np.interp(u, [0, .08, .30, .62, .84, .94, 1], [.45, .75, 1.05, 1.12, .88, .50, .03])
    hi.append(lock('p', cl, wd, th, (0, -1, 0), 'plume', 26, .13, k_)); lo.append(lock('l', cl, wd, th, (0, -1, 0), 'plume', 5, idx=[round(x * (m - 1)) for x in (0, .10, .18, .26, .34, .42, .52, .68, .86, 1)], grow=1.08))
join('Plume', hi); join('LOW_Plume', lo)
# ---- hair: a curtain from under the helmet's rim round the back of the neck, down to the shoulders, in broad locks
NL = 8; H = NL * 14 + 1; ii = np.arange(H) / 14; an = np.interp(ii, range(NL + 1), [0, .10, .26, .37, .53, .65, .80, .90, 1]) * 2 - 1; tri = np.abs(2 * (ii % 1) - 1); tri[0] = tri[-1] = 1; LEN = np.repeat([.012, -.014, .006, .020, -.006, .012, -.012, .004], 14); LEN = np.r_[LEN, LEN[-1]]; LEN = LEN * (1 - tri ** 4); T = 40; rows = []; HV = BV; nz = J['neck01'][0]
for r, tq in enumerate(np.linspace(0, 1, T)):
    z = EZ + .042 - tq * (.226 - .070 * ss(.15, .75, an) - .030 * np.abs(an) ** 2 + LEN - .036 * tri ** 2.2); ang = an * (1.02 + .34 * ss(.50, .85, tq)); row = []
    for i in range(H):
        d = np.array([math.sin(ang[i]), math.cos(ang[i]), 0]); cc = np.array([0, C[1] + .008 + .02 * tq, z[i]]); g, _ = surf(cc, d, 0, reach=.24); R = min(np.linalg.norm(g - cc), .120 - .024 * abs(an[i]) ** 2); row.append((R, cc, d))
    rows.append(row)
R = np.array([[q[0] for q in r] for r in rows]); R = np.maximum(gauss(R, (2.5, 5)), 0); R = np.maximum(R, np.maximum.accumulate(R * .985, axis=0) * np.linspace(1, .97, T)[:, None]); tq = np.linspace(0, 1, T)[:, None]
lk = np.sin(an * 24 + 3.0 * tq + 1.3 * np.sin(tq * 6 + an * 4)); fine = np.sin(an * 61 - 5 * tq + 2 * np.sin(an * 9)); body_ = np.interp(tq, [0, .12, .5, .85, 1], [.004, .013, .020, .015, .004]) * (1 - .55 * np.abs(an) ** 6); amp = ss(.05, .3, tq)
outer = R + .003 + body_ * (1 + amp * (.26 * lk + .13 * fine)) * (1 - .62 * ss(.35, .9, tq) * tri ** 3); inner = R + .002
gridp = lambda M: np.array([[rows[r][i][1] + rows[r][i][2] * M[r, i] for i in range(H)] for r in range(T)])
Fo, Fi = gridp(outer), gridp(inner); v, f = grid(np.concatenate([Fi[18::3], Fo[::-1]]), close_u=False, cap0=False); fix(obj('Hair', v, f, 'hair'))
# ---- goatee: a pointed tuft grown from the chin, with a thin line up to the lower lip
zz = np.linspace(EZ - .16, EZ - .06, 60); fy = np.array([(lambda h: h[0][1] if h[0] else 9)(FV.ray_cast(Vector((0, -.5, z)), Vector((0, 1, 0)))) for z in zz]); chin = zz[np.nonzero(fy < fy[-1] + .022)[0][0]]; print('chin', chin, 'eye to chin', EZ - chin)
hi, lo = [], []
def fpt(x, z): h = FV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); return h[0][1] if h[0] else EY + .03
y0 = fpt(0, chin + .012)
for k_, (x0, x1, zt_, zb_, w_, t_, S_) in enumerate(((0, .002, .036, -.072, .0205, .0165, 6), (.0135, .0215, .022, -.044, .0145, .0130, 5), (-.0135, -.0185, .022, -.052, .0145, .0130, 5))):
    zz_ = [chin + zt_, chin + .010, chin - .012, chin + zb_ * .62, chin + zb_]; xx = np.interp([0, .25, .5, .8, 1], [0, .4, .8, 1], [x0 * .6, x0, x1, x1 * .72]); yy_ = [fpt(xx[0], zz_[0]) + .001, y0 - .004, y0 - .003, y0 + .002, y0 - .004]; cl = spline(np.c_[xx, yy_, zz_], 40); u = np.linspace(0, 1, 40)
    wd = w_ * np.interp(u, [0, .14, .34, .55, .78, .92, 1], [.22, .72, 1, .95, .60, .30, .03]); th = t_ * np.interp(u, [0, .14, .34, .55, .78, .92, 1], [.25, .65, 1, .95, .65, .35, .03]); hi.append(lock('g', cl, wd, th, (0, -1, 0), 'beard', 24, .14, 20 + k_)); lo.append(lock('h', cl, wd, th, (0, -1, 0), 'beard', S_, idx=[0, 7, 15, 24, 32, 39] if S_ == 6 else [0, 9, 18, 28, 39], grow=1.07))
join('Goatee', hi); join('LOW_Goatee', lo)
# ---- tusks from the lower lip, eyes
mz = EZ - .0815 if True else 0
gapz = np.linspace(EZ - .105, EZ - .055, 100); yy = np.array([fpt(0, z) for z in gapz]); i = 20 + np.argmax(yy[20:80]); mz = gapz[i]; print('mouth line z', mz, 'eye minus', EZ - mz)
def eyemat(o, c0, r, ax_):                                      # dark pupil, yellow iris, dull white: for the clay pictures, painted later
    for m_ in ('pupil', 'sclera'): o.data.materials.append(mat(m_))
    for p_ in o.data.polygons: d = (np.array(p_.center) - c0) / np.linalg.norm(np.array(p_.center) - c0); q = math.acos(max(-1, min(1, d @ ax_))) * r; p_.material_index = 1 if q < .0024 else 0 if q < .0068 else 2
def eyeball(e, r=.0165):
    """A ball that fills the lids' opening: the opening's edge is where the depth jumps from the socket to the lid."""
    d0 = fpt(e[0], e[2]); rim = []
    for q in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        u = np.array([math.cos(q), math.sin(q)]); ro = np.arange(.0005, .024, .0005); dd = np.array([fpt(e[0] + u[0] * h, e[2] + u[1] * h) for h in ro]); st = np.diff(dd); i = st.argmin()
        if st[i] < -.0015: rim.append([e[0] + u[0] * ro[i + 1], dd[i + 1], e[2] + u[1] * ro[i + 1]])
    rim = np.array(rim) if len(rim) > 7 else None; print('eye', e.round(4), 'socket depth', round(d0, 4), 'rim points', 0 if rim is None else (len(rim), rim.min(0).round(4), rim.max(0).round(4)))
    if rim is None: return r, np.array([e[0], d0 + r - .0008, e[2]])
    cx, cz = (rim.min(0) + rim.max(0))[[0, 2]] / 2; h2 = (rim[:, 0] - cx) ** 2 + (rim[:, 2] - cz) ** 2; r = max(r, math.sqrt(h2.max()) * 1.12); y = np.percentile(rim[:, 1] + np.sqrt(r * r - h2), 65) + .0006; return r, np.array([cx, y, cz])
for s, k in (('.L', 1), ('.R', -1)):
    x = .0290; p = np.array([k * x, fpt(k * x, mz - .008) + .003, mz - .011]); c = spline([p, p + (k * .0012, -.0055, .006), p + (k * .0026, -.0075, .015), p + (k * .0016, -.0060, .0255)], 20); tube('Tusk' + s, c, np.interp(np.linspace(0, 1, 20), [0, .3, .7, 1], [.0060, .0060, .0036, .0004]), 'tusk', S=14)
    e = eL if k > 0 else eR; r, c0 = eyeball(e); ax_ = np.array([k * -.06, -1, -.10]); ax_ /= np.linalg.norm(ax_); e1 = np.cross(ax_, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, ax_)      # looks a little down and inwards
    for nm, m_, th_ in (('Eye', 24, [.0012, .0024, .0046, .0068, .0095, .0125, .0165, .0205, .0245, .029, .034]), ('LOW_Eye', 8, [.0025, .0070, .0140, .0215])):
        a_ = np.linspace(0, 2 * math.pi, m_, endpoint=False); v, f = grid(np.array([c0 + r * (ax_ * math.cos(q / r) + (np.outer(np.cos(a_), e1) + np.outer(np.sin(a_), e2)) * math.sin(q / r)) for q in th_]), cap0=True, cap1=nm == 'Eye'); o = fix(obj(nm + s, v, f, 'eye')); eyemat(o, c0, r, ax_)
        if (np.array(o.data.polygons[0].normal) @ (np.array(o.data.polygons[0].center) - c0)) < 0: o.data.flip_normals()
bpy.data.objects.remove(body); save('headgear')
