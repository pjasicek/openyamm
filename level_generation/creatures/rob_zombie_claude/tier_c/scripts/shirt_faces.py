"""Shirt faces of the tier C body (brief point 4): faces of the main skin piece (the one with the head) whose new paint
is shirt: the share of cloth texels (compose_body classes brown, dark, pale) among 7 samples per face (corners,
centroid, edge midpoints-to-centroid) on the 2K class map; then smoothed on the face graph (majority of the face and
its edge neighbours, 3 rounds), islands under 12 faces dropped, holes under 12 faces filled. Faces below the belt
line (y < 0.93) and the hands/forearms (dominant forearm/hand/finger joints) are never shirt.
Writes work/shirt_faces.npz (shirt: bool per body_c_v1 face) and prints counts. Usage: python3 shirt_faces.py"""
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

C = Path(__file__).resolve().parents[1]
b = np.load(C / 'work' / 'body_c_v1.npz')
cls = np.load(C / 'work' / 'body_classes_2k.npz')['cls']
tri, uv, part, vpos, w = b['tri'], b['uv'], b['part'], b['vpos'], b['w']
jn = [str(n) for n in b['joint_names']]
F = len(tri)
# piece of each face
nv = len(vpos)
e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]]])
_, vl = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv)), directed=False)
fl = vl[tri[:, 0]]
main = np.bincount(fl[part == 1]).argmax()
# samples
bw = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6],
               [1 / 6, 1 / 6, 2 / 3]])
pts = np.einsum('sk,fkc->fsc', bw, uv)
px = np.clip((pts * 2048).astype(int), 0, 2047)
c = cls[px[..., 1], px[..., 0]]
cloth = np.isin(c, [3, 4, 5]).mean(1)
domj = np.array([jn[k] for k in np.argmax(w, 1)])
lowarm = np.array([any(s in n for s in ('Forearm', 'Hand', 'Finger')) for n in domj])
cen = vpos[tri].mean(1)
allowed = (fl == main) & (part == 0) & (cen[:, 1] > 0.93) & ~lowarm[tri].any(1)
shirt = allowed & (cloth > 0.5)
# face adjacency by shared edges
edges = {}
for f, t in enumerate(tri):
    for k in range(3):
        a_, b_ = sorted((t[k], t[(k + 1) % 3]))
        edges.setdefault((a_, b_), []).append(f)
nb = [[] for _ in range(F)]
for fs in edges.values():
    for x in fs:
        for y in fs:
            if x != y:
                nb[x].append(y)
for _ in range(3):
    new = shirt.copy()
    for f in np.nonzero(allowed)[0]:
        votes = [shirt[f]] + [shirt[g] for g in nb[f]]
        new[f] = np.mean(votes) > 0.5
    shirt = new


def islands(mask):
    ids = np.nonzero(mask)[0]
    idx = {f: k for k, f in enumerate(ids)}
    r, cc = [], []
    for f in ids:
        for g in nb[f]:
            if g in idx:
                r.append(idx[f])
                cc.append(idx[g])
    n = len(ids)
    _, lab = connected_components(coo_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)), directed=False)
    return ids, lab


ids, lab = islands(shirt)
sizes = np.bincount(lab)
shirt[ids[sizes[lab] < 12]] = False
ids, lab = islands(allowed & ~shirt)
sizes = np.bincount(lab)
shirt[ids[sizes[lab] < 12]] = True
np.savez(C / 'work' / 'shirt_faces.npz', shirt=shirt)
vis = part.copy()
vis[shirt] = 7
np.savez(C / 'work' / 'shirt_view.npz', vpos=vpos, tri=tri, part=vis)
print('SHIRT faces', int(shirt.sum()), 'of allowed', int(allowed.sum()), 'islands', len(np.unique(islands(shirt)[1])))
