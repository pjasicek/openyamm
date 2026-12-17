#!/usr/bin/env python3
"""Which body part is a hand inside? For one clip and side, at each 48 fps frame with a hand vertex over 1 cm inside
(arm_hand_gate.py's exact test against the outer body faces), prints the depth and the dominant joints of the faces
the deepest hand vertices are behind. Args: <glb> <clip> <L|R>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model
from detached_parts_audit import closest_on_triangles
from outer_surface import outer_faces
GLB, CLIP, SIDE = sys.argv[1:4]
glb = Glb(Path(GLB)); model = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
jn = [names[j] for j in model.joints]
P = model.primitives
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for pr in [P[k] for k in USE]:
    tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
tok = ' %s ' % SIDE
arm = np.array([tok in d and any(k in d for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger')) for d in dom])
hand = np.array([tok in d and ('Hand' in d or 'Finger' in d) for d in dom])
body_f = np.where(~arm[tris].any(1))[0]


def posed(t):
    w = model.world(model.sample(CLIP, float(t)) if CLIP != '-' else {})
    sp = model.skinned_positions(w)
    return np.concatenate([sp[k][0] for k in USE])


rest = posed(0) if CLIP == '-' else None
X0 = np.concatenate([model.skinned_positions(model.world({}))[k][0] for k in USE])
body_f = body_f[outer_faces(X0, tris, body_f)]
hv = np.where(hand)[0]
dur = max(model.clip_times(CLIP))
for k, t in enumerate(np.arange(0, dur + 1e-6, 1 / 48)):
    X = posed(t)
    T = X[tris[body_f]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    pts = X[hv]
    _, near = cKDTree((a + b + c) / 3).query(pts, k=40)
    q, _ = closest_on_triangles(np.repeat(pts, 40, 0), a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(np.repeat(pts, 40, 0) - q, axis=1).reshape(near.shape)
    best = d.argmin(1); rows = np.arange(len(pts))
    fb = near[rows, best]
    side = np.einsum('ij,ij->i', pts - q.reshape(*near.shape, 3)[rows, best], n[fb])
    dep = np.where((side < 0) & (d[rows, best] <= 0.06), -side, 0.0)
    if dep.max() > 0.01:
        inside = dep > 0.01
        parts = Counter(dom[tris[body_f[fb[inside]]][:, 0]])
        hp = Counter(dom[hv[inside]])
        print('frame %2d t %.3f depth %.1f cm  hand verts %d %s  inside faces of %s' %
              (k, t, dep.max() * 100, inside.sum(), dict(hp.most_common(3)), dict(parts.most_common(4))))
