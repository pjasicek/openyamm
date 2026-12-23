"""Step 1d: cuts the simulated garments to their ragged outline and holes, on a fine mesh. Outlines are drawn on the unsimulated ('rest')
shape, so a tear follows the cloth. Writes work/torn_<name>.blend.  Args: vest | trousers"""
w_ = __import__('sys').argv; which = w_[w_.index('--') + 1]; OPEN = f'cloth_{which}.blend'; exec(open(__file__.replace('tear.py', 'helpers.py')).read())
o = bpy.data.objects[which.capitalize()]; me = o.data; app(o, 'SUBSURF', levels=1); me = o.data; r = np.empty(len(me.vertices) * 3, 'f4'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3).astype(float); YC = -.005
x, y, z = r.T; th = np.degrees(np.arctan2(x, -(y - YC))); rad = np.hypot(x, y - YC); S = [np.full(len(r), 1.)]; ax = np.abs(x)
def hole(cx, cy, cz, seed, n, r0, r1, sq=1.0, rot=0.0):
    """A torn hole round a surface point (cx, cy only pick the side): polygon star with n points, squeezed by sq along its long side."""
    k = np.argmin((x - cx) ** 2 + (z - cz) ** 2 + 4 * ((y > 0) != (cy > 0))); c = r[k]; no = vno(me)[k]; t = np.cross((0, 0, 1), no); t /= np.linalg.norm(t); b = np.cross(no, t); q = r - c; u, w = q @ t, q @ b; u, w = u * math.cos(rot) + w * math.sin(rot), -u * math.sin(rot) + w * math.cos(rot); w = w / sq; d = np.hypot(u, w); S.append(np.where(np.linalg.norm(q, axis=1) < .12, d - star(np.arctan2(w, u), seed, n + 3, max(r0, .66 * r1), r1), 1.))
if which == 'vest':
    fr = y < .02
    op = np.interp(z, [.80, .95, 1.10, 1.25, 1.36, 1.43, 1.47, 1.52], [.092, .084, .074, .060, .062, .076, .090, .098]); op = op + np.where(x > 0, fray(z, 3, .0060, .019), fray(z, 8, .0060, .020)); S.append(np.where(fr, ax - op, 1.))
    nk = np.hypot(x, (y - .030) * 1.02); hl = np.interp(y, [-.02, .06], [1.44, 1.492]) + 2.0 * x * x + zig(x + .2, 23, .030, .0035); S.append(np.where((z > 1.42) & (y > -.05), np.maximum(nk - .088 - zig(np.radians(th + 180) * .09, 21, .035, .0035), hl - z), 1.))
    S.append(np.where(z > 1.50, np.hypot(x, y) - .106, 1.))      # the neck edge lies down instead of standing up beside the throat
    XL = np.interp(z, [1.20, 1.25, 1.29, 1.33, 1.38, 1.45, 1.50], [.258, .236, .220, .202, .203, .211, .214]); ua = np.where(y < 0, .4 + (z - 1.3), .4 - (z - 1.3)); S.append(np.where(z > 1.20, XL + np.where(x > 0, fray(ua, 31, .0070, .022, .45), fray(ua, 37, .0070, .023, .45)) - ax, 1.))
    hem = [(-180, .985), (-163, .862), (-146, .972), (-131, .902), (-117, .965), (-97, .868), (-80, .975), (-66, .930), (-52, .962), (-37, .905), (-27, .936), (-10, .955), (10, .915), (24, .852), (33, .822), (46, .905), (60, .932), (74, .990), (93, .866), (112, .968), (128, .905), (142, .975), (161, .858), (180, .985)]
    h = np.interp(th, *zip(*hem)) + fray(np.radians(th + 180) * .19, 41, .007, .026); S.append(z - h)
    hole(.118, -1, 1.385, 1, 4, .008, .016, 1.1); hole(.140, -1, 1.105, 2, 5, .013, .026, 1.25, .3); hole(-.130, -1, 1.225, 3, 4, .013, .022, 1.25, .2); hole(-.105, 1, 1.395, 4, 5, .010, .020, 1., .2); hole(.110, 1, 1.150, 5, 4, .010, .024, 1.5, -.3)
else:
    for k, seed, base in ((1, 51, .395), (-1, 57, .435)):       # each leg's end: long uneven tongues round the calf
        a, b = J['lowerleg01' + ('.L' if k > 0 else '.R')][0], J['foot' + ('.L' if k > 0 else '.R')][0]; c = a + np.outer(np.clip((a[2] - z) / (a[2] - b[2]), 0, 1), b - a); ph = np.degrees(np.arctan2((x - c[:, 0]) * k, -(y - c[:, 1])))
        pts = [(-180, .02), (-150, -.045), (-128, .030), (-100, -.020), (-72, .034), (-45, -.030), (-20, .024), (8, -.062), (34, .012), (56, -.018), (84, .038), (112, -.045), (140, .018), (160, -.012), (180, .02)]
        if k < 0: pts = [(-p, q * .95 + .006 * math.sin(p)) for p, q in pts[::-1]]
        S.append(np.where((x * k > 0) & (z < .55), z - base - np.interp(ph, *zip(*pts)) - fray(np.radians(ph + 180) * .075, seed, .006, .020), 1.))
    S.append(np.where(z > 1.0, 1.078 + zig(np.radians(th + 180) * .15, 61, .05, .0022) - z, 1.))
    hole(-.128, -1, .612, 11, 6, .020, .037, .85, .2); hole(.150, -1, .735, 12, 4, .012, .040, .55, .25); hole(.178, -1, .470, 13, 5, .012, .030, .75, -.2); hole(.105, 1, .800, 14, 5, .014, .038, .6, -.4); hole(-.160, 1, .690, 15, 5, .013, .032, 1.2, .2)
# folds of worn cloth: ridges with a valley beside them, along short curved lines on the garment (x, z of the rest shape, front or back)
rg = np.random.default_rng(12); n0 = vno(me); dsp = np.zeros(len(r)); ylen = np.linalg.norm(n0[:, [0, 1]], axis=1)
def fold(front, a, b, amp, wd, bow=0.0, k=1):
    a, b = np.array(a, float) * [k, 1], np.array(b, float) * [k, 1]; d = b - a; L = np.linalg.norm(d); d /= L; q = np.c_[x, z] - a; u = q @ d / L; m = np.c_[-d[1], d[0]][0]; w = q @ m - bow * k * 4 * np.clip(u, 0, 1) * (1 - np.clip(u, 0, 1)) * L; wl = wd * (.65 + .7 * np.clip(u, 0, 1)); env = ss(-.10, .18, u) * ss(1.12, .70, u); side = ss(.035, -.035, y - YC) if front else ss(-.035, .035, y - YC)
    global dsp; dsp += amp * env * side * (np.exp(-np.abs(w / wl) ** 1.5) - .75 * np.exp(-((w - 1.7 * wl) / (1.1 * wl)) ** 2))
j_ = lambda s=.008: rg.normal(0, s, 2)
BIG = {('vest', True): (0, 1, 3, 4), ('vest', False): (0, 1, 4, 5), ('trousers', True): (0, 2, 3, 5), ('trousers', False): (0, 1, 2, 4)}      # these four or five carry the outline of the game mesh; the rest is for the bake
def folds(front, k, L):
    for i, (a, b, am, wd, bw) in enumerate(L): m = i in BIG[which, front]; fold(front, a + j_(), b + j_(), am * rg.uniform(.85, 1.15) * (2.7 if m else .8), wd * (1.6 if m else 1), bw, k)
if which == 'vest':
    for k in (1, -1):
        folds(True, k, (((.195, 1.300), (.105, 1.170), .0060, .011, .06), ((.200, 1.270), (.120, 1.080), .0065, .012, .05), ((.205, 1.235), (.150, 1.010), .0055, .012, .03), ((.165, 1.440), (.100, 1.300), .0045, .011, -.06), ((.140, 1.080), (.110, .900), .0050, .013, .02), ((.185, 1.060), (.180, .900), .0055, .014, .0)))
        folds(False, k, (((.200, 1.330), (.070, 1.200), .0060, .012, .08), ((.200, 1.290), (.060, 1.120), .0060, .012, .08), ((.200, 1.250), (.110, 1.040), .0060, .013, .05), ((.150, 1.450), (.050, 1.330), .0045, .012, .10), ((.060, 1.120), (.055, .920), .0055, .014, .0), ((.130, 1.080), (.135, .900), .0055, .014, .0)))
else:
    for k in (1, -1):
        folds(True, k, (((.012, .875), (.135, .940), .0062, .012, -.06), ((.014, .850), (.135, .860), .0065, .011, -.05), ((.020, .825), (.135, .775), .0055, .012, .05), ((.080, .655), (.185, .600), .0058, .012, .12), ((.080, .610), (.150, .575), .0040, .008, .12), ((.080, .560), (.195, .500), .0062, .012, .14), ((.170, .800), (.190, .640), .0050, .014, .03)))
        folds(False, k, (((.015, .880), (.125, .820), .0065, .012, .10), ((.018, .850), (.130, .765), .0060, .012, .08), ((.075, .625), (.195, .590), .0064, .012, -.08), ((.080, .580), (.170, .555), .0040, .008, -.08), ((.075, .530), (.200, .490), .0064, .012, -.08), ((.150, .760), (.160, .620), .0050, .014, .0)))
    g_ = ss(.86, .99, z) * ss(1.075, 1.045, z); t_ = np.radians(th); dsp += g_ * (.0042 * np.sin(24 * t_ + 1.7 * np.sin(3 * t_)) + .0025 * np.sin(15 * t_ + 1))      # gathered by the cord
from mathutils import noise as NZ
soft_ = np.array([NZ.noise(Vector((p[0] * 17, p[1] * 17, p[2] * 9))) + .55 * NZ.noise(Vector((p[0] * 38 + 9, p[1] * 38, p[2] * 24))) for p in r]); dsp += (.0042 if which == 'vest' else .0062) * soft_ * (1 if which == 'vest' else ss(1.04, .98, z))
v_ = vco(me); setco(me, v_ + n0 * (dsp + .0022)[:, None])
s = np.min(S, axis=0); isocut(me, s); v = vco(me); bd = boundary(me); e, cnt = nbrs(me); bmx = e[bd[e].all(1)]
# loose edges curl a little outwards or inwards, unevenly
from collections import deque
D = np.full(len(v), 1.); dq = [int(i) for i in np.nonzero(bd)[0]]; D[bd] = 0; nb = [[] for _ in v]
for a, b in e: L = np.linalg.norm(v[a] - v[b]); nb[a].append((b, L)); nb[b].append((a, L))
import heapq
hq = [(0., i) for i in dq]; heapq.heapify(hq)
while hq:
    d, i = heapq.heappop(hq)
    if d > D[i] or d > .06: continue
    for j, L in nb[i]:
        if d + L < D[j]: D[j] = d + L; heapq.heappush(hq, (d + L, j))
n = vno(me); q = .5 + .5 * np.sin(v[:, 0] * 61 + v[:, 2] * 47 + 2 * np.sin(v[:, 1] * 39)); top = (v[:, 2] > 1.05) if which == 'trousers' else np.zeros(len(v), bool); cur = (.001 + .0065 * q) * np.exp(-D / .016) * ~top; setco(me, v + n * cur[:, None])
print('TORN', which, len(me.vertices), len(me.polygons), 'edge length m', np.linalg.norm(v[bmx[:, 0]] - v[bmx[:, 1]], axis=1).sum().round(2)); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/torn_{which}.blend'))
