"""stitch_lod1.py <glb> <node>: closes the slits between cloth, cut edge and lining at LOD1. build_lod1.py reduces them as separate sheets (or the lining's colours slide outside), so their borders, one line
at LOD0, end up with different points. Border points of two sheets that lie close are put on one place; a point left over is added to the other sheet's border edge. The visible cloth keeps its place (RANK 0), cut edges (1)
and linings (2) come to it: the first version moved the cloth, and the lapels looked crumpled. Normals must be right before (lod1_normals.py --normals). Rewrites the file."""
import json, os, struct, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import farparts as p
path, node = sys.argv[1:3]; STAY = .003; REACH = float(sys.argv[3]) if len(sys.argv) > 3 else .010; b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def read(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def write(x, like):
    a = {k: v for k, v in d['accessors'][like].items() if k not in ('min', 'max', 'byteOffset')}; x = np.ascontiguousarray(x); B.extend(b'\0' * (-len(B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B.extend(x.tobytes()); a.update(bufferView=len(d['bufferViews']) - 1, count=len(x))
    if 'min' in d['accessors'][like]: a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    d['accessors'].append(a); return len(d['accessors']) - 1
def topo(X, F):
    """welded ids, open border edges (as corner pairs of a face) and the sheet of every vertex"""
    w = np.unique(np.round(X, 6), axis=0, return_inverse=True)[1].reshape(-1); f = np.repeat(np.arange(len(F)), 3); e = F[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); k = np.sort(w[e], 1); _, inv, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); o = c[inv.reshape(-1)] == 1
    m = len(X); return w, e[o], f[o], connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), directed=False)[1]      # a sheet = a UV island: cloth and lining still touch in single points
EDGE = np.zeros(len(p.fp), bool); size = np.linalg.norm(np.cross(p.T0[:, 1] - p.T0[:, 0], p.T0[:, 2] - p.T0[:, 0]), axis=1)
for n_ in np.unique(p.fp[p.LINED]):                                # cut edge: outer triangle turned away from the area mean of the outer cloth around it
    k = np.flatnonzero((p.fp == n_) & ~p.IN); x_ = p.CEN[k]; m_ = np.stack([(p.FN[k[j]] * size[k[j], None]).sum(0) for j in cKDTree(x_).query_ball_point(x_, .03)]); m_ /= np.maximum(np.linalg.norm(m_, axis=1, keepdims=True), 1e-9); EDGE[k[(m_ * p.FN[k]).sum(1) < .6]] = True
RT = np.where(p.IN, 2, np.where(EDGE, 1, 0)); base = {q['material']: q for q in next(m for m in d['meshes'] if m['name'] == node)['primitives']}; S_ = 6; bar = np.array([(i, j, S_ - i - j) for i in range(S_ + 1) for j in range(S_ + 1 - i)]) / S_
def rank(q, uv1, X1):
    b0 = base[q['material']]; X0 = read(b0['attributes']['POSITION']).astype(float); f0 = read(b0['indices']).reshape(-1, 3).astype(int); u0 = read(b0['attributes']['TEXCOORD_0']).astype(float); r0 = RT[p.label(X0, f0)]; pu, px = (np.einsum('gk,fkc->fgc', bar, v[f0]).reshape(-1, v.shape[1]) for v in (u0, X0))
    dist, i = cKDTree(pu).query(uv1, k=8); sc = dist * 4 + np.linalg.norm(px[i] - X1[:, None], axis=2); near = i[np.arange(len(i)), sc.argmin(1)] // len(bar)
    # only sheets that share a line at LOD0 may be joined (lapel and vest, band and skirt only lie close)
    w, _e, _f, sheet = topo(X0, f0); n = sheet.max() + 1; hit = coo_matrix((np.ones(len(w)), (w, sheet)), (w.max() + 1, n)).tocsr(); hit.data[:] = 1; share = np.asarray((hit.T @ hit).todense()) >= 3; ed = np.unique(_e); pr = np.unique(np.c_[w[ed], sheet[ed], ed], axis=0); two = np.zeros(n, int); k = (pr[1:, 0] == pr[:-1, 0]) & (pr[1:, 1] == pr[:-1, 1]); np.add.at(two, pr[1:][k, 1], 1); np.fill_diagonal(share, two >= 3)      # diagonal: a chart that closes on itself (sleeve)
    return r0[near], sheet[f0[near, 0]], share
for q in next(m for m in d['meshes'] if m['name'] == node + '_LOD1')['primitives']:
    A = {k: read(i) for k, i in q['attributes'].items()}; F = read(q['indices']).reshape(-1, 3).astype(int); X = A['POSITION'].astype(float); start = len(topo(X, F)[1]); moved = added = 0
    X_ = X.copy(); RK, SHEET, SHARE = rank(q, A['TEXCOORD_0'].astype(float), X)                 # sheets as they were: joined borders must not become one sheet for the later rounds
    UV = lambda: A['TEXCOORD_0'].astype(float); uvd = lambda x, y: np.linalg.norm(A['TEXCOORD_0'][x].astype(float) - A['TEXCOORD_0'][y])
    ok = lambda x, y: (SHEET[x] == SHEET[y] and uvd(x, y) < .002) or (SHARE[SHEET[x], SHEET[y]] and (SHEET[x] != SHEET[y] or uvd(x, y) > .03))      # first case: a hairline crack inside a chart
    # 1. mutual nearest border points of different sheets go to one place
    for _ in range(3):
        w, E, _f, _c = topo(X, F); v = np.unique(E); t = cKDTree(X[v]); done = set()
        D, I = t.query(X[v], k=min(24, len(v)), distance_upper_bound=REACH * .6); near = {}
        for i, a in enumerate(v):
            for dist, j in zip(D[i], I[i]):
                if np.isfinite(dist) and ok(v[j], a) and w[v[j]] != w[a]: near[a] = v[j]; break
        for a, c in near.items():
            if near.get(c) == a and a < c and w[a] not in done and w[c] not in done:
                done |= {w[a], w[c]}; ra, rc = RK[w == w[a]].min(), RK[w == w[c]].min(); a, c = (c, a) if rc < ra else (a, c); s = w == w[c]; far = np.flatnonzero(s & (RK == 0))
                if len(far) and np.linalg.norm(X_[far] - X[a], axis=1).max() > STAY: continue
                X[s] = X[a]; moved += 1
                for k in A:
                    if k[:6] in ('JOINTS', 'WEIGHT'): A[k][s] = A[k][a]
        if not done: break
    # 2. a border point that lies beside another sheet's open edge is added to that edge
    for _ in range(12):
        w, E, fe, _c = topo(X, F); v = np.unique(E); P0, P1 = X[E[:, 0]], X[E[:, 1]]; L = P1 - P0; ll = np.maximum((L ** 2).sum(1), 1e-12); used = set(); new = []
        for a in v:
            s = np.clip(((X[a] - P0) * L).sum(1) / ll, 0, 1); g = np.linalg.norm(P0 + s[:, None] * L - X[a], axis=1); g[~SHARE[SHEET[E[:, 0]], SHEET[a]] | ((SHEET[E[:, 0]] == SHEET[a]) & (np.minimum(np.linalg.norm(UV()[E[:, 0]] - UV()[a], axis=1), np.linalg.norm(UV()[E[:, 1]] - UV()[a], axis=1)) < .03)) | (s < .04) | (s > .96) | (w[E[:, 0]] == w[a]) | (w[E[:, 1]] == w[a])] = 9; i = g.argmin()
            if g[i] < REACH * .6 and fe[i] not in used: used.add(fe[i]); new.append((a, i, s[i]))
        if not new: break
        drop = []
        for a, i, s in new:
            p0, p1 = E[i]; tri = F[fe[i]]; p2 = next(x for x in tri if x not in (p0, p1)); m = len(X); hold = min(RK[w[:len(w)] == w[p0]].min(), RK[w == w[p1]].min()) < RK[w == w[a]].min(); at = (1 - s) * X[p0] + s * X[p1] if hold else X[a].copy()
            if not hold and RK[p0] == 0 and np.linalg.norm((1 - s) * X[p0] + s * X[p1] - at) > STAY: continue
            if hold: X[:len(w)][w == w[a]] = at
            X = np.r_[X, at[None]]; RK = np.r_[RK, RK[p0]]; w = np.r_[w, -m]; SHEET = np.r_[SHEET, SHEET[p0]]
            for k in A: A[k] = np.r_[A[k], A[k][a:a + 1] if k[:6] in ('JOINTS', 'WEIGHT') or k == 'POSITION' else ((1 - s) * A[k][p0:p0 + 1].astype(float) + s * A[k][p1:p1 + 1]).astype(A[k].dtype)]
            F[fe[i]] = [p0, m, p2]; F = np.r_[F, [[m, p1, p2]]]; added += 1
    # 3. small holes (3 to 5 open edges) left by the reduction itself: closed across the shortest line between two of their corners
    closed = 0
    for _ in range(4):
        w, E, _f, _c = topo(X, F); m = w.max() + 1; lab = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (m, m)), directed=False)[1]; at_ = np.zeros((m, 3)); at_[w] = X; deg = np.bincount(w[E].ravel(), minlength=m); hit = 0
        for l in np.unique(lab[w[E[:, 0]]]):
            c = np.flatnonzero((lab == l) & (deg > 0))
            if not 3 <= len(c) <= 5 or (deg[c] != 2).any(): continue
            dd = np.linalg.norm(at_[c][:, None] - at_[c], axis=2) + 9 * np.eye(len(c)); i, j = np.unravel_index(dd.argmin(), dd.shape)
            if dd[i, j] > .010: continue
            r = np.flatnonzero(w == c[i])[0]; k_ = (w == c[i]) | (w == c[j]); X[k_] = (at_[c[i]] + at_[c[j]]) / 2; hit += 1
            for k in A:
                if k[:6] in ('JOINTS', 'WEIGHT'): A[k][k_] = A[k][r]
        closed += hit
        if not hit: break
    print('small holes closed', closed)
    ar = np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1); F = F[ar > 1e-10]; w = topo(X, F)[0]; t = w[F]; r = t.argmin(1); key = np.stack([t[np.arange(len(t)), (r + k) % 3] for k in range(3)], 1); F = F[np.sort(np.unique(key, axis=0, return_index=True)[1])]; A['POSITION'] = X.astype('f4'); nn = A['NORMAL'].astype(float); A['NORMAL'] = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype('f4')
    mv = np.linalg.norm(X[:len(X_)] - X_, axis=1); print('ranks', np.bincount(RK), 'visible cloth moved: points', int((mv[RK[:len(X_)] == 0] > 5e-4).sum()), 'most mm', round(mv[RK[:len(X_)] == 0].max() * 1000, 1))
    print(node, 'LOD1 open border edges', start, '->', len(topo(X, F)[1]), 'points moved', moved, 'added', added, 'triangles', len(F)); assert len(X) < 65536
    q['attributes'] = {k: write(A[k], i) for k, i in q['attributes'].items()}; q['indices'] = write(F.reshape(-1, 1).astype(T[d['accessors'][q['indices']]['componentType']]), q['indices'])
d['buffers'][0]['byteLength'] = len(B) + (-len(B) % 4); B.extend(b'\0' * (-len(B) % 4)); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(path + '.tmp', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); os.replace(path + '.tmp', path)
