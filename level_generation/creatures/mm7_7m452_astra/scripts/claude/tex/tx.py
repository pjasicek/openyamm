"""Shared by all paint scripts: the frozen geometry, texels of the UVs, the picture sets with their views, one rasteriser (rast.c)."""
import json, math, os, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; sys.path.insert(0, str(D.parent)); P = D.parents[2]; W = P / 'work/tex'; Z = W / 'frozen'; O = W / 'views'; O.mkdir(exist_ok=True); IN = P / 'references_repaint'; IN.mkdir(exist_ok=True)
from rast import _l, ptr
SIZE = dict(Body=2048, Head=1024, Bill=1024); S = 1254; YC = -.004
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
tri = lambda f: f if f.shape[1] == 3 else (lambda t: t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])])(f[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3))
def vn(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.stack([sum(np.bincount(f[:, k], n[:, c], len(v)) for k in range(3)) for c in range(3)], 1); return un(o)
def rast(p, f, w, h):
    p = np.ascontiguousarray(p, 'f4'); f = np.ascontiguousarray(f, 'i4'); zb = np.empty(w * h, 'f4'); i = np.empty(w * h, 'i4'); b = np.zeros((w * h, 3), 'f4'); _l.rast(ptr(p), ptr(f), len(f), w, h, ptr(zb), ptr(i), ptr(b)); return zb.reshape(h, w), i.reshape(h, w), b.reshape(h, w, 3)
rg = np.load(Z / 'rig.npz'); JP = {str(n): rg['pos'][i] for i, n in enumerate(rg['names'])}
def geo(which): return dict(np.load((Z if (Z / f'geo_{which}.npz').exists() else W) / f'geo_{which}.npz'))
_h = {}
def high(tag):
    """dense mesh of one part: v, triangles, normals"""
    if tag not in _h: d = np.load(Z / ('bill_high.npz' if tag in ('Haft', 'Blade', 'Iron') else 'high.npz')); v, f = d[tag + '|v'].astype(float), tri(d[tag + '|f'].astype('i8')); _h[tag] = (v, f, vn(v, f))
    return _h[tag]
def texels(which, N=None):
    """per texel of the atlas: face, position, smooth normal, and the engine's frame (unit vectors along +u and along +v downwards). Row 0 is the top."""
    N = N or SIZE[which]; g = geo(which); c = W / f'texels_{which}_{N}.npz'; src = (Z if (Z / f'geo_{which}.npz').exists() else W) / f'geo_{which}.npz'
    if c.exists() and c.stat().st_mtime > src.stat().st_mtime: return g, dict(np.load(c))
    uv = g['uv'] * [1, -1] + [0, 1]; t = g['v'][g['f']]; p = np.zeros((len(uv) * 3, 3)); p[:, :2] = uv.reshape(-1, 2) * N; _, i, b = rast(p, np.arange(len(p)).reshape(-1, 3), N, N); m = i >= 0; k, w = i[m], b[m][..., None]
    pos = np.zeros((N, N, 3), 'f4'); nor = pos.copy(); pos[m] = (t[k] * w).sum(1); nor[m] = un((g['n'][k] * w).sum(1)); e = np.linalg.solve(np.stack([uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]], 1) + 1e-12 * np.eye(2), np.stack([t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]], 1)); d = dict(face=i.astype('i4'), pos=pos, nor=nor, du=un(e[:, 0]).astype('f4'), dv=un(e[:, 1]).astype('f4')); np.savez(c, **d); return g, d
# ---- picture sets -------------------------------------------------------------------------------------------------------------------------------
HEADCUT = lambda q: (np.abs(q[:, 0]) < .115) & (q[:, 2] > 1.462 + .30 * (q[:, 1] + .06))
def armt(q, s):
    """along the arm of side s: 0 shoulder, 1 elbow, 2 wrist, 3 finger tips"""
    a, b, c = (JP[f'B_{s}_{n}'] for n in ('UpperArm', 'Forearm', 'Hand')); t = lambda x, y: ((q - x) @ (y - x)) / ((y - x) @ (y - x)); u, w = t(a, b), t(b, c); return np.where(w > 0, 1 + w, np.minimum(u, 1))
def frame(down, front=(0, -1, 0)):
    """rows x, y, z of an item whose own 'down' becomes -z and whose front becomes -y"""
    z = -un(np.asarray(down, float)); y = -un(np.asarray(front, float) - (np.asarray(front, float) @ z) * z); return np.stack([np.cross(y, z), y, z])
side = lambda s: (lambda q: (q[:, 0] > 0) == (s == 'L')); LR = 'RL'; up_ = {s: JP[f'B_{s}_Forearm'] - JP[f'B_{s}_UpperArm'] for s in LR}; lo_ = {s: JP[f'B_{s}_Hand'] - JP[f'B_{s}_Forearm'] for s in LR}; leg_ = {s: JP[f'B_{s}_Foot'] - JP[f'B_{s}_Thigh'] for s in LR}
skinarm = lambda s, a, b: (lambda q: ((q[:, 0] > 0) == (s == 'L')) & (np.abs(q[:, 0]) > .19) & (armt(q, s) > a) & (armt(q, s) < b))
BF = np.array([[1, 0, 0], [0, .5, -.87], [0, .87, .5]])      # billhook: x along the shaft, the flat of the blade looks at the viewer
HF = lambda a, b: (lambda q: (q[:, 0] >= a) & (q[:, 0] < b))
V4 = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
# set: atlas, items (parts, choice of faces by their middle, own frame), views (azimuth, elevation in the item's frame), tolerance in metres, 'cyl' = unrolled round the trunk
SETS = dict(
    face=dict(at='Head', items=[(('Skin', 'Eye'), HEADCUT, None)], views=dict(front=(0, 0), tql=(45, 0), tqr=(-45, 0), left=(90, 0), right=(-90, 0), back=(180, 0)), tol=.004),
    knot=dict(at='Head', items=[(('Lock', 'Ring', 'Root'), None, None)], views=V4, tol=.004),
    chest=dict(at='Body', items=[(('Skin',), lambda q: (np.abs(q[:, 0]) < .235) & ~HEADCUT(q) & (q[:, 2] > 1.30) & ((np.abs(q[:, 0]) < .19) | (armt(q, 'L') < .25) & (armt(q, 'R') < .25)), None)], views=dict(front=(0, 15), top=(0, 62), back=(180, 25)), tol=.006),
    arms=dict(at='Body', items=[(('Skin',), skinarm(s, -.6, 2.02), frame(up_[s] + lo_[s])) for s in LR], views=V4, tol=.005),
    hands=dict(at='Body', items=[(('Skin',), skinarm(s, 1.82, 9), frame(lo_[s])) for s in LR], views=dict(V4, under=(0, -75)), tol=.003),
    tunic=dict(at='Body', items=[(('Doublet',), None, None)], cyl=True, views=V4, span=62, tol=.006),
    skirt=dict(at='Body', items=[(('Skirt',), None, None)], cyl=True, views=V4, span=62, tol=.006),
    hem=dict(at='Body', items=[(('Hem',), None, None)], cyl=True, views=dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0)), span=58, tol=.007),
    fleece=dict(at='Body', items=[(('Fleece' + s,), None, None) for s in LR], views=V4, tol=.007),
    hose=dict(at='Body', items=[(('Hose',), side(s), frame(leg_[s])) for s in LR], views=V4, tol=.006),
    boots=dict(at='Body', items=[(('Boot' + s, 'Sole' + s), None, None) for s in LR], views=dict(front=(0, 24), left=(90, 12), back=(180, 12), right=(-90, 12)), tol=.005),
    belt=dict(at='Body', items=[(('Belt', 'Buckle'), None, None)], cyl=True, views=V4, span=56, tol=.007),
    cuffs=dict(at='Body', items=[(('Cuff' + s, 'Stud' + s), None, frame(lo_[s])) for s in LR], views=V4, tol=.005),
    blade=dict(at='Bill', items=[(('Blade',), None, BF)], views=dict(front=(0, 0), back=(180, 0), spine=(0, 80), edge=(0, -80)), tol=.004),
    haft=dict(at='Bill', items=[(('Haft', 'Iron'), HF(a, b), np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]) @ BF) for a, b in ((-.3, .08), (.08, .385), (.385, .70))], views=V4, tol=.004))
def axes(az, el, M=None):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); A = np.stack([r, np.cross(d, r), d]); return A if M is None else A @ M
def pick(g_tag, mid, item): k = np.isin(g_tag, item[0]); return k & item[1](mid) if item[1] else k
def hmesh(item):
    """dense mesh of an item"""
    V, F, N, T, o = [], [], [], [], 0
    for t in item[0]: v, f, n = high(t); k = item[1](v[f].mean(1)) if item[1] else np.ones(len(f), bool); V.append(v); F.append(f[k] + o); N.append(n); T += [t] * int(k.sum()); o += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(N), np.array(T)
class View:
    """one picture of a set: px(X, item) -> column, row, depth (metres towards the viewer); look(X, item) -> direction to the viewer per point; cut(X, item) -> inside the picture's part"""
    def __init__(s, name, view, cache={}):
        s.D = D_ = SETS[name]; s.cyl = D_.get('cyl'); s.az, s.el = D_['views'][view]; s.A = [axes(0 if s.cyl else s.az, s.el, None if s.cyl else it[2]) for it in D_['items']]
        if name not in cache:
            q = [hmesh(it) for it in D_['items']]; out = {}
            for vw, (az, el) in D_['views'].items():
                x = []
                for it, h in zip(D_['items'], q):
                    X = h[0][np.unique(h[1])]
                    if s.cyl: a = np.arctan2(X[:, 0], -(X[:, 1] - YC)); da = (a - math.radians(az) + np.pi) % (2 * np.pi) - np.pi; k = np.abs(da) < math.radians(D_['span']); X = X[k]
                    p = s.flat(X, None, az, el, axes(az, el, it[2])); x.append((p[:, :2].min(0), p[:, :2].max(0)))
                out[vw] = x
            wd = {vw: [b - a for a, b in x] for vw, x in out.items()}; gap = .05 * max(w[0] for w in sum(wd.values(), [])); need = max(max(sum(w[0] for w in ws) + gap * 2.2 * (len(ws) - 1), max(w[1] for w in ws)) for ws in wd.values()) * 1.06; cache[name] = (out, wd, gap * 2.2, need)
        out, wd, gap, need = cache[name]; s.size = need; ws = wd[view]; p = -(sum(w[0] for w in ws) + gap * (len(ws) - 1)) / 2; s.off = []
        for (a, b), w in zip(out[view], ws): s.off.append(np.array([p + w[0] / 2 - (a[0] + b[0]) / 2, -(a[1] + b[1]) / 2])); p += w[0] + gap
        s.R = float(np.mean([1.]))
    def flat(s, X, i, az=None, el=None, A=None):
        az = s.az if az is None else az; el = s.el if el is None else el
        if s.cyl: a = np.arctan2(X[:, 0], -(X[:, 1] - YC)); r = np.hypot(X[:, 0], X[:, 1] - YC); da = (a - math.radians(az) + np.pi) % (2 * np.pi) - np.pi; return np.stack([da * .175, X[:, 2], r], 1)
        return X @ (s.A[i] if A is None else A).T
    def px(s, X, i): q = s.flat(X, i); return np.stack([(.5 + (q[:, 0] + s.off[i][0]) / s.size) * S, (.5 - (q[:, 1] + s.off[i][1]) / s.size) * S, q[:, 2]], 1)
    def frame(s, X, i):
        """right, up, towards the viewer at every point"""
        if s.cyl: a = np.arctan2(X[:, 0], -(X[:, 1] - YC)); z = 0 * a; return np.stack([np.stack([np.cos(a), np.sin(a), z], 1), np.stack([z, z, z + 1], 1), np.stack([np.sin(a), -np.cos(a), z], 1)], 1)
        return np.broadcast_to(s.A[i], (len(X), 3, 3))
    def cut(s, X):
        if not s.cyl: return np.ones(len(X), bool)
        a = np.arctan2(X[:, 0], -(X[:, 1] - YC)); return np.abs((a - math.radians(s.az) + np.pi) % (2 * np.pi) - np.pi) < math.radians(s.D['span'])
    def render(s, w=S):
        """dense form: depth, item, part, view-space normal per pixel"""
        k = w / S; dep = np.full((w, w), -9., 'f4'); nv = np.zeros((w, w, 3), 'f4'); tg = np.full((w, w), '', 'U8'); it_ = np.full((w, w), -1)
        for i, it in enumerate(s.D['items']):
            V, F, N, T = hmesh(it); p = s.px(V, i); m = s.cut(V)[F].all(1) & (np.ptp(p[F][:, :, 0], axis=1) < S / 3); fr = s.frame(V, i); n = np.einsum('ijk,ik->ij', fr, N); zb, id_, b = rast(p * [k, k, -1], F[m], w, w); h = id_ >= 0; new = h & (-zb > dep); q = F[m][id_[new]]; dep[new] = -zb[new]; nv[new] = un((n[q] * b[new][..., None]).sum(1)); tg[new] = T[m][id_[new]]; it_[new] = i
        return dep, it_, tg, nv
