#!/usr/bin/env python3
"""Skin weights of a decimated Cerberus candidate (REA_WEIGHTS=group in reduce_ladder.py reads the output).
Source vertices (src_index >= 0) keep their source weights exactly. A new vertex takes the weights interpolated at the
closest point of the source surface **of its own decimation group** (work/groups.npy: one head's upper shell, its lower
jaw, its upper or lower teeth, tongue, neck; paws, legs, tail, torso). So a lower-lip vertex never takes the upper lip's
Head weights, a side head never the centre head's, and a tooth only its own row's (the three heads share UV texels, so a
UV lookup would be ambiguous; a plain nearest-face transfer can cross the lips).
Usage: group_weights.py <ratio,...>  (work/mesh_in.npz, src_weights.npz, groups.npy, mesh_r<NN>.npz -> weights_r<NN>.npz)"""
import sys
import numpy as np
from scipy.spatial import cKDTree



def closest_on_triangles(p, a, b, c):
    """Closest points of points p (n,3) on triangles (n,3) each; returns barycentric (n,3) (Ericson 5.1.5)."""
    ab, ac, ap = b - a, c - a, p - a
    d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
    bp = p - b; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
    cp = p - c; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    n = len(p); bary = np.zeros((n, 3)); done = np.zeros(n, bool)

    def put(mask, u, v, w):
        m = mask & ~done
        bary[m] = np.stack([u, v, w], 1)[m]; done[m] = True
    one, zero = np.ones(n), np.zeros(n)
    put((d1 <= 0) & (d2 <= 0), one, zero, zero)
    put((d3 >= 0) & (d4 <= d3), zero, one, zero)
    with np.errstate(divide='ignore', invalid='ignore'):
        v = d1 / (d1 - d3); put((vc <= 0) & (d1 >= 0) & (d3 <= 0), 1 - v, v, zero)
        put((d6 >= 0) & (d5 <= d6), zero, zero, one)
        w = d2 / (d2 - d6); put((vb <= 0) & (d2 >= 0) & (d6 <= 0), 1 - w, zero, w)
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); put((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0), zero, 1 - w, w)
        den = 1 / (va + vb + vc); v = vb * den; w = vc * den
    put(np.ones(n, bool), 1 - v - w, v, w)
    return np.nan_to_num(bary)




def clean_teeth(W, sf):
    """Source rig fault (all three heads): one vertex of a lower front tooth (66 faces, Jaw) is weighted 100 % to Head,
    so in Bite and Pounce it stays with the skull and the tooth stretches into a thin spike about 5 cm long. A tooth
    is rigid on its row's bone: a tooth vertex whose dominant bone differs from its piece's takes the median weights of
    the piece's other vertices. Every other vertex keeps its source weights."""
    import collections
    piece = np.load('work/face_piece.npy'); kind = np.load('work/regions.npz')['kind']
    W = W.copy(); fixed = []
    for p in np.unique(piece[kind == 'teeth']):
        vid = np.unique(sf[piece == p]); dom = W[vid].argmax(1)
        major = collections.Counter(dom.tolist()).most_common(1)[0][0]
        odd = vid[dom != major]
        if len(odd):
            W[odd] = np.median(W[vid[dom == major]], 0); fixed += odd.tolist()
    print('TEETH weight fault fixed on source vertices', fixed)
    return W


def main():
    s = np.load('work/mesh_in.npz'); sw = np.load('work/src_weights.npz'); W = sw['weights']
    sv, sf = s['verts'], s['faces']; sg = np.load('work/groups.npy')
    W = clean_teeth(W, sf)
    trees = {}
    for label in np.unique(sg):
        ids = np.flatnonzero(sg == label)
        trees[label] = (ids, cKDTree(sv[sf[ids]].mean(1)))
    for r in [float(x) for x in sys.argv[1].split(',')]:
        tag = int(round(r * 100)); d = np.load(f'work/mesh_r{tag}.npz'); v, f, grp = d['verts'], d['faces'], d['group']
        sidx = d['src_index']
        vgroup = np.full(len(v), -9)
        for k in range(3):
            vgroup[f[:, k]] = np.where(vgroup[f[:, k]] == -9, grp, vgroup[f[:, k]])
        out = np.zeros((len(v), W.shape[1]), np.float32)
        exact = sidx >= 0
        out[exact] = W[sidx[exact]]
        dist = np.zeros(len(v)); worst = 0.0
        for label in np.unique(vgroup[~exact]):
            vid = np.flatnonzero(~exact & (vgroup == label))
            ids, tree = trees[label]
            k = min(16, len(ids))
            _, near = tree.query(v[vid], k)
            near = near.reshape(len(vid), -1)
            best = np.full(len(vid), np.inf); bw = np.zeros((len(vid), W.shape[1]), np.float32)
            for j in range(near.shape[1]):
                tri = sf[ids[near[:, j]]]
                bary = closest_on_triangles(v[vid], sv[tri[:, 0]], sv[tri[:, 1]], sv[tri[:, 2]])
                q = (bary[:, :, None] * sv[tri]).sum(1)
                dd = np.linalg.norm(q - v[vid], axis=1)
                better = dd < best
                best[better] = dd[better]
                bw[better] = (bary[better, :, None] * W[tri[better]]).sum(1)
            out[vid] = bw; dist[vid] = best
        out /= np.maximum(out.sum(1, keepdims=True), 1e-9)
        np.savez(f'work/weights_r{tag}.npz', weights=out, names=sw['names'])
        print('GROUP_WEIGHTS', r, 'vertices', len(v), 'exact', int(exact.sum()), 'interpolated', int((~exact).sum()),
              'max surface distance mm', round(float(dist.max()) * 1000, 2))


if __name__ == '__main__':
    main()
