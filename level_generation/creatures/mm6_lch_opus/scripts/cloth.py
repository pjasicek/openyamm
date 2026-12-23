"""Step 1d: torn robe remains. cloth.py loin|sleeve.L|sleeve.R -> work/k_<name>.npz: position-based cloth in plain numpy. The sheet is a grid
(column u around the body, row v = share of the ragged length), gathered at the top, falls on the bones, and the same grid gives the
fine sheet (_v _f) and a clean low one with corners exactly on the torn points (_lv _lf)."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
import skel
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; J = skel.J; unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rag(n, seed, w, d):
    """Torn hem on 0..1: corner positions and the share of the length that is left there: point, notch, point, notch."""
    r = np.random.default_rng(seed); x = np.cumsum(np.r_[0, r.uniform(.6, 1.4, n)]); x = x[:-1] / x[-1]; X, Y = [], []
    for i in range(n): x1 = x[i + 1] if i + 1 < n else 1.; deep = r.random() < .3; X += [x[i], x[i] + (x1 - x[i]) * r.uniform(.35, .68)]; Y += [1 - r.uniform(*d) * (1.5 if deep else 1), 1 - r.uniform(0, w)]
    return np.array(X), np.array(Y)
def per(x, X, Y): return np.interp(np.asarray(x) % 1, np.r_[X, X[0] + 1], np.r_[Y, Y[0]])
def simulate(pos, rest, pin, grav, coll, steps=520, it=9, bend=.10, lift=None):
    """pos (R,S,3), closed in S; rest (R,S,3): flat cloth coordinates for the lengths."""
    R, S = pos.shape[:2]; x = pos.reshape(-1, 3).copy(); xo = x.copy(); ID = np.arange(R * S).reshape(R, S); circ = rest[0, -1, 0] + rest[0, 1, 0]; B = []
    def add(a, b, k):
        d = rest.reshape(-1, 3)[a] - rest.reshape(-1, 3)[b]; d[:, 0] = (d[:, 0] + circ / 2) % circ - circ / 2; L = np.linalg.norm(d, axis=1)
        order = np.zeros(len(a), int)                      # colour the links so that no point is moved twice in one batch
        r_, c_ = np.divmod(a, S); rb, cb = np.divmod(b, S); dr = np.abs(rb - r_); st = 2 * max(1, dr.max()) if dr.max() else 0
        if dr.max(): order = (np.minimum(r_, rb) // dr.max()) % 2
        else: q = (cb - c_) % S; order = (c_ // q[0]) % 2; order[c_ >= S - S % (2 * q[0])] = 2 + (c_[c_ >= S - S % (2 * q[0])] % 3)
        for o in np.unique(order): m = order == o; w = np.c_[~PF[a[m]], ~PF[b[m]]].astype(float); s = w.sum(1); w = w / np.maximum(s, 1)[:, None]; B.append((a[m], b[m], L[m], w * k, k))
    PF = pin.reshape(-1); r1 = lambda A, dc: np.roll(A, -dc, 1)
    for _ in (0,): add(ID.ravel(), r1(ID, 1).ravel(), 1.); add(ID[:-1].ravel(), ID[1:].ravel(), 1.); add(ID[:-1].ravel(), r1(ID, 1)[1:].ravel(), .5); add(r1(ID, 1)[:-1].ravel(), ID[1:].ravel(), .5); add(ID.ravel(), r1(ID, 2).ravel(), bend); add(ID[:-2].ravel(), ID[2:].ravel(), bend * 1.3); add(ID.ravel(), r1(ID, 4).ravel(), bend * .35)
    dt = 1 / 90; g = np.asarray(grav) * dt * dt; X0 = x.copy()
    for s in range(steps):
        damp = .985 if s < steps * .55 else .93; v = (x - xo) * damp; v *= np.minimum(1, .006 / (np.linalg.norm(v, axis=1) + 1e-9))[:, None]; xo = x.copy(); x = np.where(PF[:, None], X0, x + v + g)
        for _ in range(it):
            for a, b, L, w, k in B:
                d = x[a] - x[b]; l = np.sqrt((d * d).sum(1)) + 1e-9; c = ((l - L) / l)
                if k < .4: c = np.minimum(c, 0)            # bending: only holds the sheet open, never pulls
                d *= c[:, None]; x[a] -= d * w[:, :1]; x[b] += d * w[:, 1:]
            x = np.where(PF[:, None], X0, coll(x))
    return x.reshape(R, S, 3)
def out(name, x, U, cut, seed, low, D, wear=.0010):
    """Fine sheet: resampled four times finer with weave wrinkles and a frayed edge; low sheet: columns at the torn corners."""
    R, S = x.shape[:2]; X, Y = cut; r = np.random.default_rng(seed); e = np.concatenate([x[:, -3:], x, x[:, :4]], 1); smp = lambda v, u: np.stack([map_coordinates(e[..., i], [np.broadcast_to(v, np.shape(u)) * (R - 1), (np.asarray(u) % 1) * S + 3], order=3, mode='nearest') for i in range(3)], -1)
    n, m = S * 4, R * 4; u = np.arange(n) / n; v = np.linspace(0, 1, m)[:, None]; fr = np.interp(u, np.linspace(0, 1, 260), r.uniform(0, .05, 260)); g = smp(v * (1 - fr), np.broadcast_to(u, (m, n))); nr = np.cross(np.roll(g, -1, 1) - np.roll(g, 1, 1), np.gradient(g, axis=0)); nr = unit(nr); wr = gaussian_filter(r.normal(0, 1, (m, n)), (7, 2.2), mode=('nearest', 'wrap')); wr2 = gaussian_filter(r.normal(0, 1, (m, n)), (2.5, 5), mode=('nearest', 'wrap')); g = g + nr * ((wr / wr.std()) * wear + (wr2 / wr2.std()) * wear * .55)[..., None]
    I = np.arange(m * n).reshape(m, n); q = np.stack([I[:-1], np.roll(I, -1, 1)[:-1], np.roll(I, -1, 1)[1:], I[1:]], -1).reshape(m - 1, n, 4); keep = np.ones((m - 1, n), bool)
    for _ in range(D): a, b = r.integers(int(m * .35), int(m * .8)), r.integers(0, n); rr, cc = np.ogrid[:m - 1, :n]; dc = np.minimum(np.abs(cc - b), n - np.abs(cc - b)); keep &= ~(((rr - a) / r.uniform(3, 8)) ** 2 + (dc / r.uniform(1.6, 4.)) ** 2 < 1)
    vs = np.array(low); uu = np.sort(X % 1); k = len(uu); L = np.concatenate([smp(np.full(k, vv), uu)[None] for vv in vs]); I = np.arange(len(vs) * k).reshape(len(vs), k); f = []
    for i in range(len(vs) - 1):
        for j in range(k):
            a, b, c, d = I[i, j], I[i, (j + 1) % k], I[i + 1, (j + 1) % k], I[i + 1, j]; p = L.reshape(-1, 3); f += [(a, b, c), (a, c, d)] if np.linalg.norm(p[a] - p[c]) < np.linalg.norm(p[b] - p[d]) else [(a, b, d), (b, c, d)]
    f = np.array(f); q = q[keep]; c0 = g.reshape(-1, 3).mean(0); ax_ = unit(x[-1].mean(0) - x[0].mean(0)); rel = g.reshape(-1, 3)[q].mean(1) - x[0].mean(0); rel -= np.outer(rel @ ax_, ax_); P_ = g.reshape(-1, 3); nn = np.cross(P_[q[:, 2]] - P_[q[:, 0]], P_[q[:, 3]] - P_[q[:, 1]]); flip = (nn * rel).sum() < 0
    print(name, 'fine', len(q), 'low', len(f), 'z', P_[:, 2].min().round(3)); return {name + '_v': P_, name + '_f': q[:, ::-1] if flip else q, name + '_lv': L.reshape(-1, 3), name + '_lf': f[:, ::-1] if flip else f}
OUT = {}; NMS = []
def strip(name, side, y0, half, L, tips, seed, folds, lean=.0):
    """A torn strip that hangs from the belt between the thighs: side -1 front, 1 back; half = half width at the belt; tips = [(place 0..1, share of L)]
    alternating point, notch, point; gathered folds that die out downwards, frayed ends of unequal length, small holes."""
    r = np.random.default_rng(seed); X, Y = np.array(tips).T; M, N = 88, 76; ph = r.uniform(0, 6, 4)
    def at(u, v):
        ln = np.interp(u, X, Y); w = half * (1 - .30 * ss(0, .55, v) - .10 * v) * (1 + .05 * np.sin(5 * v + ph[0])); x = (2 * u - 1) * w + .008 * np.sin(3.1 * v + ph[1]) * v; z = 1.008 - v * ln * L; am = .0055 + .0045 * v
        d = am * np.sin(u * 2 * math.pi * folds + ph[2] + .6 * v) + .0025 * np.sin(u * 2 * math.pi * folds * 2.3 + ph[3]) + .020 * (np.abs(2 * u - 1) ** 2) * (1 - .6 * v); return np.stack([x, y0 + side * (d * 1. - .020 * (np.abs(2 * u - 1) ** 2) * 2 * (1 - .6 * v) + lean * v), z], -1)
    u, v = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, M)); fr = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, 130), r.uniform(0, .045, 130)); ed = np.interp(v[:, 0], np.linspace(0, 1, 60), r.uniform(0, .05, 60))[:, None]; ed2 = np.interp(v[:, 0], np.linspace(0, 1, 60), r.uniform(0, .05, 60))[:, None]; g = at(ed + u * (1 - ed - ed2), v * (1 - fr)); nr = unit(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))); wr = gaussian_filter(r.normal(0, 1, (M, N)), (7, 2.)); w2 = gaussian_filter(r.normal(0, 1, (M, N)), (2.5, 4)); g = g + nr * (wr / wr.std() * .0011 + w2 / w2.std() * .0006)[..., None]
    I = np.arange(M * N).reshape(M, N); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1); keep = np.ones(q.shape[:2], bool)
    for _ in range(5): a, b = r.integers(int(M * .35), int(M * .8)), r.integers(8, N - 8); rr, cc = np.ogrid[:M - 1, :N - 1]; keep &= ~(((rr - a) / r.uniform(3, 7)) ** 2 + ((cc - b) / r.uniform(1.2, 2.6)) ** 2 < 1)
    lu, lv = np.meshgrid(X, np.array([0, .24, .50, .76, 1.])); lo = at(lu, lv); J_ = np.arange(lo[..., 0].size).reshape(lo.shape[:2]); f = []
    for i in range(J_.shape[0] - 1):
        for j in range(J_.shape[1] - 1): a, b, c, d = J_[i, j], J_[i, j + 1], J_[i + 1, j + 1], J_[i + 1, j]; p = lo.reshape(-1, 3); f += [(a, b, c), (a, c, d)] if np.linalg.norm(p[a] - p[c]) < np.linalg.norm(p[b] - p[d]) else [(a, b, d), (b, c, d)]
    f = np.array(f); q = q[keep].reshape(-1, 4); p = lo.reshape(-1, 3); fl = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])[:, 1].sum() * side < 0; h = g.reshape(-1, 3); fh = np.cross(h[q[:, 2]] - h[q[:, 0]], h[q[:, 3]] - h[q[:, 1]])[:, 1].sum() * side < 0
    print(name, 'fine', len(q), 'low', len(f), 'z', h[:, 2].min().round(3), 'x', np.abs(h[:, 0]).max().round(3)); OUT.update({name + '_v': h, name + '_f': q[:, ::-1] if fh else q, name + '_lv': p, name + '_lf': f[:, ::-1] if fl else f}); NMS.append(name)
if which == 'strips':
    strip('Cloth.front', -1, -.101, .084, .345, [(0, .50), (.14, .42), (.24, .72), (.36, .60), (.52, 1.0), (.66, .70), (.76, .84), (.88, .52), (1, .58)], 5, 2.5)
    strip('Cloth.front2', -1, -.088, .070, .300, [(0, .60), (.18, .90), (.34, .66), (.55, .74), (.78, 1.0), (1, .66)], 17, 2., .004)
    strip('Cloth.back', 1, .117, .082, .360, [(0, .56), (.16, .74), (.28, .55), (.45, 1.0), (.60, .72), (.74, .90), (.86, .50), (1, .44)], 29, 2.5)
    strip('Cloth.back2', 1, .104, .070, .300, [(0, .70), (.22, 1.0), (.42, .62), (.62, .84), (.82, .60), (1, .80)], 41, 2., .004)
elif which == 'loin':      # the first version, a whole skirt: not used
    C = np.array([0, .018, 0]); caps = [(J['hip'] * [k, 1, 1], J['knee'] * [k, 1, 1], .034, .046) for k in (1, -1)]
    # two strips hang in front and behind as in the sprite, the thigh bones stay bare; torn points crowd there, not on the hips
    def layer(name, rad, z0, seed, n, LF, LB, LS, S, R, d, low, holes, inner=None):
        X, Y = rag(n, seed, .10, d); X = X - .55 * np.sin(4 * math.pi * X) / (4 * math.pi); U = np.arange(S) / S; th = 2 * math.pi * U; fr = np.cos(th); L = np.where(fr > 0, LS + (LF - LS) * ss(.70, .985, fr) ** .8, LS + (LB - LS) * ss(.68, .985, -fr) ** .8) * per(U, X, Y); rx, ryf, ryb = .121 + rad, .105 + rad, .086 + rad; v = np.linspace(0, 1, R)[:, None]; pl = .0085 * np.sin(th * 13 + seed) + .0040 * np.sin(th * 21 + 2 * seed); ry = np.where(fr > 0, ryf, ryb)
        flare = 1 + .16 * v; pos = np.stack([(rx * flare + pl * (.5 + v)) * np.sin(th), C[1] - (ry * flare + pl * (.5 + v)) * fr, z0 - v * L], -1); circ = np.linalg.norm(np.diff(np.r_[pos[0], pos[0][:1]], axis=0), axis=1).sum() * 1.20; rest = np.stack([np.broadcast_to(U * circ, (R, S)), v * L, 0 * v * L], -1); pin = np.zeros((R, S), bool); pin[:2] = True
        def coll(x):
            for a, b, ra, rb in caps:
                ab = b - a; s = np.clip((x - a) @ ab / (ab @ ab), 0, 1); e = x - a - s[:, None] * ab; l = np.linalg.norm(e, axis=1); r = ra + (rb - ra) * s; m = l < r; x[m] += e[m] / l[m, None] * (r - l)[m, None]
            h = (x - C)[:, :2]; q = np.sqrt((h[:, 0] / (rx * .985)) ** 2 + (h[:, 1] / (np.where(h[:, 1] < 0, ryf, ryb) * .985)) ** 2) + 1e-9; m = (q < 1) & (x[:, 2] > z0 - .30); x[m, :2] = C[:2] + h[m] * ((1 - .5 * ss(z0 - .1, z0 - .3, x[m, 2]) * (1 - q[m])) / q[m])[:, None] if False else np.where((x[m, 2] > z0 - .06)[:, None], C[:2] + h[m] / q[m, None], x[m, :2])
            if inner is not None:                          # stays outside the layer below
                th_ = np.arctan2(x[:, 0], -(x[:, 1] - C[1])) % (2 * np.pi); rr = np.linalg.norm(h, axis=1); need = map_coordinates(inner, [np.clip((z0 - x[:, 2]) / .45, 0, 1) * (inner.shape[0] - 1), th_ / (2 * np.pi) * inner.shape[1]], order=1, mode='grid-wrap') + .006; m = rr < need; x[m, :2] = C[:2] + h[m] * (need / rr)[m, None]
            return x
        x = simulate(pos, rest, pin, (0, 0, -9.8), coll); OUT.update(out(name, x, U, (X, Y), seed, low, holes, holes and .0010)); NMS.append(name); return x
    xi = layer('Cloth.inner', -.012, 1.006, 17, 11, .345, .385, .018, 150, 30, (.16, .36), (0, .22, .45, .68, .86, 1), 8)
    A = np.zeros((24, 72)); w = np.zeros_like(A); q = xi.reshape(-1, 3); a = ((np.arctan2(q[:, 0], -(q[:, 1] - C[1])) % (2 * np.pi)) / (2 * np.pi) * 72).astype(int) % 72; b = np.clip((1.012 - q[:, 2]) / .45 * 23, 0, 23).round().astype(int); np.maximum.at(A, (b, a), np.linalg.norm((q - C)[:, :2], axis=1)); A = np.maximum(A, np.maximum(np.roll(A, 1, 1), np.roll(A, -1, 1)))
    layer('Cloth.outer', .002, 1.012, 5, 13, .370, .350, .021, 160, 30, (.12, .34), (0, .2, .42, .64, .84, 1), 9, A)
else:
    seed = 31 if which.endswith('L') else 44; s, e = J['shoulder'], J['elbow']; d = unit(e - s); y = unit(np.array([0, 1., 0]) - d * d[1]); xx = np.cross(y, d); xx = xx * np.sign(xx[0]); g = d * 7.0 + np.array([0, 0, -5.0])
    for name, ra, sd, L0, n, dd, low in (('Sleeve.inner', .044, seed + 7, .235, 7, (.20, .45), (0, .33, .68, 1)), ('Sleeve.outer', .054, seed, .200, 8, (.18, .45), (0, .33, .68, 1))):
        S, R = 84, 22; X, Y = rag(n, sd, .12, dd); U = np.arange(S) / S; th = 2 * math.pi * U; L = L0 * per(U, X, Y); v = np.linspace(0, 1, R)[:, None]; pl = .0055 * np.sin(th * 9 + sd) + .003 * np.sin(th * 14 + sd * 2); r = ra * (1 + .12 * v) + pl * (.5 + v); pos = s + d * .020 + np.outer(np.cos(th), xx)[None] * r[..., None] + np.outer(np.sin(th), y)[None] * r[..., None] * 1.08 + d * (v * L)[..., None]; circ = np.linalg.norm(np.diff(np.r_[pos[0], pos[0][:1]], axis=0), axis=1).sum() * 1.18; rest = np.stack([np.broadcast_to(U * circ, (R, S)), v * L, 0 * v * L], -1); pin = np.zeros((R, S), bool); pin[:2] = True; rad = .030 if 'inner' in name else .037
        def coll(x):
            h = x - s; h = h - np.outer(h @ d, d); l = np.linalg.norm(h, axis=1); m = l < rad; x[m] += h[m] / l[m, None] * (rad - l[m])[:, None]; return x
        x = simulate(pos, rest, pin, g, coll, 420); OUT.update(out(name, x, U, (X, Y), sd, low, 3)); NMS.append(name)
np.savez_compressed(P / f'work/k_{which}.npz', names=np.array(NMS), **OUT)
