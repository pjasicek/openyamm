#!/usr/bin/env python3
"""Skin weights for the bear (heat weights failed: Neck1 and Tail1 took the torso).

1. Label: each vertex goes to the nearest bone segment allowed by region rules (side for legs and scapulae, height
   bands for the leg segments, head/neck/tail by Y); torso bones are favoured by DIST_TORSO. Pieces -> Head.
2. Blend: Gaussian smoothing (Euclidean, per-bone sigma) where a vertex only takes weight from bones equal to its own
   label or its label's parent/children, so left and right legs never mix and paws stay compact.
3. Keep the 4 largest weights, normalise. Writes an npz (index, bone names, weights) for apply_weights.py.

    weights_bear.py <dump.npz> <out.npz>
"""
import sys

import numpy as np
from scipy.spatial import cKDTree

d = np.load(sys.argv[1])
co, piece = d['co'], d['piece']
names = [str(n) for n in d['names']]
parents = [str(p) for p in d['parents']]
H, T = d['heads'], d['tails']
nb = len(names)
idx = {n: i for i, n in enumerate(names)}

DIST_TORSO = 0.8
LIMB_ROOT = 1.1
x, y, z = co[:, 0], co[:, 1], co[:, 2]
inf = np.inf


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


D = np.stack([seg_dist(co, H[i], T[i]) for i in range(nb)], 1)
for i, n in enumerate(names):
    side = 1 if n.endswith('_L') else -1 if n.endswith('_R') else 0
    if side:
        D[side * x < -0.01, i] = inf
    if n.startswith(('FrontPaw', 'HindPaw')):
        D[z > 0.13, i] = inf
    if n.startswith(('ForeArm', 'Shin')):
        D[z > 0.26, i] = inf
    if n.startswith(('UpperArm', 'Thigh')):
        D[z > 0.47, i] = inf
    # The chest and flanks lean toward the torso (hard capsules tore the leg tops: stress4).
    if n.startswith(('UpperArm', 'Thigh')):
        D[:, i] *= LIMB_ROOT
    if n.startswith('Scapula'):
        D[(z < 0.28) | (np.abs(x) < 0.03), i] = inf
    if n == 'Head':
        D[y > -0.31, i] = inf
        D[y < -0.36, i] *= 0.6          # the skull and cheeks in front of the ears belong to the head
    if n == 'Neck1':
        D[(y > -0.16) | (y < -0.42), i] = inf
        D[y > -0.36, i] *= DIST_TORSO   # the neck between the shoulders and the ears
    if n == 'Tail1':
        D[(y < 0.44) | (z < 0.33), i] = inf
    if n.startswith('Spine'):
        D[:, i] *= DIST_TORSO
label = np.argmin(D, 1)
label[piece] = idx['Head']
print('LABELS', {names[b]: int((label == b).sum()) for b in range(nb)})

SIGMA = {}
for n in names:
    SIGMA[n] = 0.07 if n.startswith(('Spine', 'Neck')) else 0.05 if n.startswith(('Scapula', 'Tail', 'Head')) \
        else 0.035 if n.startswith(('UpperArm', 'Thigh')) else 0.03 if n.startswith(('ForeArm', 'Shin')) else 0.02
related = np.eye(nb, dtype=bool)
for i, p in enumerate(parents):
    # a bone blends with its parent and grandparent (Spine3 -> Scapula -> UpperArm), and they with it
    for _ in range(2):
        if not p:
            break
        related[i, idx[p]] = related[idx[p], i] = True
        p = parents[idx[p]]

tree = cKDTree(co)
W = np.zeros((len(co), nb))
rmax = 3 * max(SIGMA.values())
for v, nbrs in enumerate(tree.query_ball_point(co, rmax)):
    if piece[v]:
        W[v, idx['Head']] = 1
        continue
    nbrs = np.array(nbrs)
    nbrs = nbrs[~piece[nbrs]]
    lab = label[nbrs]
    ok = related[label[v], lab]
    nbrs, lab = nbrs[ok], lab[ok]
    sig = np.array([SIGMA[names[b]] for b in lab])
    dd = np.linalg.norm(co[nbrs] - co[v], axis=1)
    w = np.exp(-0.5 * (dd / sig) ** 2)
    np.add.at(W[v], lab, w)
W /= W.sum(1, keepdims=True)
top = np.argsort(-W, 1)[:, :4]
Wt = np.take_along_axis(W, top, 1)
Wt[Wt < 0.02] = 0
Wt /= Wt.sum(1, keepdims=True)
np.savez(sys.argv[2], top=top, w=Wt, names=np.array(names))
dom = top[:, 0]
print('DOMINANT', {names[b]: int((dom == b).sum()) for b in range(nb)})
print('MULTI', 'verts with >1 influence', int((Wt[:, 1] > 0).sum()), 'of', len(co))
