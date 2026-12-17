"""Which body part a hand touches: at given clip times, the hand vertices (dominant joint on that side's Hand/fingers)
within 3 cm of a non-arm vertex, and the dominant joints of those body vertices with the inside depth along the body
vertex normal. Args: <glb> <clip> <side token, e.g. ' R '> <times comma>"""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
g = Glb(Path(sys.argv[1])); m = Model(g); clip, tok = sys.argv[2], sys.argv[3]
names = [n.get('name') or '' for n in g.json['nodes']]
prs = [p for p in m.primitives if p['skinned']]
pr = prs[0]
J, W = pr['joints'], pr['weights']; dom = np.array([m.joints[j] for j in J[np.arange(len(J)), W.argmax(1)]])
dn = np.array([names[j] for j in dom])
hand = np.array([tok in n and any(k in n for k in ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')) for n in dn])
arm = np.array([(tok in n) and any(k in n for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')) for n in dn])
body = ~arm
tri = pr['triangles']
for t in [float(x) for x in sys.argv[4].split(',')]:
    W_ = m.world(m.sample(clip, t)); pos = m.skinned_positions(W_)[0][0]
    vn = np.zeros_like(pos); a, b, c = (pos[tri[:, k]] for k in range(3)); fn = np.cross(b - a, c - a)
    for k in range(3): np.add.at(vn, tri[:, k], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    bt = np.nonzero(body[tri].all(1))[0]                       # body faces: centroid samples with face normals
    cen = pos[tri[bt]].mean(1); fnn = fn[bt] / np.maximum(np.linalg.norm(fn[bt], axis=1, keepdims=True), 1e-12)
    tree = cKDTree(cen)
    d, k = tree.query(pos[hand], k=1)
    near = d < 0.03
    depth = np.einsum('ij,ij->i', cen[k[near]] - pos[hand][near], fnn[k[near]])
    inside = depth > 0.005
    c = Counter(dn[tri[bt[k[near][inside]], 0]])
    print(f'{clip} t={t:.3f} hand verts near {int(near.sum())} inside {int(inside.sum())} max depth {depth.max() if len(depth) else 0:.3f}', c.most_common(5))
