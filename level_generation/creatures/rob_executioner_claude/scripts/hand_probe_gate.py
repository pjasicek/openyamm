#!/usr/bin/env python3
"""Where the hands enter the body (gltf venv): per clip and side, at 96 fps, the deepest hand vertex inside the outer
body surface (arms, hands and cloth panels excluded), its depth, the body joint that owns the face it is under, the
face normal and the world height of the hand. hand_probe_gate.py: the gate's body (only the measured side's arm left out,
the other arm and the tabard count). Args: <glb> <clip> [<clip> ...]"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from glb_pose import Glb, Model
from detached_parts_audit import closest_on_triangles
from outer_surface import outer_faces
src, *clips = sys.argv[1:]
model = Model(Glb(src)); doc = model.glb.json
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in model.joints]
P = model.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
ARM = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
HAND = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
isarm = np.array([any(k in d for k in ARM) for d in dom])
cloth = np.array([d.startswith('Skirt_') for d in dom])
rest = np.concatenate([model.skinned_positions(model.world({}))[k][0] for k in USE])
BODY = {}
for s_ in 'LR':
    sidearm = np.array([f' {s_} ' in d and any(k in d for k in ARM) for d in dom])
    b_ = np.where(~sidearm[tris].any(1) & ~cloth[tris].any(1))[0]; BODY[s_] = b_[outer_faces(rest, tris, b_)]
body = BODY['L']


def skin(w):
    sp = model.skinned_positions(w); return np.concatenate([sp[k][0] for k in USE])


def depth(pts, X):
    T = X[tris[body]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    _, near = cKDTree((a + b + c) / 3).query(pts, k=30)
    rp = np.repeat(pts, near.shape[1], 0)
    q, _ = closest_on_triangles(rp, a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(rp - q, axis=1).reshape(near.shape); best = d.argmin(1); rows = np.arange(len(pts))
    face = near[rows, best]; cp = q.reshape(*near.shape, 3)[rows, best]; nn = n[face]
    side = np.einsum('ij,ij->i', pts - cp, nn)
    return np.where((side < 0) & (d[rows, best] <= 0.12), -side, 0.0), nn, face


for clip in clips:
    ts = model.clip_times(clip); dur = ts[-1]
    for s in 'LR':
        body = BODY[s]
        hv = np.where(np.array([f' {s} ' in d and any(k in d for k in HAND) for d in dom]))[0]
        rows = []
        for t in np.arange(0, dur + 1e-6, 1 / 48):
            X = skin(model.world(model.sample(clip, float(t))))
            d_, nn, face = depth(X[hv], X); i = int(d_.argmax())
            owner = dom[tris[body[face[i]]][0]]
            rows.append((float(t), float(d_[i]), owner, nn[i], X[hv[i]], dom[hv[i]]))
        deep = [r for r in rows if r[1] > 0.01]
        if not deep:
            print(clip, s, 'clear'); continue
        w = max(deep, key=lambda r: r[1])
        print(f'{clip} {s}: {len(deep)} frames > 1 cm, {deep[0][0]:.2f}-{deep[-1][0]:.2f} s; worst {w[1]*100:.1f} cm at {w[0]:.2f} s '
              f'under {w[2]} (hand part {w[5]}), normal {np.round(w[3], 2)}, hand at {np.round(w[4], 3)}')
        owners = {}
        for r in deep:
            owners[r[2]] = owners.get(r[2], 0) + 1
        print('   owners', sorted(owners.items(), key=lambda x: -x[1])[:5])
