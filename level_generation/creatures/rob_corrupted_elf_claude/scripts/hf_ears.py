"""Head-fix lane: the elf ears from Meshy's fitted full-head model (work/heads/hair/cap_class.npz: P, T in glTF metres,
fitted onto our head by fit_cap.py). Pieces of the model's surface that stand out of our skull at the ear zone:
triangles (any label but the dropped collar 0) whose centroid lies in the ear box per side and farther than --stand
from our head shell, grown to their connected region within the box; the root ring (the region's open boundary) is
pulled onto our skin (closest point on our head shell, --sink metres inside) so the ear grows out of the head.
Writes <out npz>: P, T (both ears, outward winding as Meshy's), side (+1 figure's left / -1 right per triangle),
root (per vertex: 1 on the moved root ring).
Usage: hf_ears.py <cap_class npz> <head npz> <out npz> [--stand 0.006] [--sink 0.002] [--box y0,y1,z0,z1]
       [--xmin 0.072] [--scale 1.0]"""
import argparse

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument('cls')
ap.add_argument('head')
ap.add_argument('out')
ap.add_argument('--stand', type=float, default=0.006)
ap.add_argument('--core', type=float, default=0.0)
ap.add_argument('--sink', type=float, default=0.002)
ap.add_argument('--box', default='1.425,1.585,-0.05,0.06')
ap.add_argument('--xmin', type=float, default=0.070)
ap.add_argument('--x0', type=float, default=-0.007)
a = ap.parse_args()
y0, y1, z0, z1 = [float(v) for v in a.box.split(',')]
d = np.load(a.cls)
P, T, lab = d['P'].astype(float), d['T'].astype(int), d['label']
h = np.load(a.head)
HP, HT = h['P'].astype(float), h['T'].astype(int)
# dense samples of our head for distances
bary = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
S = np.einsum('kb,tbc->tkc', bary, HP[HT]).reshape(-1, 3)
tree = cKDTree(S)
c = P[T].mean(1)
dist, _ = tree.query(c)
xr = c[:, 0] - a.x0
inbox = (np.abs(xr) > a.xmin) & (c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1) & (lab != 0)
seed = inbox & (dist > a.stand)
# connected regions of in-box triangles (shared vertices)
idx = np.flatnonzero(inbox)
r = np.repeat(np.arange(len(idx)), 3)
cols = T[idx].ravel()
A = coo_matrix((np.ones(len(r)), (r, cols)), shape=(len(idx), len(P))).tocsr()
adj = (A @ A.T)
nc, comp = connected_components(adj, directed=False)
keep_comp = set(comp[np.isin(idx, np.flatnonzero(seed))])
keep = np.zeros(len(T), bool)
keep[idx[np.isin(comp, list(keep_comp))]] = True
keep &= dist >= a.core
# per side, keep only the largest component
sel = np.flatnonzero(keep)
side = np.sign(c[sel, 0] - a.x0)
final = []
for s in (1, -1):
    ss = sel[side == s]
    sub = np.isin(idx, ss)
    comps = comp[sub]
    if len(comps) == 0:
        continue
    best = np.bincount(comps).argmax()
    final.append(idx[sub][comps == best])
    print('side', s, 'tris', (comps == best).sum(), 'of', len(ss))
tri = np.concatenate(final)
V, Tl = np.unique(T[tri], return_inverse=True)
Tl = Tl.reshape(-1, 3)
EP = P[V].copy()
# open boundary of the kept region: edges used once
e = np.sort(np.concatenate([Tl[:, [0, 1]], Tl[:, [1, 2]], Tl[:, [2, 0]]]), axis=1)
u, cnt = np.unique(e, axis=0, return_counts=True)
bnd = np.unique(u[cnt == 1])
root = np.zeros(len(EP), bool)
root[bnd] = True
# pull the root ring onto our skin, sink a little: closest sample, move along to it plus sink along the inward normal
dd, ii = tree.query(EP[root])
tgt = S[ii]
cen = HP.mean(0)
inward = cen - tgt
inward /= np.linalg.norm(inward, axis=1, keepdims=True)
EP[root] = tgt + inward * a.sink
# relax the ring's neighbours a little toward the moved ring (one Laplacian pass on non-root vertices near it)
nbr = [[] for _ in range(len(EP))]
for t in Tl:
    for i in range(3):
        nbr[t[i]].append(t[(i + 1) % 3])
        nbr[t[i]].append(t[(i + 2) % 3])
near_root = np.array([(not root[i]) and any(root[j] for j in nbr[i]) for i in range(len(EP))])
EP2 = EP.copy()
for i in np.flatnonzero(near_root):
    m = EP[list(set(nbr[i]))].mean(0)
    EP2[i] = 0.5 * EP[i] + 0.5 * m
EP = EP2
sides = np.sign(EP[Tl].mean(1)[:, 0] - a.x0)
np.savez_compressed(a.out, P=EP, T=Tl, side=sides, root=root.astype(np.uint8))
print('ears', len(Tl), 'tris', len(EP), 'verts', 'root verts', root.sum(), 'moved mean', dd.mean().round(4),
      'max', dd.max().round(4))
for s in (1, -1):
    q = EP[np.unique(Tl[sides == s])]
    print('side', s, 'bbox', q.min(0).round(3), q.max(0).round(3))
