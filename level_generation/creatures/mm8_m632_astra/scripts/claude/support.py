"""The left hand under the fore-stock: solves palm place, roll and all finger turns in the frame of the crossbow and writes work/claude/support.json (pose.py wears it while he holds the stock). support.py [picture]
The palm carries the wood from below, finger tips and thumb lie against its sides; nothing rises over the rail, where shaft (z 30 to 42) and string (z 34 to 38, sweeping y 64 to 202) pass."""
import sys, json
from pathlib import Path
_a = sys.argv; sys.argv = _a[:1]; _s = (Path(__file__).resolve().parent / 'fist.py').read_text().split("if np.linalg.det(v0[f]")[0]; exec(_s); sys.argv = _a      # the hand of fist.py: fk, cloud, depth
from multiprocessing import Pool
if np.linalg.det(v0[f] - v0.mean(0)).sum() < 0: f = f[:, ::-1]
ok = np.isin(bn, ['Stock', 'Ferrule', 'Rail']); Tb = bow[bf[ok[bf[:, 0]]]] ; b2 = a([(i, j, 9 - i - j) for i in range(10) for j in range(10 - i)]) / 9
if np.linalg.det(Tb[bn[bf[ok[bf[:, 0]]]][:, 0] == 'Stock'] - bow[bn == 'Stock'].mean(0)).sum() < 0: Tb = Tb[:, ::-1]
nn = np.cross(Tb[:, 1] - Tb[:, 0], Tb[:, 2] - Tb[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; Wc = np.einsum('bk,fkc->fbc', b2, Tb).reshape(-1, 3); Wn = np.repeat(nn, len(b2), 0); k_ = (Wc[:, 1] > 40) & (Wc[:, 1] < 340); Wc, Wn = Wc[k_], Wn[k_]; ys = np.linspace(100, 290, 60)
for sx, sz, nx, nz in [(x, z, *n) for n in ((1, 0), (-1, 0)) for x in [21. * n[0]] for z in np.linspace(-18, 18, 9)] + [(x, z, *n) for n in ((0, 1), (0, -1)) for z in [20.3 * n[1]] for x in np.linspace(-18, 18, 9)]: Wc = np.vstack([Wc, np.c_[0 * ys + sx, ys, 0 * ys + sz]]); Wn = np.vstack([Wn, np.tile([nx, 0., nz], (60, 1))])      # its long flat sides in fine steps
tree = cKDTree(Wc); sel = {i: np.flatnonzero(own_f == i) for i in range(16)}; v_, _ = fk({}); s_ = s
def rots(x):
    R = {}
    for i in range(1, 5): t0, t1 = x[3 + 2 * (i - 1):5 + 2 * (i - 1)]; R[i, 0], R[i, 1], R[i, 2] = rz(t0 * 40), rz(t1 * 40), rz(t1 * 24)
    R[0, 0] = rv(x[11:14]); hx = unit(np.cross(p0[2] - p0[1], p0[3] - p0[2] + [1e-3, 0, 0])); R[0, 1] = rv(hx * x[14]); R[0, 2] = rv(hx * x[15]); return R
def place(x, v): on = ry(105 + 40 * x[2]) @ rx(-90); h = a([20 * x[0], 187., -54 + 20 * x[1]]) + on @ a([48., -98., -34.]); return v @ on.T + h
def dist(c): d, i = tree.query(c); return np.where(d < 30, ((c - Wc[i]) * Wn[i]).sum(1), d), d
def parts_(x): v, M = fk(rots(x)); return place(x, v), M
CEIL = 26.; ROOT = np.flatnonzero(np.isin(own_f, (0, 1, 4, 7, 10, 13))); START = [-1.53, 1.72, .08, .64, .29, .27, .46, -.1, -.04, -.66, -.36, .63, .14, .37, -.25, .76]      # the best of 30 free starts
def cost(x, tell=False):
    v, _ = parts_(x); c = v[f].reshape(-1, 3); m = (v[f].mean(1)); al = np.vstack([v, m]); sg, d = dist(al); pen = np.maximum(0, -sg - 1.); pen = pen[d < 30]; k = (np.abs(al[:, 0]) < 60); high = np.maximum(0, al[k, 2] - CEIL)
    near = [np.sort(np.abs(dist(np.vstack([v[f[sel[3 * i + 3]]].mean(1)]))[0]))[:4].mean() for i in range(5)]; pal = np.sort(np.abs(dist(v[f[ROOT]].mean(1))[0]))[:14].mean(); tips = a([v[f[sel[3 * i + 3]]].mean((0, 1)) for i in range(5)])
    side = np.maximum(0, tips[1:, 0] + 24).sum() + max(0, 24 - tips[0, 0]); fl = a(x[3:11]); same = np.diff(fl[::2]) ** 2; same2 = np.diff(fl[1::2]) ** 2
    j = .5 * (pen ** 2).sum() ** .5 + .9 * (high ** 2).sum() ** .5 + .35 * sum(near) + 1.6 * pal + .25 * side + 3 * (same.sum() + same2.sum()) + .8 * (fl ** 2).sum() + 3 * np.linalg.norm(x[11:14]) + 1.2 * (x[14] ** 2 + x[15] ** 2) + 40 * max(0, .0 - x[2]) + 40 * max(0, x[2] - .55) + .3 * abs(x[0]) + 30 * max(0, np.linalg.norm(x[11:14]) - .75) + 30 * max(0, abs(x[14]) - .4) + 20 * max(0, tips[0, 1] - 300) + .06 * abs(tips[0, 1] - tips[1, 1])
    return (j, dict(deepest=round(float(-sg[d < 30].min()), 1), highest=round(float(al[k, 2].max()), 1), tips=np.round(near, 1).tolist(), palm=round(float(pal), 1))) if tell else j
def go(seed):
    g = np.random.default_rng(seed); x = a(START) + (seed > 0) * g.normal(0, .18, 16)
    for _ in range(5): r = minimize(cost, x, method='Powell', options=dict(maxiter=6, xtol=1e-2, ftol=1e-3)); x = r.x
    return r.fun, x
if __name__ == '__main__':
    with Pool(10) as p: B = sorted(p.map(go, range(30)), key=lambda t: t[0])
    print([round(q[0], 1) for q in B[:6]]); x = B[0][1]; print(cost(x, True), x.round(2)); json.dump(dict(at=[20 * x[0], -54 + 20 * x[1]], roll=105 + 40 * x[2], turns={f'{i}{j}': Rotation.from_matrix(m).as_rotvec().round(5).tolist() for (i, j), m in rots(x).items()}), open(P / 'work/claude/support.json', 'w'))
    if len(_a) > 1:
        from rast import view
        from PIL import Image
        tiles = []
        for q in B[:3]:
            v, _ = parts_(q[1]); V_ = np.vstack([v, bow]); F_ = np.vstack([f, bf + len(v)]); col = np.r_[np.tile([.62, .36, .25], (len(f), 1)), np.tile([.7, .65, .5], (len(bf), 1))]; tiles.append(np.hstack([view(V_ * [1, -1, 1], F_[:, ::-1], col, az=az, el=el, at=(0, -187, -10), size=300, res=380) for az, el in ((0, 0), (90, 10), (-90, 10), (0, 85), (0, -80), (40, 35))]))
        Image.fromarray((np.clip(np.vstack(tiles), 0, 1) * 255).astype('u1')).save(_a[1])
