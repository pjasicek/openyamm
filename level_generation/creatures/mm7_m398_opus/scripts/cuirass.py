"""Step 1c: the cuirass: dented steel barrel that stands off the bones, thick rolled gold rims, a real diagonal gash below the breast and a smaller hole lower at his right,
seam down the back, two wounds where the arrows sit. Units inside: sprite pixels (x to his left, f forward, h above the waist). Plate = outer sheet, inner sheet, closed edges."""
from geo import *; from sdf import *; import skel
OUT = Parts('cuirass'); U = skel.U; rng = np.random.default_rng(7); H = .30
from barrel import *
G1 = np.array([(-11.2, 29.2), (-8.2, 26.6), (-4, 22.4), (1.5, 18.8), (6.5, 16.6), (11.2, 16.0)]); W1 = np.array([.3, 2.1, 3.6, 3.9, 2.6, .3])               # the gash: centre line (x, h) and half width
G2 = np.array([(-11.6, 7.2), (-8.6, 5.6), (-5.4, 3.4), (-3.0, 2.6)]); W2 = np.array([.3, 1.9, 2.1, .3])
def cutline(L, w, seed, amp):
    """Two functions of (x, h): the smooth distance to the hole for the bent lips, and the torn outline for the cut (teeth of random length on both sides)."""
    from scipy.spatial import cKDTree
    s = spline(np.c_[L, w], 900); tr = cKDTree(s[:, :2]); r = np.random.default_rng(seed); n = int(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1).sum() / 1.15); kn = np.sort(np.r_[0, r.uniform(0, 1, n), 1]); val = r.uniform(-1, 1, (2, len(kn))) * np.where(np.arange(len(kn)) % 2, 1, -.6); tn = np.gradient(s[:, :2], axis=0)
    def smooth(x, h): d, i = tr.query(np.stack([x, h], -1)); return d - s[i, 2]
    def torn(x, h):
        d, i = tr.query(np.stack([x, h], -1)); a = s[i, 2]; side = ((x - s[i, 0]) * tn[i, 1] - (h - s[i, 1]) * tn[i, 0] > 0).astype(int); t = i / 899; k = np.where(side, np.interp(t, kn, val[0]), np.interp(t, kn, val[1])); return d - a - amp * k * np.minimum(a / 1.5, 1)
    return smooth, torn
(gashS, gash), (holeS, hole) = cutline(G1, W1, 5, 1.0), cutline(G2, W2, 9, .8); ARROW = {'high': (7.6, 32.0), 'flank': (-9.6, 10.6)}
def wound(x, h, c, r, seed): a = np.arctan2(h - c[1], x - c[0]); return np.hypot(x - c[0], h - c[1]) - r * (1 + .28 * np.sin(3 * a + seed) + .18 * np.sin(5 * a + 2 * seed))
ARM = closed([(-3, 45.2), (5.5, 43.2), (12.6, 35.0), (11.9, 25.0), (3, 20.8), (-8.0, 20.2), (-12.6, 28.5), (-9.6, 40.5)], 70)
def bottom(x, f): fr = -3.9 + 4.4 * np.minimum(np.abs(x) / 14.5, 1.2) ** 1.7; return np.where(f > 0, fr, 0) * np.clip(f / 6, 0, 1) + (-1.2 + .012 * x * x * .5) * (1 - np.clip(f / 6, 0, 1))
def fill(v, f):
    """Closes tiny pin holes in the sheet, so only the meant openings stay."""
    for l in loops(f):
        if len(l) < 30: c = len(v); v = np.vstack([v, v[l].mean(0)]); f = np.concatenate([f, [(l[(i + 1) % len(l)], l[i], c) for i in range(len(l))]])
    return v, f
def shape(detail):
    F = Field((-22, -20, -12), (22, 20, 51), H if detail else .42); F.d[:] = 5
    X, Y, Z = np.meshgrid(*F.ax, indexing='ij'); f = Y; d = body(X, f, Z).astype('f4')
    fr = (f > 0).astype(float)
    for k in (1, -1): d -= fr * 1.55 * np.exp(-(((X - k * 7.0) / 5.0) ** 2 + ((Z - 30.5) / 5.6) ** 2) ** 1.25)                                   # the two halves of the breast
    d += fr * 1.0 * np.exp(-(X / 1.5) ** 2) * ss(15, 24, Z) * ss(41, 35, Z); d += fr * .7 * np.exp(-((Z - 23.6) / 2.0) ** 2) * (np.abs(X) < 14)                 # groove between them and the step below
    bk = 1 - fr; d += bk * 1.25 * np.exp(-(X / 1.1) ** 2) * ss(-2, 3, Z) * ss(47, 42, Z); [d.__isub__(bk * .9 * np.exp(-(((X - k * 6.6) / 4.4) ** 2 + ((Z - 31) / 8) ** 2) ** 1.2)) for k in (1, -1)]       # seam and shoulder blades
    for x, h, r, a, side in ((8.6, 31, 3.2, 1.5, 1), (-3.2, 11.5, 4.2, 1.2, 1), (10.8, 8.4, 3.8, 1.3, 1), (4.5, -.5, 3.2, .8, 1), (-13.0, 14.5, 3.4, 1.0, 1), (-8.2, 21, 3.6, 1.2, 0), (9.6, 18.5, 4.0, 1.4, 0), (4.8, 6, 3.4, 1.0, 0), (-6.8, 38, 3, .9, 0), (12.5, 27, 3.0, .8, 0)): d += (fr if side else bk) * a * np.exp(-(((X - x) / r) ** 2 + ((Z - h) / r) ** 2))         # dents
    d += (.34 * lattice(F.ax, 7.0, 3) + .20 * lattice(F.ax, 3.6, 4) + (.07 * lattice(F.ax, 1.3, 5) if detail else 0)).astype('f4')
    e1, e2 = gashS(X[:, 0, :], Z[:, 0, :])[:, None, :], holeS(X[:, 0, :], Z[:, 0, :])[:, None, :]; up = np.sign(Z[:, 0, :] - np.interp(X[:, 0, :], G1[:, 0], G1[:, 1]))[:, None, :]
    lip = lambda e, w: np.exp(-(np.maximum(e, 0) / w) ** 2); d -= fr * (.95 * lip(e1, 1.0) * np.where(up > 0, .9, -.15) * (1 + .5 * np.sin(X * 1.7)) - 1.15 * lip(e1, 2.6) * np.where(up > 0, .25, 1)); d -= fr * (.75 * lip(e2, .8) - 1.0 * lip(e2, 2.2))         # upper lip bent out, lower beaten in
    for k, c in ARROW.items(): e = wound(X[:, 0, :], Z[:, 0, :], c, 1.55 if k == 'high' else 1.8, 1.)[:, None, :]; d -= bk * (.70 * lip(e, .7) - .85 * lip(e, 2.0))
    if detail:
        for q in ([(-6, 8), (-2, 12), (1, 13.5)], [(5, 24), (9, 27), (13, 27.5)], [(-11, 33), (-7, 36), (-4, 36.5)], [(12, 12), (8, 9.5), (6, 6)], [(-14, 22), (-11, 18.5), (-10, 14)], [(2, -3), (6, -1), (10, 3)]):       # scratches from blades
            s = spline(np.c_[q, [0] * len(q)], 24); m = np.min(np.hypot(X[:, 0, :, None] - s[:, 0], Z[:, 0, :, None] - s[:, 1]), -1)[:, None, :]; d += fr * .38 * np.exp(-(m / .26) ** 2)
    F.d = d.astype('f4'); v, q = F.mesh(); q = tri(q); g = np.minimum(np.where(v[:, 1] > 3, np.minimum(gash(v[:, 0], v[:, 2]), hole(v[:, 0], v[:, 2])), 9), np.where(v[:, 1] < -3, np.minimum(wound(v[:, 0], v[:, 2], ARROW['high'], 1.55, 1.), wound(v[:, 0], v[:, 2], ARROW['flank'], 1.8, 1.)), 9))
    neck = np.where(v[:, 2] > 33, (np.hypot(v[:, 0] / 10.3, (v[:, 1] - .75) / 11.0) - 1) * 10.5, 9); arm = np.where(np.abs(v[:, 0]) > 8, poly2(ARM, v[:, 1], v[:, 2]), 9); bot = v[:, 2] - bottom(v[:, 0], v[:, 1]); v, q = biggest(*clip(v, q, np.minimum.reduce([g, neck, arm, bot]))); return (v, q) if detail else fill(v, q)
def world(v): return np.c_[v[:, 0] * U, -v[:, 1] * U, (v[:, 2] + skel.WAIST) * U]
def turn(m): return m[0], m[1][:, ::-1]                      # f runs forward = -y: the winding turns over
hv, hf = shape(True); (hv, hf), _ = thick(hv, hf, .55); lv, lf = shape(False)
def near(v): return np.minimum(np.where(v[:, 1] > 3, np.minimum(gash(v[:, 0], v[:, 2]), hole(v[:, 0], v[:, 2])), 9), np.where(v[:, 1] < -3, np.minimum(np.hypot(v[:, 0] - 7.6, v[:, 2] - 32), np.hypot(v[:, 0] + 9.6, v[:, 2] - 10.6)), 9))
q = .28 + .72 * np.exp(-(np.maximum(near(lv), 0) / 2.4) ** 2); N = int(dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('n', 760)); rim = [smooth_loop(lv[l], 160, 6) for l in loops(lf)]; print('borders', [(len(l), lv[l].mean(0).round(1).tolist()) for l in loops(lf)]); sv, sf = thin(lv, lf, N, q, border=6, planar=False)
# plate: outer sheet, a coarser sheet inside, and the thickness of the steel only where a hole shows it
l2, f2 = fill(*biggest(*clip(lv, lf, near(lv) - .25))); iv, jf = thin(l2, f2, 330, .3 + .7 * np.exp(-(np.maximum(near(l2) - .25, 0) / 1.5) ** 2), border=4, planar=False); iv = iv - normals(iv, jf) * .85; e = edges1(sf); nm = normals(sv, sf); m_ = (sv[e[:, 0]] + sv[e[:, 1]]) / 2; e = e[near(m_) < 1.0]; k = len(sv); gr = np.stack([near(sv + np.array(o) * .15) - near(sv - np.array(o) * .15) for o in ((1, 0, 0), (0, 0, 1))], 1); gr = unit(gr); lip = sv - nm * .95 + np.c_[gr[:, 0], 0 * gr[:, 0], gr[:, 1]] * .55      # the lip runs back under the lining, whose holes are wider
st = np.concatenate([np.c_[e[:, 1], e[:, 0], e[:, 0] + k], np.c_[e[:, 1], e[:, 0] + k, e[:, 1] + k]]); L_ = clean(np.vstack([sv, lip]), st)
OUT.add('Cuirass.plate', turn((world(hv), hf)), turn((world(sv), sf))); OUT.add('Cuirass.lip', *[turn((world(L_[0]), L_[1]))] * 2); OUT.add('Lining.cuirass', *[turn((world(iv), jf[:, ::-1]))] * 2)
def is_(l, c): return np.linalg.norm(l.mean(0) - np.array(c, float))
names = [('Rim.neck', (0, 1, 44), 1.95, 6, 24), ('Rim.arm.L', (15, 0, 33), 1.90, 6, 24), ('Rim.arm.R', (-15, 0, 33), 1.90, 6, 24), ('Rim.waist', (0, 1, -1), 1.75, 6, 24)]
for n, c, r, m, k in names:
    l = min(rim, key=lambda l: is_(l, c)); l = smooth_loop(l, 120, 14); G = Field(l.min(0) - 3, l.max(0) + 3, .22); G.d[:] = 5; s = np.vstack([l, l[:1]]); G.d = np.minimum(G.d, tube(s[::2] if len(s) % 2 else s, r).fn(G.ax[0][:, None, None], G.ax[1][None, :, None], G.ax[2][None, None, :]).astype('f4')); G.noise(.10, 2.2, 3).noise(.05, .8, 4); v, f = G.mesh(); b = band(l, r, m, k); OUT.add(n, turn((world(v), tri(f))), turn((world(b[0]), b[1])))
json.dump({k: v for k, v in ARROW.items()}, open(P / 'work/arrow_px.json', 'w')); OUT.save()
