"""Preview of the paint, per pixel, from rest positions: gold rims, belt stones, bare skin in the boots, scales, hooks, closed piece under the scales, face. The same lines cut the detailed mesh (suit.label)."""
import suit as SU
from suit import *
import geo
def paint(kinds):
    kinds = np.asarray(kinds).astype(str); face = geo.tint(None, kinds=np.where(kinds == 'Head', 'Head', np.where(np.char.startswith(kinds, 'Eye'), kinds, 'x')))
    def f(p, i, c):
        c = face(p, i, c); k = kinds[i]; soft = lambda d, w=.0008: ss(-w, w, d)[:, None]
        def put(m, d, col, w=.0008):
            if m.any(): a = soft(d, w); c[m] = c[m] * (1 - a) + np.array(col) * a
        for n in ('Cuirass', 'Belt', 'Boot.L', 'Boot.R'):
            m = k == n
            if m.any(): d, col = SU.label(n, p[m]); put(m, d, col)
        m = np.char.startswith(k, 'Boot')
        if m.any(): q = p[m]; put(m, .0165 - q[:, 2], (.05, .035, .03))
        m = k == 'Cuirass'
        if m.any(): q = p[m]; b = (q[:, 1] > 0) & (np.abs(q[:, 0]) < .0165); put(m, np.where(b, .0036 - np.minimum(np.abs(q[:, 2] - 1.248), np.abs(q[:, 2] - 1.293)), -1), (.55, .22, .12))
        for s_ in 'LR':
            m = k == 'Pad.' + s_
            if m.any(): u, s = _uv(s_, p[m]); d = np.maximum(.0128 - np.minimum(np.minimum(s, 1 - s) * .19, np.minimum(u, 1 - u) * .165), .0028 - np.abs(u - .56) * .165); put(m, d, GOLD)
        for front, n in ((True, 'FlapF'), (False, 'FlapB')):
            m = np.char.startswith(k, n)
            if m.any(): h = SU.scales(p[m][:, 0], p[m][:, 2], None); c[m] = c[m] * (.62 + .55 * ss(.0012, .0028, h))[:, None]
        m = k == 'Body'
        if m.any(): put(m, SU.brief(p[m]), (.16, .22, .32))
        m = np.isin(k, ('Hair', 'Locks'))
        if m.any(): d_, j_ = _hair()[0].query(p[m], k=14); w_ = np.exp(-(d_ / .0022) ** 2) + 1e-6; c[m] = c[m] * np.clip((_hair()[1][j_] * w_).sum(1) / w_.sum(1), .25, 1.6)[:, None]
        m = np.char.startswith(k, 'Fur')
        if m.any(): q = p[m]; c[m] = c[m] * (1 + .16 * np.sin(q[:, 0] * 900 + 5 * np.sin(q[:, 2] * 60 + q[:, 1] * 90)))[:, None]
        return np.clip(c, 0, 1)
    return f
_C = {}; _HP = []
def _hair():
    if not _HP: from scipy.spatial import cKDTree; z = np.load(P / 'work/hair_paint.npz'); _HP.extend((cKDTree(z['v']), z['s']))
    return _HP
def _uv(k, p):
    if k not in _C: from scipy.spatial import cKDTree; U, S = np.meshgrid(np.linspace(0, 1, 120), np.linspace(0, 1, 140), indexing='ij'); _C[k] = (cKDTree(SU.pad(k, U, S, np.zeros(U.shape), False).reshape(-1, 3)), U.ravel(), S.ravel())
    t, U, S = _C[k]; i = t.query(p)[1]; return U[i], S[i]
