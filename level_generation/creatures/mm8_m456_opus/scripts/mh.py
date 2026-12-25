"""MakeHuman base mesh (CC0 data of the MPFB add-on) in numpy: targets, joints of the default rig, its weights, posing. No Blender."""
from nb import *
import gzip
D = Path('/home/pjasicek/.config/blender/5.2/extensions/blender_org/mpfb/data'); NB = 13380
def target(name, n):
    d = np.zeros((n, 3)); f = next((D / 'targets').glob(f'**/{name}.target.gz'), None); assert f, name
    for l in gzip.open(f, 'rt'):
        if l[0] != '#' and l.strip():
            i, a, b, c = l.split(); i = int(i)
            if i < n: d[i] = [float(a) * .1, -float(c) * .1, float(b) * .1]
    return d
def both(n, k): return target('l-' + n[3:], k) + target('r-' + n[3:], k) if n.startswith('lr-') else target(n, k)
class Human:
    def __init__(s, V, F):
        s.V, s.F = V.copy(), F; s.rig = json.loads((D / 'rigs/standard/rig.default.json').read_text()); g = json.loads((D / 'mesh_metadata/basemesh_vertex_groups.json').read_text()); s.g = g; w = json.loads((D / 'rigs/standard/weights.default.json').read_text())['weights']; s.names = list(s.rig); s.ix = {n: i for i, n in enumerate(s.names)}; s.W = np.zeros((len(V), len(s.names)))
        for n, l in w.items():
            if n in s.ix and l: q = np.array(l); s.W[q[:, 0].astype(int), s.ix[n]] = q[:, 1]
        s.raw = s.W.copy(); s.W /= np.maximum(s.W.sum(1), 1e-9)[:, None]; s.H, s.T = {}, {}
        def ids(n):
            r = s.g[n]; o = []
            for x in r: o += list(range(x[0], x[1] + 1)) if isinstance(x, list) else [x]
            return o
        for n, b in s.rig.items():
            for e, O in (('head', s.H), ('tail', s.T)):
                q = b[e]; st = q['strategy']; O[n] = V[ids(q['cube_name'])].mean(0) if st == 'CUBE' else V[q['vertex_index']] if st == 'VERTEX' else V[q['vertex_indices']].mean(0)
        s.G = {n: np.eye(4) for n in s.names}; s.ch = {n: [m for m in s.names if s.rig[m]['parent'] == n] for n in s.names}
    def head(s, b): return (s.G[b] @ np.r_[s.H[b], 1])[:3]
    def tail(s, b): return (s.G[b] @ np.r_[s.T[b], 1])[:3]
    def turn(s, b, R):
        a = s.head(b); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = a - R @ a; st = [b]
        while st: n = st.pop(); s.G[n] = M @ s.G[n]; st += s.ch[n]
    def aim(s, b, c, d): a = unit(s.head(c) - s.head(b)); s.turn(b, between(a, unit(d)))
    def skin(s): G = np.array([s.G[n] for n in s.names]); M = np.einsum('vb,bij->vij', s.W, G); M[s.W.sum(1) < .5] = np.eye(4); return np.einsum('vij,vj->vi', M, np.c_[s.V, np.ones(len(s.V))])[:, :3]
def between(a, b): v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def rot(ax, a): ax = unit(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
