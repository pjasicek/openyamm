"""Step 1c: the sleeveless top, one shell over the trunk: open in front down to the belt, wide arm holes with a small cap over the shoulder, bloused over the belt; and the stiff collar that grows out of
its neck opening: one curved sheet behind the head, two horns at the sides, a rolled pale gold edge. Writes work/top.blend (Top, Collar, CollarRim) and work/top_lines.npz."""
exec(open(__file__.replace('top.py', 'helpers.py')).read())
WAIST = 1.085; o = body.copy(); o.data = body.data.copy(); o.name = 'Top'; sc.collection.objects.link(o); o.vertex_groups.clear(); bm = bmesh.new(); bm.from_mesh(o.data)
def cut(p, n):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); AR = [(J['upperarm01' + s][0], J['lowerarm01' + s][0]) for s in ('.L', '.R')]
def on_arm(c):
    for a, b in AR:
        d = b - a; L = np.linalg.norm(d); d = d / L; t = (c - a) @ d; r = np.linalg.norm(c - a - d * t)
        if t > .050 and r < .085 and abs(c[0]) > .165: return True
    return abs(c[0]) > .31
bmesh.ops.delete(bm, geom=[f for f in bm.faces if on_arm(np.array(f.calc_center_median()))], context='FACES'); seen = set(); isl = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st: q = st.pop(); c.append(q); nb = [g for e in q.edges for g in e.link_faces if g not in seen]; seen.update(nb); st += nb
    isl.append(c)
isl.sort(key=len); bmesh.ops.delete(bm, geom=[f for c in isl[:-1] for f in c], context='FACES'); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
for k in (1, -1): cut((k * .236, 0, 1.40), (k * 1, 0, .22))
cut((0, 0, 1.56), (0, 0, 1)); cut((0, 0, .98), (0, 0, -1)); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
apply(o, 'DISPLACE', strength=.030, mid_level=0); apply(o, 'REMESH', mode='VOXEL', voxel_size=.008); apply(o, 'SMOOTH', factor=.5, iterations=16); apply(o, 'DISPLACE', strength=-.0165, mid_level=0); apply(o, 'SMOOTH', factor=.5, iterations=8); apply(o, 'REMESH', mode='VOXEL', voxel_size=.0042); apply(o, 'SMOOTH', factor=.5, iterations=8)
v = coords(o); n = normals(o); x, y, z = v.T; cy = -.004 ; th = np.arctan2(x, -(y - cy)); ax = np.abs(x)
# blouse: the cloth sags over the belt and is tucked under it; uneven tubes run up from the belt and die out on the chest, a few pulls run from the arm holes down
b = .0230 * ss(WAIST - .004, WAIST + .030, z) * ss(1.27, WAIST + .045, z) - .010 * ss(WAIST + .012, WAIST - .014, z); sd_ = np.random.default_rng(3); NPT = 19; w = np.cumsum(sd_.uniform(.6, 1.4, NPT)); w = np.r_[0, w] / w[-1]; dp = sd_.uniform(.45, 1.35, NPT + 1); dp[-1] = dp[0]; hi = sd_.uniform(1.16, 1.33, NPT + 1); hi[-1] = hi[0]; u = (th / (2 * math.pi) + .012 * np.sin(14 * (z - 1.1) + 3 * th)) % 1.; k = np.interp(u, w, np.arange(NPT + 1)); f = np.cos(2 * math.pi * k); top_ = np.interp(k, np.arange(NPT + 1), hi)
b += .0052 * np.where(f > 0, f ** .8, -np.abs(f) ** .7 * .8) * np.interp(k, np.arange(NPT + 1), dp) * ss(WAIST - .02, WAIST + .03, z) * ss(top_, 1.12, z)
for i, (x0, z0, x1, z1, a_) in enumerate(((.165, 1.26, .070, 1.14, 3.0), (.160, 1.31, .085, 1.20, 2.2), (.120, 1.40, .100, 1.28, 1.6), (.172, 1.24, .120, 1.12, 2.4))):
    d = np.array([x1 - x0, z1 - z0]); L = np.linalg.norm(d); d /= L
    for s in (1, -1):
        for front in (1, -1): px = x * s - x0; pz = z - z0 - .010 * s * front; t = (px * d[0] + pz * d[1]) / L; r = px * -d[1] + pz * d[0] + .006 * np.sin(5 * t + i); b += a_ * .001 * (np.exp(-(r / .0075) ** 2) - .6 * np.exp(-((r - .015) / .009) ** 2)) * ss(-.1, .25, t) * ss(1.1, .6, t) * (np.sign(y - cy) == -front)
v = v + n * b[:, None]; setco(o, v); apply(o, 'SMOOTH', factor=.5, iterations=3)
# openings: zero lines of smooth fields
T = math.radians(20); v = coords(o); x, y, z = v.T; ax = np.abs(x); YC = J['upperarm01.L'][0][1] + .004; top_z = float(z[(np.abs(ax - .212) < .005) & (np.abs(y - YC) < .02)].max()); w1 = top_z * math.cos(T) - .212 * math.sin(T); w0 = 1.248 * math.cos(T) - .172 * math.sin(T); wc, aw = (w0 + w1) / 2, (w1 - w0) / 2; ay = .083; print('arm hole: y', round(YC, 3), 'top z at x .212', round(top_z, 3), 'half height', round(aw, 3))
HW = ([1.080, 1.100, 1.130, 1.160, 1.220, 1.330, 1.440, 1.520], [-.006, .004, .024, .042, .068, .091, .103, .103])
def fields(v):
    x, y, z = v.T; ax = np.abs(x); wv = z * math.cos(T) - ax * math.sin(T); e = np.hypot((y - YC) / ay, (wv - wc) / aw); arm = np.where(ax > .115, (e - 1) * (ay + aw) / 2, .05)
    d = np.array([0, -.10, 1.]); d /= np.linalg.norm(d); up = (v - [0, .05, 1.472]) @ d; cyl = np.hypot(x / .103, (y + .004) / .088) * .095 - .095; k = .010; neck = np.where(z > 1.33, k * np.logaddexp(np.clip(-up / k, -60, 60), np.clip(cyl / k, -60, 60)), .05); V_ = np.where(y < -.01, ax - np.interp(z, *HW), .05 + 0 * x); V_ = np.where((y >= -.045) & (y < -.01), np.maximum(V_, (y + .030) * .8), V_); return {'arm': arm, 'neck': -k * np.logaddexp(np.clip(-neck / k, -60, 60), np.clip(-V_ / k, -60, 60)), 'waist': z - (WAIST - .006)}
me = o.data; me.calc_loop_triangles(); F = np.array([t.vertices[:] for t in me.loop_triangles]); LOOPS = {}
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
for k in ('arm', 'neck', 'waist'): v, F = clip(v, F, k); print(k, [len(l) for l in LOOPS[k]][:6])
import collections; par = np.arange(len(v))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for f in F: a, b, c = map(find, f); par[b] = a; par[find(c)] = a
r = np.array([find(f[0]) for f in F]); F = F[r == collections.Counter(r.tolist()).most_common(1)[0][0]]; u, i = np.unique(F, return_inverse=True); bpy.data.objects.remove(o); o = obj('Top', v[u], i.reshape(-1, 3), 'robe'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0007); bm.to_mesh(o.data); bm.free()
# a small cap stands off over each shoulder: the upper part of the arm hole is drawn outwards, flat, while the shoulder falls away under it
from mathutils.kdtree import KDTree
al_ = np.vstack([l for l in LOOPS['arm'] if len(l) > 40]); kd_ = KDTree(len(al_)); [kd_.insert(p, i) for i, p in enumerate(al_)]; kd_.balance()
def cap(q): d = np.array([kd_.find(p)[2] if abs(p[0]) > .10 and p[2] > 1.30 else 9. for p in q]); f = ss(.070, .0, d) * ss(1.385, 1.470, q[:, 2]); return q + np.c_[np.sign(q[:, 0]) * .030 * f, 0 * f, .0075 * f]
setco(o, cap(coords(o))); LOOPS['arm'] = [cap(np.array(l)) for l in LOOPS['arm']]
TB = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
def ordered(loops):                                        # joins open runs of one border into one closed line by angle
    return max(loops, key=len)
nl = ordered(LOOPS['neck']); wl = LOOPS['waist']; print('neck line', len(nl), nl.min(0).round(3), nl.max(0).round(3))
# ---- the collar. stations along the neck line from the front of his left side to the nape: s 0..1. For each: three offsets from the base point (sideways, back, up): belly, neck of the curl, edge
L_ = nl[(nl[:, 0] > -.002) & (nl[:, 2] > 1.345)]; key = np.where(L_[:, 1] < -.03, L_[:, 2] - 2, L_[:, 1]) ; L_ = L_[np.argsort(np.arctan2(L_[:, 0], -(L_[:, 1] + .01)) * 1.0)]; L_ = L_[::1]
ang = np.arctan2(L_[:, 0], -(L_[:, 1] + .01)); base = np.array([[np.interp(a, ang, L_[:, i]) for i in range(3)] for a in np.linspace(ang[0], math.pi, 160)]); base[-1, 0] = 0
for _ in range(20): base[1:-1] = (base[:-2] + 2 * base[1:-1] + base[2:]) / 4
al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]; al /= al[-1]; print('collar base from', base[0].round(3), 'to', base[-1].round(3))
ST = [0, .12, .26, .40, .54, .68, .84, 1.]                 # rows: belly, shoulder of the curl, crest, edge (absolute, metres, his left side)
K = np.array([[[.094, -.150, 1.352], [.0945, -.152, 1.360], [.095, -.153, 1.368], [.096, -.153, 1.375]],
              [[.105, -.128, 1.422], [.110, -.125, 1.446], [.117, -.121, 1.468], [.126, -.115, 1.482]],
              [[.116, -.066, 1.488], [.132, -.058, 1.532], [.154, -.048, 1.574], [.188, -.038, 1.592]],
              [[.124, -.014, 1.518], [.150, -.002, 1.580], [.206, .010, 1.625], [.272, .020, 1.586]],
              [[.120, .036, 1.526], [.144, .054, 1.584], [.194, .078, 1.624], [.256, .102, 1.590]],
              [[.098, .078, 1.520], [.112, .098, 1.566], [.132, .122, 1.592], [.154, .154, 1.594]],
              [[.056, .098, 1.512], [.062, .118, 1.550], [.070, .142, 1.568], [.076, .166, 1.570]],
              [[.000, .104, 1.508], [.000, .124, 1.544], [.000, .148, 1.560], [.000, .172, 1.562]]])
NU, NV = 100, 26; us = np.linspace(0, 1, NU); G = np.empty((NV, NU, 3)); ks = np.array([[[np.interp(q, *[list(t) for t in zip(*[(s_, 0) for s_ in ST])]) for _ in range(1)]] for q in us])
def cs(xs, ys, q):                                         # natural cubic spline over the stations
    xs = np.asarray(xs, float); ys = np.asarray(ys, float); m = len(xs); h = np.diff(xs); A = np.eye(m); r = np.zeros(m)
    for i in range(1, m - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, r); i = np.clip(np.searchsorted(xs, q, 'right') - 1, 0, m - 2); t = q - xs[i]; d = xs[i + 1] - q; return M[i] * d ** 3 / (6 * h[i]) + M[i + 1] * t ** 3 / (6 * h[i]) + (ys[i] / h[i] - M[i] * h[i] / 6) * d + (ys[i + 1] / h[i] - M[i + 1] * h[i] / 6) * t
for j, q in enumerate(us):
    b0 = np.array([np.interp(q, al, base[:, i]) for i in range(3)]); b0[2] -= .004; row = [b0] + [np.array([cs(ST, K[:, r_, i], q) for i in range(3)]) for r_ in range(4)]; G[:, j] = spline(np.array(row), NV)
full = np.concatenate([G, G[:, -2::-1] * [-1, 1, 1]], 1); full[:, NU - 1, 0] = 0; C2 = full.shape[1]
for _ in range(6): full[:, 1:-1] = (full[:, :-2] + 2 * full[:, 1:-1] + full[:, 2:]) / 4
du = np.gradient(full, axis=1); dv = np.gradient(full, axis=0); N_ = np.cross(du, dv); N_ /= np.linalg.norm(N_, axis=2)[..., None] + 1e-12; N_ *= np.sign((N_ * (full - [0, -.01, 1.55]) * [1, 1, 0]).sum(2).mean())      # outwards
q_ = np.linspace(0, 1, NV)[:, None]; tk = .0042 * ss(0, .10, np.minimum(np.linspace(0, 1, C2), np.linspace(1, 0, C2)))[None] + .0006; wv = .0016 * np.sin(np.linspace(0, 1, C2) * 34)[None] * ss(.1, .4, q_) * ss(1., .7, q_); outer = full + N_ * (tk + wv)[..., None]; inner = full - N_ * (tk - wv)[..., None]
rows = np.concatenate([outer, inner[::-1]], 0); vv, f = grid(rows, close_u=False, close_v=False); c = obj('Collar', vv, f, 'robe'); c['nv'] = NV
nf = np.array([p.normal[:] for p in c.data.polygons]); nq = (NV - 1) * (C2 - 1)
if (nf[:nq] * N_[:-1, :-1].reshape(-1, 3)).sum() < 0: c.data.flip_normals()
print('COLLAR width', np.ptp(full[..., 0]).round(3), 'top', full[..., 2].max().round(3), 'back', full[..., 1].max().round(3))
e = full[-1]; t_ = np.gradient(e, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; dn = -dv[-1]; dn /= np.linalg.norm(dn, axis=1)[:, None]; a = np.linspace(0, 2 * math.pi, 16, endpoint=False); rr = .0098 * ss(-.02, .12, np.minimum(np.linspace(0, 1, C2), np.linspace(1, 0, C2))) + .0018; rows = np.array([e[i] + np.outer(np.cos(a) * rr[i], N_[-1, i]) + np.outer(np.sin(a) * rr[i], dn[i]) for i in range(C2)]); vv, f = grid(rows, cap0=True, cap1=True); fix(obj('CollarRim', vv, f, 'pale'))
arms = [l for l in LOOPS['arm'] if len(l) > 40][:2]; np.savez(P / 'work/top_lines.npz', waist=max(wl, key=len), neck=nl, armL=max((l for l in arms if l[:, 0].mean() > 0), key=len), armR=max((l for l in arms if l[:, 0].mean() < 0), key=len), collar=full)
print('TOP faces', len(o.data.polygons), 'waist', np.ptp(max(wl, key=len), axis=0).round(3), 'arm holes', [np.ptp(l, axis=0).round(3).tolist() for l in arms]); save('top', ['Top', 'Collar', 'CollarRim'])
