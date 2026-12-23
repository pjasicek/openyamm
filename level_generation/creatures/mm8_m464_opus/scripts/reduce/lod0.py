"""lod0.py <in.glb> <out.glb> <budgets.json> [level 0]: takes triangles out of single parts of one level by collapsing a vertex onto a neighbour (half-edge collapse), so every corner that stays is an old one: position, UV, normal
and weights do not change, nothing is baked again. The cost of a collapse is the error against the planes of the old faces, summed over the rest pose and sampled frames of every clip, plus the slide of the texture. A vertex on a UV seam only
goes along the seam, when both sides stay within TEXEL texels of the old border. Kept: open borders, parts without a budget, vertices of the turned copies (cover.py), borders between parts.
budgets.json: {"part": share of its triangles that stays}; names and triangles of the parts from parts.npz beside it (centre, name)."""
import heapq, json, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
src, dst, bud = sys.argv[1:4]; LV = int(sys.argv[4]) if len(sys.argv) > 4 else 0; g = G.Glb(src); mesh = g.lod(LV); P, F, J, W, own = g.geo(mesh); B = json.loads(Path(bud).read_text()); pn = np.load(Path(bud).parent / 'parts.npz'); TEXEL = B.pop('_texel', 1.0); FLIP = B.pop('_flip', .55); CAPMM = B.pop('_mm', 3.0); NORM = B.pop('_norm', .8); RIMS = B.pop('_rims', False)      # _rims: open rims and borders between parts may lose points too
U = np.concatenate([g.acc(p['attributes']['TEXCOORD_0']) for p in mesh['primitives']]).astype(float); N = np.concatenate([g.acc(p['attributes']['NORMAL']) for p in mesh['primitives']]).astype(float); SIZE = B.pop('_size', 2048); CAPS = {k[4:]: B.pop(k) for k in list(B) if k.startswith('_mm:')}
d, i = cKDTree(pn['centre']).query(P[F].mean(1)); name = pn['name'][i].astype(str); print('parts', len(F), 'farthest', d.max().round(5))
_, T = np.unique(np.round(P, 6), axis=0, return_inverse=True); T = T.ravel(); nt = T.max() + 1; X0 = np.zeros((nt, 3)); X0[T] = P
poses = [X0]                                               # positions of the points in the sampled frames
first = np.zeros(nt, int); first[T] = np.arange(len(P))
for a in g.d['animations']:
    e = g.end(a['name'])
    for k in ((0, .25, .5, .75) if e > .3 else (0,)): M = g.pose(a['name'], e * k); poses.append(np.einsum('vk,vkab,vb->va', W[first], M[J[first]][:, :, :3], np.c_[X0, np.ones(nt)]))
X = np.stack(poses, 1); S = X.shape[1]; print('poses', S)     # point, pose, xyz
key = np.sort(T[F], 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); twin = cnt[inv.ravel()] > 1; lock = np.zeros(nt, bool); lock[T[F[twin]].ravel()] = 1
alive = np.ones(len(F), bool); vf = [set() for _ in range(nt)]
for f, t in enumerate(T[F]): [vf[v].add(f) for v in t]
edges = {}; line = {}; rim = []
for f, t in enumerate(T[F]):
    for a in range(3): edges.setdefault((min(t[a], t[a - 1]), max(t[a], t[a - 1])), []).append(f)
for (a, b), fs in edges.items():
    if len(fs) > 2: lock[[a, b]] = 1
    elif len(fs) == 1 or len(set(name[fs])) > 1:              # an open border or the line between two parts: a point there goes along it only
        for v, w in ((a, b), (b, a)): line.setdefault(v, set()).add(w)
        rim.append((a, b, fs[0]))
free = np.array([n in B for n in name]); lock[T[F[~free]].ravel()] = 1; group = {n: np.flatnonzero(name == n) for n in B}; count = {n: len(v) for n, v in group.items()}; goal = {n: int(round(count[n] * B[n])) for n in B}
def normals(x): n = np.cross(x[1] - x[0], x[2] - x[0]); l = np.linalg.norm(n, axis=-1, keepdims=True); return n / np.maximum(l, 1e-14), l[..., 0]
Q = np.zeros((nt, S, 4, 4)); TF = T[F]
nn, ar = normals(np.moveaxis(X[TF], 1, 0)); pl = np.concatenate([nn, -(nn * X[TF[:, 0]]).sum(-1, keepdims=True)], -1)
for f in range(len(F)):
    if free[f]:
        q = pl[f][:, :, None] * pl[f][:, None, :] * ar[f][:, None, None]
        for v in TF[f]: Q[v] += q
for a, b, f in rim:                                      # leaving the line costs as much as leaving the surface
    if free[f]:
        e = X[b] - X[a]; m = np.cross(e, nn[f]); l = np.linalg.norm(m, axis=-1, keepdims=True); m /= np.maximum(l, 1e-12); p = np.concatenate([m, -(m * X[a]).sum(-1, keepdims=True)], -1); q = 4 * p[:, :, None] * p[:, None, :] * ar[f][:, None, None]; Q[a] += q; Q[b] += q
area = np.zeros(nt); [np.add.at(area, TF[:, k], ar[:, 0]) for k in range(3)]
def c2(t): return (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])
def around(v): return {int(x) for f in vf[v] for x in T[F[f]]} - {v}
def plan(u, v):
    """new corners of the faces of u when it goes to v, with the cost; None: not allowed"""
    fu = vf[u]; both = [f for f in fu if v in T[F[f]]]
    if u in line and (len(line[u]) != 2 or v not in line[u] or v not in line): return None
    if len(both) != (2 if len({f for f in fu if v in T[F[f]]}) == 2 else 1) or not both or (len(both) == 1 and u not in line) or len(around(u) & around(v)) != len(both): return None
    to = {}
    for f in both:
        a = [x for x in F[f] if T[x] == u][0]; b = [x for x in F[f] if T[x] == v][0]
        if to.setdefault(a, b) != b: return None
    seam = {x for f in fu for x in F[f] if T[x] == u}
    if seam != set(to): return None                      # a side of the seam that does not reach v
    new = []; worst = 0.
    for f in fu:
        if f in both: continue
        t = [to.get(x, x) for x in F[f]]; o = F[f]; k = [i for i in range(3) if T[o[i]] == u][0]
        n0, a0 = normals(np.moveaxis(X[T[o]], 0, 0)); n1, a1 = normals(X[T[t]])
        if (np.einsum('sa,sa->s', n0, n1) < FLIP).any() or (a1 < 1e-9).any(): return None
        e = X0[T[t]]; l = max(np.linalg.norm(e[i] - e[i - 1]) for i in range(3)); eo = X0[T[o]]; lo = max(np.linalg.norm(eo[i] - eo[i - 1]) for i in range(3))
        if a1[0] / l ** 2 < min(.12, a0[0] / lo ** 2): return None
        uo, un = U[o], U[t]; co, cn = c2(uo), c2(un)
        if co * cn <= 0: return None
        gn = np.sign(a1[0]) * n1[0]; go = n0[0]
        if float(N[o[k]] @ N[t[k]]) < NORM or min(float(N[x] @ gn) for x in t) < min(.3, min(float(N[x] @ go) for x in o)): return None      # the light: a corner from round the edge draws a dark patch
        new.append((f, t)); worst = max(worst, 1 - float((N[o[k]] * N[t[k]]).sum()))
    if len(seam) > 1 or u in line:                                      # the border of the charts moves from u to the straight line v - w
        fa = [x for x in (line[u] if u in line else around(u)) if x != v and ((RIMS and u in line) or len({y for f in fu if x in T[F[f]] for y in F[f] if T[y] == u}) > 1)]
        if len(fa) != 1: return None
        for a, b in to.items():
            c = {y for f in fu for y in F[f] if T[y] == fa[0] and a in F[f]}
            if len(c) != 1: return None
            p, q, r = U[a], U[b], U[c.pop()]; h = r - q; D = abs(h[0] * (p - q)[1] - h[1] * (p - q)[0]) / max(np.linalg.norm(h), 1e-12) * SIZE
            if D > TEXEL: return None
    h = np.concatenate([X[v], np.ones((S, 1))], 1); err = np.einsum('si,sij,sj->s', h, Q[u], h) / area[u]; mm = np.sqrt(max(err.max(), 0)) * 1000
    # texture slide: the surface point where u was, read in the new faces
    slide = 1e9
    for f, t in new:
        e = X0[T[t]]; m = np.linalg.lstsq(np.stack([e[1] - e[0], e[2] - e[0]], 1), X0[u] - e[0], rcond=None)[0]; w = np.array([1 - m.sum(), *m])
        if w.min() > -.15: a = [x for x in F[f] if T[x] == u][0]; slide = min(slide, np.linalg.norm(w @ U[t] - U[a]) * SIZE)
    if slide > 1e8: slide = 6.
    if any(mm > CAPS.get(name[f], CAPMM) for f in fu): return None
    return mm + .12 * slide + 1.5 * worst, new, both, mm
heap = []; stamp = np.zeros(nt, int)
def push(u):
    if lock[u] or not vf[u]: return
    best = None
    for v in around(u):
        r = plan(u, v)
        if r and (best is None or r[0] < best[0]): best = (r[0], v)
    if best: heapq.heappush(heap, (best[0], u, best[1], stamp[u]))
for u in range(nt): push(u)
start = dict(count); worst_mm = {n: 0. for n in B}
while heap:
    c, u, v, s = heapq.heappop(heap)
    if s != stamp[u] or not vf[u]: continue
    ns = {name[f] for f in vf[u]}; n = next(iter(ns))
    if all(count[x] <= goal[x] for x in ns): continue
    r = plan(u, v)
    if not r: stamp[u] += 1; push(u); continue
    if r[0] > c * 1.0001 + 1e-9: stamp[u] += 1; heapq.heappush(heap, (r[0], u, v, stamp[u])); continue
    near = around(u); worst_mm[n] = max(worst_mm[n], r[3])
    for f in r[2]: alive[f] = 0; count[name[f]] -= 1; [vf[int(x)].discard(f) for x in T[F[f]]]
    for f, t in r[1]: F[f] = t; vf[v].add(f)
    if u in line:
        w = next(iter(line[u] - {v})); line[w].discard(u); line[w].add(v); line[v].discard(u); line[v].add(w); del line[u]
    vf[u] = set(); Q[v] += Q[u]; area[v] += area[u]
    for x in near: stamp[x] += 1
    for x in near: push(x)
print('PARTS', {n: f'{start[n]}->{count[n]} ({worst_mm[n]:.1f} mm)' for n in B}); o = 0
for k, p in enumerate(mesh['primitives']):
    m = g.d['accessors'][p['attributes']['POSITION']]['count']; f = F[(own[:, 0] == k) & alive] - o; vs, inv = np.unique(f, return_inverse=True)
    p['attributes'] = {a: g.add(g.acc(i)[vs], g.d['accessors'][i]['type'], g.d['accessors'][i]['componentType'], 'min' in g.d['accessors'][i]) for a, i in p['attributes'].items()}; p['indices'] = g.add(inv.reshape(-1, 1), 'SCALAR', 5123 if len(vs) < 65536 else 5125); o += m
g.compact(); g.save(dst); print('LOD', LV, len(own), '->', int(alive.sum()))
