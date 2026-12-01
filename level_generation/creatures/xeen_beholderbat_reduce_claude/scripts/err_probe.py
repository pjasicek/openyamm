#!/usr/bin/env python3
"""Per-group deviation of a mpqem step: every source GLB vertex's distance to the candidate surface (exact point-triangle
distance to the K nearest candidate faces by centroid), posed at HZ over every clip. Candidate corners are source vertices with
their own weights, so the source -> candidate direction is the whole error. Usage: err_probe.py <mp npz> <sets tag> [HZ]"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts')); sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
import bglbio as gb  # noqa: E402
from cfg import SRC, NODE  # noqa: E402
K = 48


def pt_tri(p, a, b, c):
    """distance from points p (n,3) to triangles (n,k,3) a,b,c -> (n,k)  (Ericson's closest point)"""
    p = p[:, None]
    ab, ac, ap = b - a, c - a, p - a
    d1 = (ab * ap).sum(-1); d2 = (ac * ap).sum(-1)
    bp = p - b; d3 = (ab * bp).sum(-1); d4 = (ac * bp).sum(-1)
    cp = p - c; d5 = (ab * cp).sum(-1); d6 = (ac * cp).sum(-1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v = vb / den; w = vc / den
    q = a + ab * v[..., None] + ac * w[..., None]
    # edges / vertices
    def seg(x, y):
        e = y - x; t = np.clip(((p - x) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-30), 0, 1)
        return x + e * t[..., None]
    inside = (va >= 0) & (vb >= 0) & (vc >= 0)
    cand = [seg(a, b), seg(b, c), seg(c, a)]
    dd = np.stack([np.linalg.norm(p - x, axis=-1) for x in cand], 0).min(0)
    di = np.linalg.norm(p - q, axis=-1)
    return np.where(inside, di, dd)


def main():
    mp = np.load(sys.argv[1]); sets = np.load(HERE / 'work' / f'glb_sets_{sys.argv[2]}.npz'); HZ = float(sys.argv[3]) if len(sys.argv) > 3 else 10
    doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == NODE and 'mesh' in n)
    pr = gb.prims(doc, b, node['mesh'])[0]; T0 = pr['T']; T1 = mp[pr['material']].astype(np.int64)
    group = sets['group'].copy(); group[sets['keep']] = -1
    vg = np.full(len(pr['POSITION']), -1); 
    for k in range(3):
        vg[T0[:, k]] = np.maximum(vg[T0[:, k]], group)
    used = np.zeros(len(vg), bool); used[T1.ravel()] = True
    m = Model(Glb(str(SRC))); res = {}
    n_ = 8; i_, j_ = np.meshgrid(np.arange(n_ + 1), np.arange(n_ + 1)); k_ = i_ + j_ <= n_
    BW = np.stack([i_[k_], j_[k_], n_ - i_[k_] - j_[k_]], 1) / n_; SF = np.repeat(np.arange(len(T1)), len(BW))
    worst = {}
    for clip in m.clips:
        t1 = m.clip_times(clip)[-1]
        for t in np.append(np.arange(0, t1, 1 / HZ), t1):
            X = m.skinned_positions(m.world(m.sample(clip, t)))[0][0]
            # candidate faces near each point: faces of the K nearest surface samples (barycentric grid, BW per edge), so long thin
            # faces (collapsed bone tubes) are found from any part of their length, not only from their centroid
            # exact: every candidate face whose bounding sphere comes within the running bound (sampled K-nearest was not enough)
            q = np.flatnonzero(~used)
            smp = np.einsum('sk,fkc->fsc', BW, X[T1]).reshape(-1, 3); tree = cKDTree(smp)
            _, si = tree.query(X[q], K); idx = SF[si]
            d = pt_tri(X[q], X[T1[idx, 0]], X[T1[idx, 1]], X[T1[idx, 2]]).min(1)          # upper bound
            cen = X[T1].mean(1); rad = np.linalg.norm(X[T1] - cen[:, None], axis=-1).max(1); ctree = cKDTree(cen)
            for n_, v in enumerate(q):
                cand = ctree.query_ball_point(X[v], d[n_] + rad.max())
                cand = np.array([f for f in cand if np.linalg.norm(cen[f] - X[v]) - rad[f] <= d[n_]], np.int64)
                if len(cand):
                    d[n_] = min(d[n_], pt_tri(X[[v]], X[T1[cand, 0]][None], X[T1[cand, 1]][None], X[T1[cand, 2]][None]).min())
            for g in np.unique(vg[q]):
                s = vg[q] == g; res.setdefault(int(g), []).append(d[s])
                j = int(np.argmax(np.where(s, d, -1)))
                if d[j] > worst.get(int(g), (0,))[0]:
                    worst[int(g)] = (float(d[j]), f'{clip}:{t:.2f}', pr['POSITION'][q[j]].round(3).tolist())
    for g, arr in sorted(res.items()):
        a = np.concatenate(arr) * 1000
        print(f'group {g:2d}: removed-vertex samples {len(a):7d}  p50 {np.percentile(a, 50):.2f}  p99 {np.percentile(a, 99):.2f}  max {a.max():.2f} mm  '
              f'worst at {worst[g][1]} rest {worst[g][2]}')


if __name__ == '__main__':
    main()
