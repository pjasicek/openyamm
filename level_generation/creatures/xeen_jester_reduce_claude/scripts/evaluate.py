#!/usr/bin/env python3
"""Deformation error of mpqem steps over every clip (10 Hz): both ways between the posed source LOD0 and the posed
candidate (source vertices on cut faces -> candidate surface; 7 samples per new candidate face -> source surface), exact
point-triangle distances. Also the largest posed/rest area ratio of a candidate face against the source's, and the
lowest point per clip (floor). Limits (Highwayman batch): p99 <= 0.3 % and max <= 1.5 % of the height.
Usage: evaluate.py <source glb> <node> <mp npz>... [--hz 10] [--rigid]   -> prints one line per step, work/eval_<npz stem>.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

BARY = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float)
BARY /= BARY.sum(1, keepdims=True)


def closest(p, a, b, c):
    """closest points on triangles (a,b,c) to points p, all (n,3) (Ericson, Real-Time Collision Detection 5.1.5)"""
    ab = b - a; ac = c - a; ap = p - a
    d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
    bp = p - b; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
    cp = p - c; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = va + vb + vc; den = np.where(np.abs(den) < 1e-30, 1e-30, den)
    v = vb / den; w = vc / den
    res = a + ab * v[:, None] + ac * w[:, None]
    # edge and vertex regions
    m = (d1 <= 0) & (d2 <= 0); res[m] = a[m]
    m = (d3 >= 0) & (d4 <= d3); res[m] = b[m]
    m = (d6 >= 0) & (d5 <= d6); res[m] = c[m]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3); res[m] = (a + ab * t[:, None])[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6); res[m] = (a + ac * t[:, None])[m]
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-30, 1e-30, (d4 - d3) + (d5 - d6))
    res[m] = (b + (c - b) * t[:, None])[m]
    return res


def candidates(q, qpiece, X, T, piece, k=8):
    """(point, triangle) pairs: every triangle round the k nearest used vertices of the point's own piece (connected
    part: a vertex beside the bowstring at rest must not be measured against the string once the string moves)"""
    vf = [[] for _ in range(len(X))]
    for f, t in enumerate(T):
        for v in t:
            vf[v].append(f)
    used = np.unique(T); fpiece = piece[T[:, 0]]; cen = X[T].mean(1)
    qi, fi = [], []
    for pc in np.unique(qpiece):
        uv = used[piece[used] == pc]; sel = np.flatnonzero(qpiece == pc); fp = np.flatnonzero(fpiece == pc)
        _, nn = cKDTree(X[uv]).query(q[sel], min(k, len(uv)))
        nn = uv[nn.reshape(len(sel), -1)]
        # plus the faces with the nearest centroids: on a thin shell (a 6 mm cape) the nearest vertices of a coarse
        # candidate can all lie on the far side
        _, nf = cKDTree(cen[fp]).query(q[sel], min(2 * k, len(fp)))
        nf = fp[nf.reshape(len(sel), -1)]
        for i, row, frow in zip(sel, nn, nf):
            s = set(frow.tolist())
            for v in row:
                s.update(vf[v])
            qi.append(np.full(len(s), i)); fi.append(np.fromiter(s, np.int64, len(s)))
    return np.concatenate(qi), np.concatenate(fi)


def pieces(X, T):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    key = np.unique(np.round(X, 5), axis=0, return_inverse=True)[1].reshape(-1); TF = key[T]; n = key.max() + 1
    r = np.concatenate([TF[:, 0], TF[:, 1], TF[:, 2]]); c = np.concatenate([TF[:, 1], TF[:, 2], TF[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
    return lab[key]


def dist(q, X, T, qi, fi, n):
    a, b, c = (X[T[fi, i]] for i in range(3))
    d = np.linalg.norm(q[qi] - closest(q[qi], a, b, c), axis=1)
    out = np.full(n, np.inf); np.minimum.at(out, qi, d)
    return out


def area(X, T):
    return np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=-1) / 2


def main():
    args = sys.argv[1:]
    hz = 10.0
    if '--hz' in args:
        i = args.index('--hz'); hz = float(args[i + 1]); del args[i:i + 2]
    src, node_name, npzs = args[0], args[1], args[2:]
    g = Glb(src); model = Model(g)
    prims = model.primitives
    offs = np.cumsum([0] + [len(p['positions']) for p in prims])
    X0 = np.concatenate([p['positions'] for p in prims])
    T0 = np.concatenate([p['triangles'] + o for p, o in zip(prims, offs)])
    poses = []
    if model.clips:
        for clip in model.clips:
            t1 = model.clip_times(clip)[-1]
            for t in np.append(np.arange(0, t1, 1 / hz), t1):
                poses.append((clip, round(float(t), 3), np.concatenate([p for p, _ in model.skinned_positions(model.world(model.sample(clip, t)))])))
    else:
        poses.append(('rest', 0.0, np.concatenate([p for p, _ in model.skinned_positions(model.world({}))])))
    height = X0[:, 1].max() - X0[:, 1].min()
    lim99, limmax = 0.003 * height, 0.015 * height
    key0 = {tuple(sorted(t)) for t in T0.tolist()}
    piece = pieces(X0, T0)
    src_ratio = max(float(np.max(area(X, T0) / np.maximum(area(X0, T0), 1e-12))) for _, _, X in poses)
    print(f'SOURCE {Path(src).name} tris {len(T0)} height {height:.4f} poses {len(poses)} limits p99 {lim99*1000:.2f} max {limmax*1000:.2f} mm, '
          f'source max area ratio {src_ratio:.2f}', flush=True)
    for npz in npzs:
        d = np.load(npz)
        T1 = np.concatenate([d[f'p{i}'] + offs[i] for i in range(len(prims))])
        key1 = {tuple(sorted(t)) for t in T1.tolist()}
        gone = np.array([k not in key1 for k in map(tuple, np.sort(T0, 1).tolist())])
        new = np.array([k not in key0 for k in map(tuple, np.sort(T1, 1).tolist())])
        qv = np.unique(T0[gone]); Tn = T1[new]
        qa, fa = candidates(X0[qv], piece[qv], X0, T1, piece)                       # source vertices -> candidate surface
        ns = np.einsum('sk,fkc->fsc', BARY, X0[Tn]).reshape(-1, 3)
        qb, fb = candidates(ns, np.repeat(piece[Tn[:, 0]], len(BARY)), X0, T0, piece)                           # samples of new faces -> source surface
        worst = (0, None); allv = []; per_clip = {}
        ratio = 0.0
        for clip, t, X in poses:
            da = dist(X[qv], X, T1, qa, fa, len(qv))
            sb = np.einsum('sk,fkc->fsc', BARY, X[Tn]).reshape(-1, 3)
            db = dist(sb, X, T0, qb, fb, len(sb))
            e = np.concatenate([da, db]); allv.append(e)
            m = float(e.max())
            if m > worst[0]:
                i = int(e.argmax()); pt = X[qv[i]] if i < len(qv) else sb[i - len(qv)]
                worst = (m, f'{clip}:{t}', np.round(X0[qv[i]] if i < len(qv) else ns[i - len(qv)], 3).tolist())
            ratio = max(ratio, float(np.max(area(X, Tn) / np.maximum(area(X0, Tn), 1e-12))) if len(Tn) else 0.0)
            lo0 = float(X[np.unique(T0), 1].min()); lo1 = float(X[np.unique(T1), 1].min())
            pc = per_clip.setdefault(clip, [9, 9, 0.0]); pc[0] = min(pc[0], lo0); pc[1] = min(pc[1], lo1)
        allv = np.concatenate(allv)
        p99, mx = float(np.percentile(allv, 99)), float(allv.max())
        # p99 over every source vertex and every new-face sample (unaffected vertices err 0), as the earlier ladders
        p99_all = float(np.percentile(np.concatenate([allv, np.zeros(len(poses) * (len(X0) - len(qv)))]), 99))
        res = {'tris': int(len(T1)), 'new_faces': int(new.sum()), 'p99_mm': round(p99_all * 1000, 2), 'p99_affected_mm': round(p99 * 1000, 2), 'max_mm': round(mx * 1000, 2),
               'worst_at': worst[1], 'worst_rest_point': worst[2], 'max_area_ratio_new': round(ratio, 2),
               'source_max_area_ratio': round(src_ratio, 2),
               'lowest_cm': {c: [round(v[0] * 100, 2), round(v[1] * 100, 2)] for c, v in per_clip.items()},
               'pass': bool(p99_all <= lim99 and mx <= limmax)}
        Path(HERE / 'work' / f'eval_{Path(npz).stem}.json').write_text(json.dumps(res, indent=1))
        print(f"STEP {Path(npz).stem}: tris {res['tris']} p99 {res['p99_mm']} (affected {res['p99_affected_mm']}) max {res['max_mm']} mm at {res['worst_at']} "
              f"{res['worst_rest_point']}, area ratio new {res['max_area_ratio_new']} (source {src_ratio:.2f}) "
              f"{'PASS' if res['pass'] else 'fail'}", flush=True)
        dl = {c: v for c, v in res['lowest_cm'].items() if abs(v[0] - v[1]) > 0.05}
        if dl:
            print('   lowest point differs (cm, source/candidate):', dl)


if __name__ == '__main__':
    main()
