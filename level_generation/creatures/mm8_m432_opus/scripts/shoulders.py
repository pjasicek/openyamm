"""Step 1e: the two unlike shoulders. His right: five bronze lames, one behind the other from the neck outwards, square, standing up. His left: a large smooth black dome with a rolled edge, gold bosses along its lower edge.
And the leather strap with its buckle at his right armpit. Parts Pauldron.R, Pauldron.L, Bosses, Strap, Buckle."""
from nb import *
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; BR = load('Breast'); BT = Tree(BR.v, BR.f); BL = Tree(BR.lv, BR.lf); SK = load('Skin').tree()
grain = lambda v, sd, a=1.: a * (.0005 * noise(v[:, 0] * 50 + v[:, 1] * 40, v[:, 2] * 55, sd, 7) + .00016 * noise(v[:, 0] * 240, v[:, 1] * 230 + v[:, 2] * 240, sd + 1, 8))
a0 = J['upperarm01.L'][0]
# ==== right: every lame is an arch over the shoulder from front to back; its outer edge stands over the next one
U = 11; fi = np.radians(np.linspace(-92, 92, U)); LAM = 5; x0, x1 = .113, .260; step = (x1 - x0) / LAM; cy, cz = a0[1] + .006, a0[2] - .018
RT = [.072, .092, .104, .106, .101]; FALL = lambda x: -.20 * max(x - x0 - .03, 0)                         # height of the arch per lame
def arch(x, r, low=0.):
    out = []
    for f in fi:
        c, s = math.cos(f), math.sin(f); p = 3.0; k = (abs(c) ** p + abs(s) ** p) ** (-1 / p); y = s * k * r * .98; z = c * k * r + (.018 if False else 0); out.append([-x, cy + y, cz + FALL(x) + max(z, -.200) - low * (1 - abs(c)) + .010 * abs(s) * (z > 0)])
    return np.array(out)
C = Cage(); rows = []
for l in range(LAM): r = RT[l]; xa, xb = x0 + l * step - (.006 if l else 0), x0 + (l + 1) * step; rows += [arch(xa, r - .0045), arch((xa + xb) / 2, r + .0040), arch(xb - .001, r + .0090)]
rows[-1] = arch(x1 - .002, RT[4] - .005); rows[-2] = arch(x1 - .5 * step, RT[4] + .0035); rows = np.array(rows); rows[:7, :, 0] -= np.outer(np.linspace(.026, 0, 7), ss(.10, .75, -np.sin(fi))); inn = rows[0].copy()      # in front the inner corner stands back: room for the chin when the head turns
for k in range(U):                                         # the edge at the neck lies on the breastplate
    h, t, d_ = BT.near(inn[k][None], .08)
    if t[0] >= 0: n = BT.N[t[0]]; n = n * np.sign(n @ np.array([0, 0, 1.]) or 1); inn[k] = h[0] + n * .006
q = rows[0] * .6 + inn * .4; rows[0] = np.where((q[:, 2:] > rows[0][:, 2:] - .05), q, rows[0])
back = np.array([arch(x0 + .004, RT[0] - .014), arch(x0 + 2.5 * step, RT[2] - .013), arch(x1 - .003, RT[4] - .023)]); back[0] = rows[0] * [1, 1, 1] + (np.array([-x0, cy, cz]) - rows[0]) * .10
i = C.grid(rows, 'gold', closed=False); b = C.grid(back, 'lining', closed=False, flip=True); C.strip(i[-1], b[-1], 'gold', closed=False); C.strip(i[0], b[0], 'gold', closed=False, flip=True)
for col, fl in ((0, False), (U - 1, True)):                # the lower ends, front and back
    nR = len(rows); br = [0, nR // 2, nR - 1]; fs = []
    for r in range(nR - 1): fs.append((i[r, col], i[r + 1, col], b[0 if r < br[1] // 2 else (1 if r < br[1] + (nR - br[1]) // 2 else 2), col]))
    fs += [(i[br[1] // 2, col], b[1, col], b[0, col]), (i[br[1] + (nR - br[1]) // 2, col], b[2, col], b[1, col])]; C.face([t[::-1] for t in fs] if fl else fs, 'gold')
for l in range(LAM): C.crease(i[3 * l + 2], .75, False); C.crease(i[3 * l], .75, False)
C.crease(i[:, 0], .6, False); C.crease(i[:, -1], .6, False)
cv = np.array(C.v); nn = normals(cv, C.f); mid_ = np.array([-(x0 + x1) / 2, cy, cz]); 
if (nn[i[4]] * (cv[i[4]] - mid_)).sum(1).mean() < 0: C.f = [q[::-1] for q in C.f]
def lam(v, n): x = (np.abs(v[:, 0]) - x0) / step; q = x % 1; f = np.arctan2(v[:, 1] - cy, v[:, 2] - cz); out = (n * (v - mid_)).sum(1) > 0; e = np.abs(np.abs(f) - 1.50); return v + n * (grain(v, 51, 1.3) + out * (.0011 * np.exp(-((q - .80) / .06) ** 2) - .0011 * np.exp(-((q - .69) / .035) ** 2)))[:, None]
pr = part('Pauldron.R', C, 3, lam, orient=False)
# ==== left: the dome
ax = unit([.71, -.10, .70]); o = np.array([.172, a0[1] + .009, a0[2] - .026]); t, u, w = frame(ax, [0, -1, 0]); M = 16; az = np.arange(M) / M * TAU
DN = unit(J['lowerarm01.L'][0] - a0); DN = np.array([DN @ u, DN @ w]); DN = DN / np.linalg.norm(DN); short = lambda g: 1.0 - .45 * ss(-.35, .62, np.cos(g) * DN[0] + np.sin(g) * DN[1])      # over the arm the dome ends higher, so the arm comes out under its edge
def dome(deg, r, k=1.):
    f = (np.radians(deg) * short(az))[:, None]; d = np.outer(np.cos(az), u) + np.outer(np.sin(az), w); p = o + (d * np.sin(f) + t * np.cos(f)) * r; return p
RB = .1055; DG = [0, 25, 48, 68, 86]; rows = [dome(g, RB * s) for g, s in zip(DG[1:], (1.0, 1.005, 1.0, .985))]
rows += [dome(88, RB * 1.055), dome(92.5, RB * 1.045), dome(93, RB * .955), dome(80, RB * .925), dome(48, RB * .90)]; rows = np.array(rows)
for r in range(len(rows)):                                 # towards the neck and the chest it comes to rest on the breastplate; the back of the neck stays free
    for k in range(M):
        for T_ in (BT,):
            q = rows[r, k]; h, tr, d_ = T_.near(q[None], .09)
            if tr[0] < 0: continue
            n = T_.N[tr[0]]; n = n * (1 if n @ (h[0] - np.array([0, -.03, 1.15])) > 0 else -1); dd = (q - h[0]) @ n; want = [.006, .006, .006, .007, .009, .0075, .0030, .0030, .0030][r]
            if dd < want: rows[r, k] = q + n * (want - dd)
            elif r >= 2: pull = [0, 0, .35, .9, .9, .9, .9, .8, .3][r] * ss(.190, .150, q[0]) * ss(.065, .040, dd); rows[r, k] = q - n * (dd - want) * pull      # behind as in front the edge lies on the plate: no gap to look into
        rows[r, k, 0] = max(rows[r, k, 0], .078)
C = Cage(); i = C.grid(rows, 'black', mats=['black'] * 3 + ['edge'] * 3 + ['lining'] * 2); C.cap(i[-1], 'lining', tip=o + ax * RB * .88); C.cap(i[0], 'black', tip=o + ax * RB * .995, flip=True); C.crease(i[3], .5); C.crease(i[4], .3); C.crease(i[6], .5)
pl = part('Pauldron.L', C, 3, lambda v, n: v + n * grain(v, 61)[:, None], ref=o); 
hi, lo = Cage(), Cage()
def boss(tree, p, d, r, h=.7, m='stud'):
    q = tree.cast(p + d * .1, -d, .2)
    if q is None: return
    p, n = q[0], q[1] if q[1] @ d > 0 else -q[1]; t_, u_, w_ = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(14) / 14 * TAU; i = hi.grid([p + (np.outer(np.cos(a), u_) + np.outer(np.sin(a), w_)) * r * s + t_ * k * r * h for s, k in ((1.06, -.5), (1.0, .10), (.90, .46), (.70, .76), (.38, .95))], m); hi.cap(i[-1], m, tip=p + t_ * r * h)
    a = np.arange(4) / 4 * TAU; j = lo.add(p + (np.outer(np.cos(a), u_) + np.outer(np.sin(a), w_)) * r * 1.12 - t_ * .001); lo.cap(np.arange(j, j + 4), m, tip=p + t_ * r * h * 1.05)
PT = pl.tree()
for az_, dg in [(a, 72) for a in (-75, -45, -15, 15, 45, 78, 112, 146, 180, 214, 248)] + [(-58, 47), (0, 49), (58, 47)]:      # bosses: a row along the edge, some higher up in front
    g = math.radians(az_); f = math.radians(dg) * float(short(g)); d = unit((u * math.cos(g) + w * math.sin(g)) * math.sin(f) + t * math.cos(f)); boss(PT, o + d * RB, d, .0082)
Part('Bosses', hi.v, pad(hi.f), hi.m, lo.v, pad(lo.f), lo.m).save(); print('bosses game', len(lo.f))
# ==== strap at his right armpit: from under the bronze shoulder down in front of the arm to the side of the breastplate, with a buckle
path = spline([[-.100, -.12, 1.320], [-.112, -.125, 1.270], [-.126, -.115, 1.226], [-.146, -.08, 1.186], [-.155, -.03, 1.172], [-.148, .02, 1.186], [-.126, .055, 1.222], [-.112, .06, 1.290]], 15); pts, ns = [], []
for p in path: h, t_, d_ = BT.near(p[None], .2); n = BT.N[t_[0]]; n = n * (1 if n @ (h[0] - np.array([0, -.03, 1.15])) > 0 else -1); pts.append(h[0]); ns.append(n)
pts, ns = np.array(pts), np.array(ns)
for _ in range(2): ns[1:-1] = unit(ns[:-2] + 2 * ns[1:-1] + ns[2:]); pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
sd = unit(np.cross(unit(np.gradient(pts, axis=0)), ns)); wd = .0125; need = np.zeros(len(pts))
for j, p in enumerate(pts):
    for q in (-1, -.5, 0, .5, 1):
        for T_ in (BT, BL):
            h = T_.cast(p + sd[j] * wd * q + ns[j] * .05, -ns[j], .1)
            if h: need[j] = max(need[j], .05 - h[3] + .0022)
pts = pts + ns * need[:, None]; C = Cage(); i = C.grid(np.array([pts - sd * wd - ns * .004, pts - sd * wd + ns * .0022, pts + sd * wd + ns * .0022, pts + sd * wd - ns * .004]), 'strap', closed=False); C.crease(i[1], .8, False); C.crease(i[2], .8, False); st = part('Strap', C, 2, ref=[-.10, -.03, 1.22])
j = 4; p, n, s_ = pts[j] + ns[j] * .0025, ns[j], sd[j]; l = np.cross(s_, n); C = Cage(); q_ = lambda a, b, h: [p + s_ * a * x + l * b * y + n * h for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; i = C.grid([q_(.0190, .0150, -.002), q_(.0190, .0150, .0050), q_(.0125, .0085, .0050), q_(.0125, .0085, -.002)], 'stud'); [C.crease(i[r], .7) for r in range(4)]; [C.crease(i[:, c], .8, False) for c in range(4)]
cv = np.array(C.v); nn = normals(cv, C.f)
if nn[i[1]] @ n @ np.ones(4) < 0: C.f = [q[::-1] for q in C.f]
part('Buckle', C, 2, orient=False)
if '--pic' in sys.argv:
    import shot; nm = ['Skin', 'Eye.L', 'Eye.R', 'Breast', 'Discs', 'Girdle', 'Collar', 'Rivets', 'Pauldron.L', 'Pauldron.R', 'Bosses', 'Strap', 'Buckle']
    for l in (0, 1): shot.save(shot.vcat([shot.hcat([shot.small(shot.view(shot.parts(nm, l), shot.DIR[d], center=(0, -.03, 1.30), wide=.66, h=1300)) for d in g_]) for g_ in (('front', 'qr', 'q'), ('left', 'right', 'back'))]), W / f'tmp/shoulders{l}.png')
