"""One closed surface round several overlapping closed meshes: signed distances on a grid, smooth union, surface nets."""
from geo import *
from scipy.ndimage import binary_fill_holes, distance_transform_edt, gaussian_filter, label
def field(parts, h, pad=.006, lim=.02):
    lo = np.min([v.min(0) for v, _ in parts], 0) - pad; hi = np.max([v.max(0) for v, _ in parts], 0) + pad; n = np.ceil((hi - lo) / h).astype(int) + 1; X = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * h + lo; D_ = np.full(n, lim)
    for v, f in parts:
        a = np.maximum(((v.min(0) - .012 - lo) / h).astype(int), 0); b = np.minimum(((v.max(0) + .012 - lo) / h).astype(int) + 1, n); s = tuple(slice(p, q) for p, q in zip(a, b)); T = Tree(v, tri(f if isinstance(f, np.ndarray) else f)); q = X[s].reshape(-1, 3); d = np.minimum(T.near(q, lim)[0], lim); near = np.nonzero(d < lim * .98)[0]; ins = np.zeros(len(q), bool); ins[near] = T.inside(q[near]); D_[s] = np.minimum(D_[s], np.where(ins, -d, d).reshape(D_[s].shape))
    return D_, lo
def nets(D_, lo, h):
    """quads of the zero surface, one point per cell that it crosses"""
    n = np.array(D_.shape); c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; at = lambda o: D_[tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))]; C = np.stack([at(o) for o in c], -1); mix = (C < 0).any(-1) & (C >= 0).any(-1); idx = np.full(n - 1, -1); idx[mix] = np.arange(mix.sum()); q = C[mix]; P_, W = np.zeros((len(q), 3)), np.zeros(len(q))
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(abs(x - y) for x, y in zip(c[a], c[b])) != 1: continue
            x = (q[:, a] < 0) != (q[:, b] < 0); t = np.where(x, q[:, a] / np.where(x, q[:, a] - q[:, b], 1), 0); P_ += (np.array(c[a]) + t[:, None] * (np.array(c[b]) - np.array(c[a]))) * x[:, None]; W += x
    v = (np.stack(np.nonzero(mix), 1) + P_ / W[:, None]) * h + lo; F = []
    for ax in range(3):
        o1, o2 = [(1, 2), (2, 0), (0, 1)][ax]; s0 = [slice(1, -1)] * 3; s0[ax] = slice(0, -1); s1 = list(s0); s1[ax] = slice(1, None); A, B = D_[tuple(s0)], D_[tuple(s1)]
        for sg, m in ((0, (A < 0) & (B >= 0)), (1, (A >= 0) & (B < 0))):
            g = np.stack(np.nonzero(m), 1); g[:, o1] += 1; g[:, o2] += 1; e = np.eye(3, dtype=int); k = [g - e[o1] - e[o2], g - e[o2], g, g - e[o1]]; Q = np.stack([idx[tuple(x.T)] for x in k], 1); F.append(Q[:, ::-1] if sg else Q)
    return v, np.vstack(F)
def fuse(parts, h=.0018, blur=.7, grow=.0006, close=.0036):
    """close: clefts and tunnels narrower than twice this are filled"""
    D_, lo = field(parts, h, .012); D_ = np.minimum(D_, close - distance_transform_edt(binary_fill_holes(D_ < close)) * h); D_ = gaussian_filter(D_, blur) - grow; l, k = label(D_ < 0); big = np.bincount(l.ravel())[1:].argmax() + 1; D_ = np.where((l > 0) & (l != big), .001, D_); return nets(D_, lo, h)
