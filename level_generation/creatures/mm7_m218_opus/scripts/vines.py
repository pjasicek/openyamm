"""The painted vines as lines on the bare skin, read from the native sprite (all views and poses). Before the freeze they keep the UV seams away (uv.py), later they are the guide for the paint
and the region mask. vines.py -> work/vines.npz (one value per skin triangle of the game mesh) and review/a2_vines.png."""
from shapes import *
# torso: (height, angle, half width), angle 0 front, 90 his left, 180 back. limbs: (share of the bone, angle, half width), 0 front, 90 outer side, 180 back; the same on both sides unless named.
G_, Y_, D_ = 'vine', 'yellow', 'dark'
TORSO = [(G_, [(1.425, 14, .009), (1.385, 4, .018), (1.35, 0, .020), (1.30, 5, .012), (1.22, 3, .015), (1.14, 2, .013), (1.08, 0, .012)]), (G_, [(1.35, 4, .008), (1.335, 28, .010), (1.30, 52, .012)]), (G_, [(1.24, 0, .009), (1.28, -28, .014), (1.30, -52, .010)]),
         (G_, [(1.20, 3, .009), (1.235, 30, .012), (1.23, 56, .009)]), (G_, [(1.08, 0, .010), (1.06, -40, .010), (1.05, -72, .022), (1.055, -92, .010)]), (G_, [(1.05, -72, .010), (1.02, -52, .012)]), (G_, [(1.08, 0, .010), (1.07, 32, .012), (1.10, 56, .024), (1.12, 72, .008)]), (Y_, [(1.055, 52, .010), (1.07, 64, .014)]),
         (G_, [(1.40, 168, .010), (1.33, 160, .028), (1.23, 158, .016), (1.14, 166, .015), (1.10, -170, .017), (1.07, -150, .010)]), (G_, [(1.14, 166, .010), (1.145, 138, .010)]), (G_, [(1.13, 172, .010), (1.17, -152, .017), (1.20, -138, .008)]), (Y_, [(1.30, -160, .018), (1.30, -148, .018)])]
UPPER = [(G_, [(.12, 120, .007), (.40, 92, .010), (.70, 66, .008), (1., 84, .010)]), (G_, [(.18, 40, .012), (.45, 48, .010), (.70, 66, .007)])]
THIGH = [(G_, [(.16, 74, .006), (.30, 52, .018), (.42, 42, .010), (.70, 48, .007), (.95, 60, .010)]), (G_, [(.34, 128, .017), (.60, 118, .007), (.92, 100, .008)])]
SHIN = [(G_, [(.10, 40, .008), (.26, 48, .014), (.42, 34, .006)])]
RINGS = [(D_, 'thigh', .36, .009), (G_, 'shin', .11, .007)]                       # all round: they cross any seam
SPOTS = [(Y_, 'thigh', .78, 8, .015, '.R'), (Y_, 'shin', .20, -15, .014, '.R'), (Y_, 'thigh', .62, 20, .012, '.L')]
def lay(K):
    """-> points on the skin (x y z), radius, kind, ring or not."""
    J = lambda n: np.asarray(K.J[n][0] if np.ndim(K.J[n]) > 1 else K.J[n]); out = []; leg = lambda s: K.f[((K.V[K.f][:, :, 0] * s > -.01).all(1)) & (K.V[K.f][:, :, 2] < .97).all(1) & (K.arm[K.f] < .1).all(1)]; arm = lambda s: K.f[(K.arm[K.f] > .5).all(1) & (K.V[K.f][:, :, 0] * s > 0).all(1)]
    def put(kind, O, D, r, f, ring=False): d = K.cast(O, D, f); g = np.isfinite(d); out.append((O[g] + D[g] * d[g][:, None], r[g], np.full(g.sum(), kind), np.full(g.sum(), ring)))
    def line(q, n=90): q = np.array(q, float); x = np.r_[0, np.cumsum(np.hypot(*(np.diff(q[:, :2], axis=0) / [np.ptp(q[:, 0]) + 1e-9, np.ptp(q[:, 1]) + 1e-9]).T))]; return PchipInterpolator(x, q)(np.linspace(0, x[-1], n))
    for k, q in TORSO: q = line(q); a = np.radians(q[:, 1]); put(k, np.stack([0 * a, np.interp(q[:, 0], [1., 1.3, 1.42], [.0, .02, .0]), q[:, 0]], -1), np.stack([np.sin(a), -np.cos(a), 0 * a], -1), q[:, 2], K.torso)
    for side, s in (('.L', 1), ('.R', -1)):
        B = dict(upper=(J('upperarm01' + side), J('lowerarm01' + side), arm(s)), thigh=(J('upperleg01' + side), J('lowerleg01' + side), leg(s)), shin=(J('lowerleg01' + side), J('foot' + side), leg(s)))
        def on(b, t, a): A, E, f = B[b]; ax = unit(E - A); fr = np.array([0, -1., 0]); fr = unit(fr - ax * (fr @ ax)); si = np.cross(fr, ax); si *= np.sign(si[0] * s) if b != 'upper' else np.sign(si @ [s, 0, 1.]); a = np.radians(a); return A + (E - A) * np.asarray(t)[:, None], np.cos(a)[:, None] * fr + np.sin(a)[:, None] * si, f
        for b, L in (('upper', UPPER), ('thigh', THIGH), ('shin', SHIN)):
            for k, q in L: q = line(q); O, D, f = on(b, q[:, 0], q[:, 1]); put(k, O, D, q[:, 2], f)
        for k, b, t, r in RINGS: a = np.arange(0, 360, 2.); O, D, f = on(b, t + .02 * np.sin(np.radians(a * 2)), a); put(k, O, D, 0 * a + r, f, True)
        for k, b, t, a, r, w in SPOTS:
            if w == side: O, D, f = on(b, [t], [a]); put(k, O, D, np.array([r]), f)
    return [np.concatenate(q) for q in zip(*out)]
def cover(X, L, only=None):
    """How far inside a painted mark each point lies, metres (negative outside), and which mark."""
    from scipy.spatial import cKDTree
    p, r, k, ring = L; b, w = np.full(len(X), -9.), np.full(len(X), '', object)
    for c in np.unique(r.round(3)):
        m = (r.round(3) == c) & (True if only is None else only); 
        if m.any(): d, i = cKDTree(p[m]).query(X); g = c - d; o = g > b; b[o] = g[o]; w[o] = k[m][i[o]]
    return b, w
if __name__ == '__main__':
    import preview; from PIL import Image
    K = Skin(); print(sorted(k for k in K.J if k.endswith('.L') and not k.startswith(('finger', 'meta', 'toe')))); L = lay(K); print(len(L[0]), 'points on the skin'); q = np.load(P / 'work/low.npz'); c = q['V'][q['F']].mean(1); g, _ = cover(c, L, ~L[3]); np.savez(P / 'work/vines.npz', near=g); print('triangles on a vine', int((g > 0).sum()), 'of', len(g))
    V, F, C, N = preview.scene(K, True)[:4]; C = C.copy(); n = len(K.f); g, w = cover(V[F[:n]].mean(1), L); bare = K.brief[F[:n]].mean(1) < 0
    for k, col in ((G_, (.10, .42, .10)), (Y_, (.80, .74, .08)), (D_, (.10, .09, .09))): C[:n][(g > 0) & (w == k) & bare] = col
    im = [np.asarray(fast.draw(V, F, C, a, 0, (0, 0, .90), 1.86, 1000, 2, N=N)) for a in (0, -45, -90, 180, 135, 90)]; Image.fromarray((np.hstack([i[:, 170:830] for i in im]) * 255).clip(0, 255).astype('u1')).save(P / 'review/a2_vines.png')
