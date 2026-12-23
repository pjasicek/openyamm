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
def mesh(m, names): return np.vstack([part(n, *m.p[n][:2]) for n in names])
