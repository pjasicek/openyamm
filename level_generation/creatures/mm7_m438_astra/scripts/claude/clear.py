"""clear.py <glb> [glb ...]: every clip, every 30th of a second, posed new mesh: arms inside the trunk, hand/forearm/club to the head, club inside the body, wound patches through the trousers, corpse and feet against the floor. All numbers in MILLIMETRES (until 27 December 2026 this table printed centimetres and was read as millimetres).
Patches through the cloth: corner points only, limit 25 mm; clothgate.py is the gate for that."""
from strip import *
from bvh import Tree
part = B['part']; F = B['f'].astype(int); own = lambda *n: np.isin(part, n); fac = lambda *n: F[own(*n)[F].all(1)]
SK = Tree; idxs = lambda f: np.unique(f)
def depth(X, f, q, lim=120.):
    """How far points q lie behind the surface f (mm, positive = inside), only where the nearest point is a face, not an open edge."""
    d, i, c, w, _ = Tree(X, f).near(q, lim); ok = d < lim * .99; i = np.where(ok, i, 0); fn = unit(np.cross(X[f[i, 1]] - X[f[i, 0]], X[f[i, 2]] - X[f[i, 0]])); h = ((q - c) * fn).sum(1); face = np.abs(h) > .9 * d; return np.where(ok & (h < 0) & face, -h, 0), d
bz = BV[:, 2]; larm = np.flatnonzero(own('L arm') & (bz < 1330)); rarm = np.flatnonzero(own('R arm', 'Stump') & (bz < 1330)); hand = np.flatnonzero(own('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4') | (own('L arm') & (bz < 1210))); wo = np.flatnonzero(own('Wounds'))
tor, sk, legs = fac('Torso'), fac('Skull', 'Band'), fac('Seat', 'L trouser', 'R trouser'); low = np.flatnonzero(own('L foot', 'R foot', 'L heel', 'R heel', 'L toes', 'R toes'))
for g in sys.argv[1:]:
    g_ = G('', g); print(Path(g).parent.name, Path(g).stem, '\n mm\n clip       L arm in trunk  R arm in trunk  hand+forearm to head  club to head  club in body  patch through cloth  lowest foot  lowest point')
    for a in g_.j['animations']:
        c = a['name']; t, M, Sw = mats(g_, c); ks = np.unique([np.abs(t - x).argmin() for x in np.arange(0, t[-1] + 1e-4, 1 / 30)]); R = []
        if c in ('Walking', 'Running'): continue
        for k in ks:
            X, C_ = posed(M[k], Sw[k])[0][0], posed(M[k], Sw[k])[1][0]; R.append([depth(X, tor, X[larm])[0].max(), depth(X, tor, X[rarm])[0].max(), depth(X, sk, X[hand], 900.)[1].min(), depth(X, sk, C_, 900.)[1].min(), max(depth(X, tor, C_)[0].max(), depth(X, legs, C_)[0].max()), 0, X[low, 2].min(), X[:, 2].min()]); q = depth(X, legs, X[wo], 60.); T_ = Tree(X, legs); d, i, cc, w, _ = T_.near(X[wo], 60.); fn = unit(np.cross(X[legs[i, 1]] - X[legs[i, 0]], X[legs[i, 2]] - X[legs[i, 0]])); h = ((X[wo] - cc) * fn).sum(1); R[-1][5] = np.where((d < 25) & (np.abs(h) > .9 * d), h, 0).max()
        R = np.array(R); f = lambda j, m: f'{getattr(R[:, j], m)():6.1f} at f{getattr(R[:, j], "arg" + m)():<3d}'; print(f' {c:9s} ', f(0, 'max'), ' ', f(1, 'max'), ' ', f(2, 'min'), '     ', f(3, 'min'), f(4, 'max'), '  ', f(5, 'max'), '   ', f(6, 'min'), ' ', f(7, 'min'))
