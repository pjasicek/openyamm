"""The MakeHuman base mesh (CC0) in plain numpy, no Blender: macro and detail targets, joints, weights, posing, Catmull-Clark as a matrix.
Units metres, z up, he looks along -y, his left is +x. Used by body.py, face.py, low.py, rig.py."""
import gzip, json
from pathlib import Path
import numpy as np
import scipy.sparse as sp
P = Path(__file__).resolve().parents[1]
D = Path('/home/pjasicek/.config/blender/5.2/extensions/blender_org/mpfb/data')
NB = 13380                                                 # vertices of the body itself; behind them helpers and joint cubes
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def base():
    v, f = [], []; grp = ''
    for l in open(D / '3dobjs/base.obj'):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): grp = l.split()[1]
        elif l.startswith('f ') and grp == 'body': f.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    v = np.array(v) * .1; return np.c_[v[:, 0], -v[:, 2], v[:, 1]], np.array(f)
def mirror_map(): from scipy.spatial import cKDTree; v = base()[0][:NB]; return cKDTree(v).query(v * [-1, 1, 1])[1]
_T = {}
def target(name):
    if name not in _T:
        d = np.zeros((19158, 3)); p = D / f'targets/{name}.target.gz'
        if not p.exists(): p = next(D.glob(f'targets/**/{name}.target.gz'))
        for l in gzip.open(p, 'rt'):
            if l[0] != '#' and l.strip(): i, a, b, c = l.split(); d[int(i)] = [float(a) * .1, -float(c) * .1, float(b) * .1]
        _T[name] = d
    return _T[name]
def both(n): return target('l-' + n[3:]) + target('r-' + n[3:]) if n.startswith('lr-') else target(n)
def macro(m):
    """[(target, weight)] as MPFB mixes them."""
    cfg = json.loads((D / 'targets/macrodetails/macro.json').read_text())['macrotargets']; c = {}
    for k in ('gender', 'age', 'muscle', 'weight', 'proportions', 'height'):
        c[k] = []
        for q in cfg[k]['parts']:
            if q['lowest'] < m[k] < q['highest']: t = (m[k] - q['lowest']) / (q['highest'] - q['lowest']); c[k] += [(n, w) for n, w in ((q['low'], 1 - t), (q['high'], t)) if n]
    o = [(f'macrodetails/{r}-{g}-{a}', rw * gw * aw) for r, rw in m['race'].items() for g, gw in c['gender'] for a, aw in c['age']]
    for g, gw in c['gender']:
        for a, aw in c['age']:
            for u, uw in c['muscle']:
                for w, ww in c['weight']:
                    k = gw * aw * uw * ww; o.append((f'macrodetails/universal-{g}-{a}-{u}-{w}', k)); o += [(f'macrodetails/height/{g}-{a}-{u}-{w}-{h}', k * hw) for h, hw in c['height']]; o += [(f'macrodetails/proportions/{g}-{a}-{u}-{w}-{p}', k * pw) for p, pw in c['proportions']]
    return [(n, w) for n, w in o if w > .01]
def shaped(T, extra=None):
    """Base mesh with the build of shape.json: one mixture for hips and legs, a slimmer one for shoulders and arms (`upper`), a softer one for the head (`face`), blended over waist and neck."""
    V, F = base(); J = joints(V)[0]; z = V[:, 2]; n0, n1 = J['neck01'][0][2], J['head'][0][2]; w0, w1 = J['spine03'][0][2], J['spine01'][0][2]; hd = ss(n0 + .01, n1 + .01, z) * (np.abs(V[:, 0]) < .13); up = ss(w0, w1, z) * (1 - hd)
    for m, k in ((T['macro'], 1 - up - hd), ({**T['macro'], **T.get('upper', {})}, up), ({**T['macro'], **T.get('face', {})}, hd)):
        for n, w in macro(m): V = V + (w * k)[:, None] * target(n)
    for n, w in {**T['targets'], **(extra or {})}.items(): V = V + w * both(n)
    return V, F
def joints(V):
    """name -> (head, tail)"""
    R = json.loads((D / 'rigs/standard/rig.default.json').read_text()); B = R.get('bones', R); G = json.loads((D / 'mesh_metadata/basemesh_vertex_groups.json').read_text()); o = {}
    def at(q):
        s = q['strategy']
        if s == 'CUBE': return np.mean([V[a:b + 1].mean(0) if False else V[a:b + 1].sum(0) for a, b in G[q['cube_name']]], 0) / np.mean([b - a + 1 for a, b in G[q['cube_name']]])
        if s == 'VERTEX': return V[q['vertex_index']]
        if s == 'MEAN': return V[q['vertex_indices']].mean(0)
        if s == 'XYZ': i = q['vertex_indices']; return np.array([V[i[0], 0], V[i[1], 1], V[i[2], 2]])
        raise KeyError(s)
    for n, b in B.items(): o[n] = (at(b['head']), at(b['tail']))
    return o, {n: b['parent'] for n, b in B.items()}
def weights():
    W = json.loads((D / 'rigs/standard/weights.default.json').read_text())['weights']; n = list(W); w = np.zeros((NB, len(n)))
    for k, b in enumerate(n):
        for i, x in W[b]:
            if i < NB: w[i, k] = x
    return n, w / np.maximum(w.sum(1), 1e-9)[:, None]
def rot(axis, a):
    x, y, z = unit(axis); c, s = np.cos(a), np.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def between(a, b): a, b = unit(a), unit(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else rot(x / s, np.arctan2(s, a @ b))
class Pose:
    """Skeleton posing: turn(bone, R) turns a bone and all below it about its head, in world axes."""
    def __init__(s, J, par): s.J, s.par = J, par; s.R = {n: np.eye(3) for n in J}; s.t = {n: np.zeros(3) for n in J}; s.kids = {}; [s.kids.setdefault(p, []).append(n) for n, p in par.items()]
    def at(s, n, tail=0): return s.R[n] @ s.J[n][tail] + s.t[n]
    def turn(s, n, R):
        c = s.at(n); st = [n]
        while st: b = st.pop(); s.R[b] = R @ s.R[b]; s.t[b] = R @ (s.t[b] - c) + c; st += s.kids.get(b, [])
    def aim(s, n, child, d): s.turn(n, between(s.at(child) - s.at(n), d))
    def skin(s, V, names, w, dq=.6):
        """linear blend mixed with a volume keeping blend (dual quaternions, share dq)"""
        M = np.array([np.c_[s.R[n], s.t[n]] for n in names]); lin = np.einsum('vb,bij,vj->vi', w, M, np.c_[V, np.ones(len(V))])
        if not dq: return lin
        q = np.array([quat(s.R[n]) for n in names]); q *= np.where(q[:, :1] < 0, -1, 1); t = np.c_[np.zeros(len(M)), M[:, :, 3]]; d = .5 * qm(t, q); a = w @ q; b = w @ d; n = np.linalg.norm(a, axis=1)[:, None]; a, b = a / n, b / n; c = a * [1, -1, -1, -1]
        return (1 - dq) * lin + dq * (qm(qm(a, np.c_[np.zeros(len(V)), V]), c)[:, 1:] + 2 * qm(b, c)[:, 1:])
def quat(R):
    from scipy.spatial.transform import Rotation as Q; x, y, z, w = Q.from_matrix(R).as_quat(); return np.array([w, x, y, z])
def qm(a, b): aw, ax, ay, az = np.moveaxis(np.asarray(a), -1, 0); bw, bx, by, bz = np.moveaxis(np.asarray(b), -1, 0); return np.stack([aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw], -1)
def subdivide(n, F, crease=()):
    """Catmull-Clark once: (S, F2): new points = S @ points, the old ones first. F: list of polygons. crease: sharp edges as pairs."""
    E = {}; fe = []
    for k, f in enumerate(F):
        r = []
        for a, b in zip(f, list(f[1:]) + [f[0]]): e = (min(a, b), max(a, b)); E.setdefault(e, [len(E), []]); E[e][1].append(k); r.append(E[e][0])
        fe.append(r)
    nf, ne = len(F), len(E); cr = {(min(a, b), max(a, b)) for a, b in crease}; I, J_, X = [], [], []
    def put(i, js, xs): I.extend([i] * len(js)); J_.extend(js); X.extend(xs)
    vf = [[] for _ in range(n)]; ve = [[] for _ in range(n)]; sharp = [[] for _ in range(n)]
    for k, f in enumerate(F): put(n + ne + k, f, [1 / len(f)] * len(f)); [vf[i].append(k) for i in f]
    for (a, b), (i, fs) in E.items():
        ve[a].append(b); ve[b].append(a)
        if len(fs) != 2 or (a, b) in cr: put(n + i, [a, b], [.5, .5]); sharp[a].append(b); sharp[b].append(a)
        else: put(n + i, [a, b], [.25, .25]); [put(n + i, F[k], [.25 / len(F[k])] * len(F[k])) for k in fs]
    for i in range(n):
        m = len(vf[i]); s = sharp[i]
        if m == 0 or len(s) > 2: put(i, [i], [1.])
        elif len(s) == 2: put(i, [i, *s], [.75, .125, .125])
        else:
            put(i, [i], [(m - 3) / m + 1 / m]); put(i, ve[i], [1 / m / m] * len(ve[i])); [put(i, F[k], [1 / m / m / len(F[k])] * len(F[k])) for k in vf[i]]      # (F + 2R + (m-3)P)/m with R = middle of the edge middles
    S = sp.csr_matrix((X, (I, J_)), shape=(n + ne + nf, n)); F2 = []
    for k, f in enumerate(F):
        for j, v in enumerate(f): F2.append((v, n + fe[k][j], n + ne + k, n + fe[k][j - 1]))
    return S, np.array(F2)
def smoother(n, F):
    """Neighbour-average matrix of a mesh."""
    e = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % F.shape[1]]], 1) for i in range(F.shape[1])]); e = e[e[:, 0] != e[:, 1]]; A = sp.csr_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); return sp.diags(1 / np.maximum(d, 1)) @ A
def normals(V, F):
    if F.shape[1] == 4: n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    else: n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(F.shape[1])]; return unit(N)
tris = lambda F: np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F
