"""same0.py <before.glb> <new.glb>: which LOD0 triangles of the old file are in the new one with all vertex bytes equal (position, normal, UV, joints, weights), per part; for the missing ones how many pixels hidden.py ever gave them."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np, glb
from parts import V, g, names, P; from scipy.spatial import cKDTree
seen = np.load(P / 'work/reduce/hidden.npz')['seen']; tree = cKDTree(V[g['f']].mean(1))
def tris(f):
    d, B = glb.load(f); out = []
    for k, p in enumerate(d['meshes'][0]['primitives']):
        at = p['attributes']; T = glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int); X = glb.acc(d, B, at['POSITION']); b = [glb.acc(d, B, at[a]) for a in sorted(at)]; v = [b''.join(x[i].tobytes() for x in b) for i in range(len(X))]; out.append((k, X[T].mean(1), [b''.join(sorted(v[i] for i in t)) for t in T], X[T]))
    return out
old, new = tris(sys.argv[1]), tris(sys.argv[2]); tot = {}
for (k, c, h, x), (_, _, n, _) in zip(old, new):
    n = set(n); _, i = tree.query(c); r = np.array([q in n for q in h]); lab = names[i]; ce = x.mean(1); hand = (lab == 'Skin') & (ce[:, 0] < -.455); neck = (lab == 'Skin') & (np.abs(ce[:, 0]) < .19) & (ce[:, 1] > 1.25)
    for l in np.unique(lab): m = lab == l; tot[(k, l)] = (int(m.sum()), int((m & ~r).sum()), int((m & ~r & (seen[i] > 0)).sum()))
    for w, m in (('right hand and fingers', hand), ('neck and collar skin of the body', neck)) if k == 0 else (): tot[(k, w)] = (int(m.sum()), int((m & ~r).sum()), int((m & ~r & (seen[i] > 0)).sum()))
for q, v in tot.items(): print(q, 'old', v[0], 'missing', v[1], 'of them ever seen', v[2])
