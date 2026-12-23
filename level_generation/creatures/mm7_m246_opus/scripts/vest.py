"""Step 1b: the sleeveless vest, cut from the smooth suit: round neck, deep armholes, ends in the belt; gold trim bands along its
edges. Writes work/vest.blend (Vest, Trim_neck, Trim_arm.L/R)."""
exec(open(__file__.replace('vest.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a, b): b.objects = ['Suit']
o = b.objects[0]; sc.collection.objects.link(o); o.name = 'Vest'; bpy.data.objects.remove(body); o.data.materials.clear(); o.data.materials.append(mat('vest'))
app(o, 'SUBSURF', levels=1); v = arr(o); n = nrm(o); x, y, z = v.T; ax = np.abs(x)
nk = J['neck01'][0]; sh = J['upperarm01.L'][0]; WAIST = 1.03
def smin(a, b, k=.012): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
front = ss(.02, -.04, y)                                   # 1 on the chest, 0 on the back
# neckline: an ellipse in front view, deep on the chest, shallow behind; armhole: an ellipse in side view round the shoulder, cut deep to the ribs
cz = nk[2] + .020; dep = np.where(y < nk[1], .165, .070); f_neck = (np.sqrt((x / .118) ** 2 + (np.minimum(z - cz, 0) / dep) ** 2 + (np.maximum(z - cz, 0) / .2) ** 2) - 1) * .11
ay, az = sh[1] - .004, sh[2] - .062; xe = np.interp(z, [az - .19, az - .10, sh[2] + .05], [.100, .125, .150]); f_arm = xe - ax      # what lies outside this line goes: a narrow back and front between deep armholes
f_arm = np.where(z < az - .13, .02 + (az - .13 - z) * .9 + f_arm, f_arm); ell = (np.sqrt(((y - ay) / .125) ** 2 + ((z - az) / .185) ** 2) - 1) * .13; f_arm = np.maximum(f_arm, np.where(ax > .06, ell, 1))
f_arm = np.where((ax > .19) & (z > az - .20) & (ell > 0) & (z > sh[2] - .01), -.05, f_arm); f_arm = np.where(ax > sh[0] + .03, -.05, f_arm)
field = smin(smin(f_neck, f_arm), np.minimum(z - (WAIST - .06), .1))
for _ in range(2):                                         # smooth field, smooth edge
    e = np.array(o.data.edge_keys); k = np.bincount(e.ravel(), minlength=len(v))
    for _ in range(3): m = np.zeros(len(v)); np.add.at(m, e[:, 0], field[e[:, 1]]); np.add.at(m, e[:, 1], field[e[:, 0]]); field = .5 * field + .5 * m / k
o.data['z'] = 0; setv(o, v + n * .007); L = isocut(o.data, field)
bm = bmesh.new(); bm.from_mesh(o.data); isl, seen = [], set()
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        q = st.pop(); c.append(q)
        for e in q.edges:
            for w in e.link_faces:
                if w not in seen: seen.add(w); st.append(w)
    isl.append(c)
isl.sort(key=len); print('pieces', [len(c) for c in isl]); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1]]; bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
v = arr(o); n = nrm(o); x, y, z = v.T; ax = np.abs(x)      # soft folds: drawn from the armpits towards the belt, a little slack over it
fold = np.zeros(len(v))
for k in (1, -1):
    for th, l, amp, y0 in ((.35, .030, .0030, -1), (.75, .036, .0026, -1), (.5, .034, .0030, 1)):
        px, pz = k * .165, az - .16; d = (x - px) * k * -1; h = pz - z; u = d * math.cos(th) - h * math.sin(th) * -1; r = np.hypot(d, h); q = np.arctan2(h, np.maximum(d, 1e-3)); fold += amp * np.sin((q - th) * 9) * np.exp(-((q - th) / .5) ** 2) * ss(.02, .07, r) * ss(.26, .10, r) * (y * y0 > -.02)
slack = ss(1.17, 1.09, z) * ss(WAIST, WAIST + .035, z); fold += slack * (.004 + .0032 * np.sin(np.arctan2(y, x) * 11 + 3 * np.sin(z * 40)) + .002 * np.sin(np.arctan2(y, x) * 19 + z * 60))
setv(o, v + n * fold[:, None]); app(o, 'SMOOTH', factor=.5, iterations=2); BVV = bvh_of(o)
def trim(name, c, closed, w=.021):
    c = np.asarray(c); c = evenly(c, 160, closed); c = smooth_closed(c, 26) if closed else spline(c[::8], 160); q = [near(p, 0, BVV) for p in c]; nn = np.array([a[1] for a in q]); nn = smooth_closed(nn, 20) if closed else nn; nn /= np.linalg.norm(nn, axis=1)[:, None]
    return band(name, c, nn, 'gold', w, .0055, closed)
print('loops', [(len(l), l.mean(0).round(2).tolist(), np.linalg.norm(l[0] - l[-1]).round(3)) for l in L])
keep = [o]
for l in L:
    if len(l) < 60: continue
    m = l.mean(0); closed = np.linalg.norm(l[0] - l[-1]) < .02
    if m[2] > 1.62 or (m[2] < WAIST + .02 and np.ptp(l[:, 2]) < .02): continue
    keep.append(trim('Trim_neck' if abs(m[0]) < .04 else 'Trim_arm.' + ('L' if m[0] > 0 else 'R'), l, closed))
for p in o.data.polygons: p.use_smooth = True
save('vest', *keep)
