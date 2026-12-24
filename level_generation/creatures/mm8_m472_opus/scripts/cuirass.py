"""Step 1b: the muscle cuirass, one rigid piece front and back: chest and abdomen plates, ribs, shoulder blades and spine groove hammered into it, two concentric raised rims round each arm hole, a round
neck rim and the double roll at the waist (native sprites; the masters' lames are an invention). Writes work/cuirass.blend: Cuirass, Rim*."""
exec(open(__file__.replace('cuirass.py', 'helpers.py')).read())
ZW = 1.006; SH = J['upperarm01.L'][0]; NK = J['neck01'][0]; print('shoulder', SH.round(3), 'neck', NK.round(3), J['neck02'][0].round(3))
o = body.copy(); o.data = body.data.copy(); o.name = 'Cuirass'; sc.collection.objects.link(o); o.vertex_groups.clear(); bm = bmesh.new(); bm.from_mesh(o.data)
def cut(p, n):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
AR = [(J['upperarm01' + s][0], J['lowerarm01' + s][0]) for s in ('.L', '.R')]
def on_arm(c):
    for a, b in AR:
        d = b - a; L = np.linalg.norm(d); d = d / L; t = (c - a) @ d; r = np.linalg.norm(c - a - d * t)
        if t > .035 and r < .078 and abs(c[0]) > .150: return True
    return abs(c[0]) > .30
bmesh.ops.delete(bm, geom=[f for f in bm.faces if on_arm(np.array(f.calc_center_median()))], context='FACES'); seen = set(); isl = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        q = st.pop(); c.append(q); nb = [g for e in q.edges for g in e.link_faces if g not in seen]; seen.update(nb); st += nb
    isl.append(c)
isl.sort(key=len); bmesh.ops.delete(bm, geom=[f for c in isl[:-1] for f in c], context='FACES'); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
for k in (1, -1): cut((k * .200, 0, 1.36), (k * 1, 0, .10))
cut((0, 0, 1.53), (0, 0, 1)); cut((0, 0, .86), (0, 0, -1))
# what is left of the hanging arms below the arm pits
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
apply(o, 'DISPLACE', strength=.030, mid_level=0); apply(o, 'REMESH', mode='VOXEL', voxel_size=.008); apply(o, 'SMOOTH', factor=.5, iterations=26); apply(o, 'DISPLACE', strength=-.020, mid_level=0); apply(o, 'SMOOTH', factor=.5, iterations=14); apply(o, 'REMESH', mode='VOXEL', voxel_size=.0045); apply(o, 'SMOOTH', factor=.5, iterations=10)
v = coords(o); x, y, z = v.T; wd = lambda zz: (np.ptp(x[np.abs(z - zz) < .006]).round(3), np.ptp(y[np.abs(z - zz) < .006]).round(3)); print('before: widths', {q: wd(q) for q in (1.01, 1.06, 1.12, 1.2, 1.28, 1.35)})
# --- the shape of the shell: full width at the waist, deep chest
W0 = {q: np.ptp(x[np.abs(z - q) < .006]) for q in np.arange(1.0, 1.26, .02)}; sx = np.interp(z, list(W0), [np.interp(q, [1.0, 1.06, 1.14, 1.24], [.292, .284, .312, .345]) / w for q, w in W0.items()]); sx = 1 + (sx - 1) * ss(1.30, 1.22, z); D0 = {q: np.ptp(y[np.abs(z - q) < .006]) for q in np.arange(1.0, 1.26, .02)}; sy = np.interp(z, list(D0), [np.interp(q, [1.0, 1.06, 1.14, 1.24], [.222, .214, .228, .256]) / w for q, w in D0.items()]); sy = 1 + (sy - 1) * ss(1.30, 1.22, z)
cy = {q: (y[np.abs(z - q) < .006].max() + y[np.abs(z - q) < .006].min()) / 2 for q in np.arange(1.0, 1.5, .02)}; cyz = np.interp(z, list(cy), list(cy.values())); v[:, 0] *= sx; v[:, 1] = cyz + (y - cyz) * sy; setco(o, v); apply(o, 'SMOOTH', factor=.5, iterations=8)
v = coords(o); n = normals(o); x, y, z = v.T; ax = np.abs(x); fr = ss(.02, -.03, y - cyz); bk = 1 - fr; h = np.zeros(len(v)); gs = lambda d, s: np.exp(-(d / s) ** 2)
def seg(pts, sm=30):
    p = spline(np.c_[np.array(pts, float), np.zeros(len(pts))], sm)[:, :2]; d = np.hypot(ax[:, None] - p[:, 0], z[:, None] - p[:, 1]); return d.min(1), d.argmin(1) / (sm - 1)
def poly(pts, edge, dome, amp, sm=None):                    # a raised plate: outline (|x|, z), crisp edge, domed middle
    p = spline(np.c_[np.array(pts + pts[:1], float), np.zeros(len(pts) + 1)], 90)[:, :2]; a, b = p, np.roll(p, -1, 0); d = b - a; q = np.stack([ax, z], 1); t = np.clip(np.einsum('nkc,kc->nk', q[:, None] - a, d) / np.maximum((d * d).sum(1), 1e-12), 0, 1); r = np.linalg.norm(q[:, None] - a - t[..., None] * d, axis=2).min(1)
    c = ((a[:, 1] > z[:, None]) != (b[:, 1] > z[:, None])) & (ax[:, None] < (b[:, 0] - a[:, 0]) * (z[:, None] - a[:, 1]) / np.where(np.abs(d[:, 1]) < 1e-12, 1e-12, d[:, 1]) + a[:, 0]); s = np.where(c.sum(1) % 2 == 1, r, -r); return amp * (.45 * ss(-edge, edge, s) + .55 * np.sqrt(np.clip(s / dome, 0, 1) * (2 - np.clip(s / dome, 0, 1))))
# front, heights in mm
def dome(cx, cz, rx, up, dn, amp, p=2.8, e0=.5, e1=.5):    # a round muscle: superellipse outline, full middle; e0 / e1: how crisp the lower and upper border are (.5 round and crisp, 1.2 soft)
    w = z - cz; e = (np.abs((ax - cx) / rx) ** p + np.abs(w / np.where(w > 0, up, dn)) ** p) ** (1 / p); return amp * np.clip(1 - e * e, 0, 1) ** (e0 + (e1 - e0) * ss(-.02, .05, w))
h += fr * dome(.0590, 1.318, .0555, .092, .080, 21, 2.7, .5, 1.0)                                    # two strong round chest muscles
h -= fr * 3.4 * gs(ax, .0050) * ss(1.225, 1.245, z) * ss(1.42, 1.38, z)
# the belly (three wide rows, a smooth field below, a hint of ribs) is hammered in at the end, on a finer mesh: belly()
# back
h -= bk * 6 * gs(ax, .010) * ss(1.03, 1.08, z) * ss(1.43, 1.38, z)
h += bk * poly([(.020, 1.375), (.060, 1.392), (.108, 1.372), (.116, 1.320), (.085, 1.262), (.040, 1.256), (.018, 1.300)], .013, .050, 11)
h += bk * poly([(.018, 1.250), (.060, 1.250), (.112, 1.262), (.122, 1.180), (.090, 1.105), (.050, 1.085), (.018, 1.130)], .012, .045, 8) + bk * poly([(.012, 1.100), (.038, 1.076), (.060, 1.045), (.012, 1.030)], .005, .018, 5)
# arm holes: a tilted oval; the second rim runs 34 mm outside the first
T = math.radians(24); YC = float(np.median(y[(np.abs(ax - .155) < .006) & (z > 1.40)])) if ((np.abs(ax - .155) < .006) & (z > 1.40)).any() else SH[1]
wv = z * math.cos(T) - ax * math.sin(T); top_z = float(z[(np.abs(ax - .152) < .004) & (np.abs(y - YC) < .02)].max()); w1 = top_z * math.cos(T) - .152 * math.sin(T); w0 = 1.232 * math.cos(T) - .172 * math.sin(T); wc, aw = (w0 + w1) / 2, (w1 - w0) / 2; print('arm hole: y', round(YC, 3), 'top z at x .152', round(top_z, 3), 'half height', round(aw, 3))
YC -= .004; ay = .078; e = np.hypot((y - YC) / ay, (wv - wc) / aw); sd = (e - 1) * (ay + aw) / 2; side = ss(.07, .10, ax); print('oval e near x>.1: min', e[ax > .1].min().round(2))
flat = np.exp(-(np.maximum(sd - .012, 0) / .012) ** 2) * side; h *= 1 - flat * ss(1.21, 1.27, z); h -= side * 1.6 * gs(sd - .015, .0070) * ss(1.15, 1.20, z)      # a shallow channel between the two rims
v += n * (h * .001)[:, None]; setco(o, v); apply(o, 'SMOOTH', factor=.5, iterations=4)
# --- cut the openings along the zero lines of smooth fields
me = o.data; me.calc_loop_triangles(); F = np.array([t.vertices[:] for t in me.loop_triangles]); v = coords(o)
def fields(v):
    x, y, z = v.T; ax = np.abs(x); wv = z * math.cos(T) - ax * math.sin(T); e = np.hypot((y - YC) / ay, (wv - wc) / aw); arm = np.where(ax > .07, (e - 1) * (ay + aw) / 2, .05)
    d = np.array([0, -.30, 1.]); d /= np.linalg.norm(d); up = (v - [0, -.012, NK[2] - .030]) @ d; cyl = np.hypot(x / .074, (y + .012) / .090) * .085 - .085; k = .012; neck = np.where(z > 1.30, k * np.logaddexp(-up / k, cyl / k), .05); return {'arm': arm, 'neck': neck, 'waist': z - ZW}
LOOPS = {}
def clip(v, F, key):
    s = fields(v)[key]; s = np.where(np.abs(s) < 1e-6, 1e-6, s); v = v.tolist(); new = {}; out = []; edges = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: t = s[k[0]] / (s[k[0]] - s[k[1]]); new[k] = len(v); v.append([v[k[0]][i] * (1 - t) + v[k[1]][i] * t for i in range(3)])
        return new[k]
    for f in F.tolist():
        p = [i for i in f if s[i] > 0]
        if len(p) == 3: out.append(f)
        elif len(p) == 2: i = next(i for i in range(3) if s[f[i]] < 0); a, b, c = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; m, q = mid(a, b), mid(a, c); out += [[m, b, c], [m, c, q]]; edges.append((q, m))
        elif len(p) == 1: i = next(i for i in range(3) if s[f[i]] > 0); a, b, c = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; m, q = mid(a, b), mid(a, c); out.append([a, m, q]); edges.append((m, q))
    v = np.array(v); nx = dict(edges); loops = []
    while nx:
        a, b = nx.popitem(); L = [a]
        while b != a and b in nx: L.append(b); b = nx.pop(b)
        loops.append(v[L])
    LOOPS[key] = sorted(loops, key=len, reverse=True); return v, np.array(out)
for k in ('arm', 'neck', 'waist'): v, F = clip(v, F, k); print(k, [len(l) for l in LOOPS[k]])
# largest piece only
import collections; par = np.arange(len(v))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for f in F: a, b, c = map(find, f); par[b] = a; par[find(c)] = a
r = np.array([find(f[0]) for f in F]); F = F[r == collections.Counter(r.tolist()).most_common(1)[0][0]]; u, i = np.unique(F, return_inverse=True); bpy.data.objects.remove(o); o = obj('Cuirass', v[u], i.reshape(-1, 3), 'metal'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0007); bm.to_mesh(o.data); bm.free(); v = coords(o)
def even(L, m, sm=5):
    L = np.asarray(L); p = np.vstack([L, L[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.array([np.interp(np.linspace(0, d[-1], m, endpoint=False), d, p[:, i]) for i in range(3)]).T
    for _ in range(sm): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    return q
CB = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); keep = ['Cuirass']; line = {}
def rim(name, L, rad, m='rim', S=16, lift=0.0, sq=1.0):
    q = even(L, 160); nn = np.array([CB.find_nearest(Vector(p))[1][:] for p in q]); 
    for _ in range(12): nn = (np.roll(nn, 1, 0) + 2 * nn + np.roll(nn, -1, 0)) / 4
    nn /= np.linalg.norm(nn, axis=1)[:, None]; q = q + nn * lift; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(t, nn); b /= np.linalg.norm(b, axis=1)[:, None]; nn = np.cross(b, t); a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    rows = np.array([q[i] + np.outer(np.cos(a) * rad, nn[i]) + np.outer(np.sin(a) * rad * sq, b[i]) for i in range(len(q))]); vv, f = grid(rows, close_v=True); fix(obj(name, vv, f, m)); keep.append(name); line[name] = q
arms = [l for l in LOOPS['arm'] if len(l) > 40][:2]
for l in arms: s = 'L' if l[:, 0].mean() > 0 else 'R'; rim('RimArm.' + s, l, .0062, lift=.0005)
for s_, k in (('L', 1), ('R', -1)):                          # the second rim: 26 mm further in over the plate, everywhere the same distance
    q = even(line['RimArm.' + s_], 200, 20); c_ = np.array([k * .30, q[:, 1].mean(), q[:, 2].mean()])
    for _ in range(13):
        n_ = np.array([CB.find_nearest(Vector(p))[1][:] for p in q])
        for _ in range(10): n_ = (np.roll(n_, 1, 0) + 2 * n_ + np.roll(n_, -1, 0)) / 4
        t_ = np.roll(q, -3, 0) - np.roll(q, 3, 0); b_ = np.cross(t_, n_); b_ /= np.linalg.norm(b_, axis=1)[:, None]; b_ *= np.sign(((q - c_) * b_).sum(1).sum()); q = q + b_ * .002; q = np.array([CB.find_nearest(Vector(p))[0][:] for p in q])
        for _ in range(3): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    rim('RimArm2.' + s_, q, .0056, lift=.0012)
rim('RimNeck', LOOPS['neck'][0], .0068, lift=.001)
wl = even(LOOPS['waist'][0], 200, 20); c = wl.mean(0); out = (wl - c) * [1, 1, 0]; out /= np.linalg.norm(out, axis=1)[:, None]
for name, dz, off, rad, sq in (('RimWaist1', .030, .004, .0095, 1.15), ('RimWaist2', .008, .0075, .0110, 1.10)): 
    q = wl + out * off + [0, 0, dz]; a = np.linspace(0, 2 * math.pi, 16, endpoint=False); rows = np.array([q[i] + np.outer(np.cos(a) * rad, out[i]) + np.outer(np.sin(a) * rad * sq, (0, 0, 1)) for i in range(200)]); vv, f = grid(rows, close_v=True); fix(obj(name, vv, f, 'metal')); keep.append(name); line[name] = q
# --- the belly, as in the sprite: three rows of wide flat plates (the top one the tallest) with narrow cuts and a soft middle groove, below them one smooth field to the waist roll
def belly(ax, z):
    """height in mm over the plain shell, front only"""
    zz = z + .15 * ax ** 2
    def plate(cz_, hh, out, cx=.034, inn=.0325, p=3.0):     # a wide, flat muscle: full to the middle groove, long soft slope to the flank
        u = (ax - cx) / np.where(ax > cx, out, inn); w = (zz - cz_) / hh; q = np.clip(1 - (np.abs(u) ** p + np.abs(w) ** p) ** (2 / p), 0, 1); soft = ss(.0, .9, u); return (1 - (1 - q) ** 2) ** (.55 + .55 * soft)
    bed = 3.0 * ss(.108, .066, ax) * ss(1.246, 1.226, z) * ss(1.028, 1.060, z); rows = 5.2 * np.maximum.reduce([plate(1.2125, .0300, .056), plate(1.1640, .0190, .054), plate(1.1230, .0205, .050)])
    field = 4.6 * ss(1.1015, 1.0850, zz) * ss(1.026, 1.070, z) * ss(.112, .040, ax); ribs = 0
    for xa, za, xb, zb in ((.092, 1.200, .124, 1.222), (.090, 1.160, .124, 1.182), (.088, 1.120, .120, 1.140)): ribs = np.maximum(ribs, gs(np.hypot(*(np.stack([ax, z]) - (np.array([[xa], [za]]) + np.array([[xb - xa], [zb - za]]) * np.clip(((ax - xa) * (xb - xa) + (z - za) * (zb - za)) / ((xb - xa) ** 2 + (zb - za) ** 2), 0, 1)))), .012))
    return bed + rows + field + .9 * ribs
bm = bmesh.new(); bm.from_mesh(o.data); ed = [e for e in bm.edges if all(q.co.y < -.02 and 1.02 < q.co.z < 1.25 and abs(q.co.x) < .140 for q in e.verts)]; bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, smooth=1.0); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
v = coords(o); n = normals(o); at_ = (v[:, 1] < -.02) & (v[:, 2] > 1.02) & (v[:, 2] < 1.25) & (np.abs(v[:, 0]) < .14); fr = ss(-.035, -.065, v[:, 1]) * at_; v += n * (belly(np.abs(v[:, 0]), v[:, 2]) * fr * .001)[:, None]
E_ = np.array([e.vertices[:] for e in o.data.edges]); dg = np.maximum(np.bincount(E_.ravel(), minlength=len(v)), 1)[:, None]
for _ in range(4): m_ = np.stack([np.bincount(E_[:, 0], v[E_[:, 1], c], len(v)) + np.bincount(E_[:, 1], v[E_[:, 0], c], len(v)) for c in range(3)], 1) / dg; v += (m_ - v) * .5 * fr[:, None] * ss(1.250, 1.236, v[:, 2])[:, None] * ss(1.022, 1.034, v[:, 2])[:, None]
setco(o, v)
np.savez(P / ('work/belly/lines.npz' if sys.argv[-1].startswith('belly') else 'work/cuirass_lines.npz'), waist=wl, **line); print('CUIRASS faces', len(o.data.polygons), 'waist', np.ptp(wl, axis=0).round(3), 'centre', c.round(3), 'arm holes', [(np.ptp(l, axis=0).round(3).tolist(), l.mean(0).round(3).tolist()) for l in arms]); save(sys.argv[-1] if sys.argv[-1].startswith('belly') else 'cuirass', keep)
