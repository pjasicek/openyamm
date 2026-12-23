"""Step 1g: the shirt between bodice and sleeve: one closed tube per arm from under the armhole of the bodice into the sleeve, column by column, so that nothing opens
or tears when the arm goes up. Also lays her skin 9 mm under the bodice. Writes work/gusset.blend ('Shirt.L/R', 'Skin') and work/gusset.npz (how far each point goes with the sleeve)."""
exec(open(__file__.replace('gusset.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/garments.blend')) as (a, b): b.objects = ['Bodice', 'Sleeve.L', 'Sleeve.R']
BO, *SL = b.objects; bv = np.array([x.co[:] for x in BO.data.vertices]); tb = BVHTree.FromPolygons(bv.tolist(), [p.vertices[:] for p in BO.data.polygons]); R = 24; allv, allb, TRIM = [], [], {}
def smooth_(q, n=3):
    for _ in range(n): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    return q
def skin_at(p, off): h = BV.find_nearest(Vector(p)); return np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])
for s, k, sl in (('L', 1, SL[0]), ('R', -1, SL[1])):
    c = J['upperarm01.' + s][0]; d = J['lowerarm01.' + s][0] - c; d /= np.linalg.norm(d); gR, gS = list(sl['grid'])[:2]; w = np.array([x.co[:] for x in sl.data.vertices])[:gR * gS].reshape(gR, gS, 3)
    e1 = np.array([0, -1., 0]); e1 -= d * (e1 @ d); e1 /= np.linalg.norm(e1); e2 = np.array([k, 0, 0.]); e2 -= d * (e2 @ d); e2 /= np.linalg.norm(e2); g_ = w[16] - w[16].mean(0); ph = np.arctan2(g_ @ e2, g_ @ e1); S = gS
    r0 = 2 + 28 * (.5 - .5 * np.sin(ph)); new = w.copy()    # the sleeve starts on a slanted ring: high on the shoulder, 8 cm down under the arm
    for i in range(61): x = r0 + (60 - r0) * i / 60; a = np.floor(x).astype(int); f = (x - a)[:, None]; new[i] = w[a, np.arange(S)] * (1 - f) + w[np.minimum(a + 1, gR - 1), np.arange(S)] * f
    sl.data.vertices.foreach_set('co', np.concatenate([new.reshape(-1, 3), np.array([x.co[:] for x in sl.data.vertices])[gR * gS:]]).astype('f4').ravel()); sl.data.update(); end = new[0]
    rm = np.load(P / 'work/rims.npz')[s]; an = np.arctan2(rm[:, 0, 2] - c[2], -(rm[:, 0, 1] - c[1])); o_ = np.argsort(an); lip, lo_, ln_ = (np.stack([np.interp(ph, an[o_], rm[o_, j_, a_], period=2 * math.pi) for a_ in range(3)], 1) for j_ in range(3))
    lip = smooth_(lip, 2); lo_ /= np.linalg.norm(lo_, axis=1)[:, None]; mid = lip.mean(0); tuck, lp, rows_ = [], [], []; und = np.clip(-np.sin(ph) * 1.25, 0, 1)[:, None]; PLEAT = .058
    for i in range(S):
        p0, n0 = skin_at(lip[i], .0035); aw = lip[i] - mid + np.array([-k * .035, 0, 0]); aw -= n0 * (aw @ n0); aw /= np.linalg.norm(aw); tuck.append(skin_at(lip[i] + aw * .020, .0025)[0]); lp.append(p0)
    tuck, lp = smooth_(np.array(tuck), 8), smooth_(np.array(lp), 8)
    near_ = lambda q, h_: np.array([(lambda r: np.array(r[0]) + np.array(r[1]) * (h_ if np.array(r[1]) @ m > 0 else -h_))(tb.find_nearest(Vector(x))) for x, m in zip(q, ln_)]); TRIM[s] = np.array([smooth_(near_(lip - lo_ * .0122, -.0004), 2), smooth_(near_(lip - lo_ * .0104, .0006), 2), lip + lo_ * .0010 + ln_ * .0002, lp])      # the leather binding of the armhole: its first ring is the cut edge of the leather, then up over it, round the rim, down to the shirt
    for t in np.linspace(0, 1, R):                          # its last ring is the first ring of the sleeve
        if t < 4 / 23: f = t / (4 / 23); x = tuck * (1 - f) + lp * f; b_ = 0.
        else: f = (t - 4 / 23) / (19 / 23); b_ = f; x = lp * (1 - f) + end * f; bow = x - (lp.mean(0) * (1 - f) + end.mean(0) * f); x = x + (bow / np.linalg.norm(bow, axis=1)[:, None] * .006 * (1 - und) + (c - x) / np.linalg.norm(c - x, axis=1)[:, None] * PLEAT * und) * math.sin(math.pi * f)      # in the armpit a pleat goes up inside: the cloth that the raised arm needs
        rows_.append(x)
    al = np.concatenate([np.array(rows_), new[1:71]]); L_ = np.concatenate([np.zeros((5, S)), np.linalg.norm(np.diff(al[4:], axis=0), axis=2).cumsum(0)]); allb += smooth_((L_ / L_[-1]).T, 60).T.ravel().tolist(); allv += al.reshape(-1, 3).tolist()      # share of the arm's movement by the length of cloth, from the armhole to down to the cuff, evened out round the arm
    v, f = grid(np.array(rows_)); o = fix(obj('Shirt.' + s, v, f, 'sleeve')); ax = np.array(rows_).mean(1).repeat(S, 0); nn = np.array([x.normal[:] for x in o.data.vertices])
    if ((np.array(v) - ax) * nn).sum(1).mean() < 0: o.data.flip_normals()
    print('SHIRT', s, 'gap mm', (np.linalg.norm(end - lp, axis=1) * 1000).round()[::12])
np.savez(P / 'work/gusset.npz', v=np.array(allv), b=np.array(allb), trimL=TRIM['L'], trimR=TRIM['R'])
with bpy.data.libraries.load(str(P / 'work/skin.blend')) as (a, b): b.objects = ['Skin']
o = b.objects[0]; sc.collection.objects.link(o); n_ = 0
for x in o.data.vertices:
    if x.co.z > 1.45: continue
    h = tb.ray_cast(x.co + x.normal * .035, -x.normal, .044)
    if h[0]:
        g = .035 - h[3]
        if g < .009: x.co -= x.normal * (.009 - g) * min(1, (tb.ray_cast(x.co + x.normal * .035, -x.normal, .044)[3] is not None)); n_ += 1
print('skin pressed', n_)
for x in SL: sc.collection.objects.link(x)
for x in [body, BO]: bpy.data.objects.remove(x)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/gusset.blend'))
