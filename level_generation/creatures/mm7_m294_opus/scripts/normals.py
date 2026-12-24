"""Vertex normals of the game mesh. Skin takes them from the detailed face and hands (smoothed), so a face of 3,000 triangles shades without facets; everything else has its own area-weighted ones."""
from geo import *
SRC = {'Head': ('head', 'Skin'), 'Hand.L': ('head', 'Hand.L'), 'Hand.R': ('head', 'Hand.R')}; _c = {}
def part(n, v, f):
    f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); own = vnorm(v, f)
    if n not in SRC: return own
    if n not in _c:
        a, b = SRC[n]; hv, hf, _ = Mesh.load(P / f'work/{a}.npz').p[b]; T = Tree(hv, tri(np.asarray(hf))); m = un(smooth(T.vn, edges(np.asarray(hf)), 2, .5)); _c[n] = T, m
    T, m = _c[n]; d, i, _, w, _ = T.near(v); q = un((m[T.f[i]] * w[..., None]).sum(1)); g = (ss(.35, .7, (q * own).sum(1)) * ss(.004, .0015, d))[:, None]
    if n == 'Head':                                          # lids and lips are smooth loops of their own
        import json; S = json.loads((P / 'scripts/face.json').read_text()); x, y = np.abs(v[:, 0]) / S['k'], 556 + (S['z0'] - v[:, 2]) / S['k']; fr = v[:, 1] < -.07; g = g * (1 - fr * np.maximum(ss(1.15, .95, np.hypot((x - 97) / 66, (y - 453) / 42)), ss(1.15, .95, np.hypot(x / 86, (y - 670) / 44))))[:, None]
    return un(q * g + own * (1 - g))
HARD = {'Cape': 55, 'Capelet': 55, 'Hair': 60, 'Locks': 60, 'Nails': 50, 'Band': 40, 'Strap': 45, 'Jewel': 40, 'Tunic.cufflining': 55, 'Heel': 55}
def corners(n, v, f, nv):
    """normals per corner: thin sheets, nails, bands and jewels keep an edge where two faces meet at more than HARD degrees; there the outside must not take light from the inside"""
    out = nv[f].copy(); a = next((HARD[k] for k in (n, n[:-2], n.split('.')[0]) if k in HARD), None)
    if a is None: return out
    c = math.cos(math.radians(a)); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); u = un(fn); _, w = np.unique(np.round(v, 6), axis=0, return_inverse=True); w = w.ravel()[f]; at = {}
    for i, t in enumerate(w): [at.setdefault(int(x), []).append(i) for x in t]
    for i, t in enumerate(w):
        for k, x in enumerate(t):
            j = np.array(at[int(x)]); m = fn[j[u[j] @ u[i] > c]].sum(0); l = np.linalg.norm(m); out[i, k] = m / l if l > 1e-14 else u[i]
    return crown(out, v[f], v, f) if n == 'Hair' else out
def crown(N, X, v, f, r=.026):
    """N at the points X (..., 3): over the headband the hair is one round cap: the mean of the outer faces of the mesh v, f near the point, so no triangle and no lock shows as a facet"""
    t = v[f]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2; c = t.mean(1); o = c - [0, -.03, 1.60]; k = (c[:, 2] > 1.622) & ((fn * o).sum(1) > 0); w3 = np.array([(1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]); q = np.einsum('fkc,sk->sfc', t[k], w3).reshape(-1, 3); m = np.tile(fn[k], (4, 1)); x, n = X.reshape(-1, 3), N.reshape(-1, 3).copy(); a = ss(1.622, 1.632, x[:, 2]) * ((n * (x - [0, -.03, 1.60])).sum(1) > -.2 * np.linalg.norm(x - [0, -.03, 1.60], axis=1)); i = np.flatnonzero(a > 0)
    d2 = ((x[i][:, None] - q[None]) ** 2).sum(-1); s = un((np.exp(-d2 / r ** 2)[..., None] * m[None]).sum(1)); n[i] = un(n[i] * (1 - a[i])[:, None] + s * a[i][:, None]); return n.reshape(N.shape)
def mesh(m, names): return np.vstack([part(n, *m.p[n][:2]) for n in names])
