"""Radial inside test for a hand against the trunk (Witch Fidget, 2026-12-11): arm_hand_gate's nearest-face test reads
the inside of a hollow shell (the waist band's lining faces point at the trunk axis and nothing lies within its 6 cm
outer-surface reach) as body surface. Here each hand/finger vertex is tested along the horizontal line from the trunk
axis (Pelvis/Spine x,z at the vertex's height) through it: it is inside if an outward-facing body face (not the arms)
crosses that line beyond the vertex; the depth is the outermost such crossing minus the vertex distance.
Usage: radial_inside.py <glb> --clip Fidget --side ' R ' [--fps 48]"""
import argparse, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--clip', required=True)
ap.add_argument('--side', default=' R '); ap.add_argument('--fps', type=float, default=48.0)
a = ap.parse_args()
g = Glb(Path(a.glb)); m = Model(g); names = [n.get('name') for n in g.json['nodes']]; jn = [names[j] for j in m.joints]
P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tri, dom, off = [], [], 0
for k in USE:
    tri.append(P[k]['triangles'] + off); off += len(P[k]['positions'])
    dom.append(np.array([jn[P[k]['joints'][i][np.argmax(P[k]['weights'][i])]] for i in range(len(P[k]['positions']))]))
tri = np.concatenate(tri); dom = np.concatenate(dom)
ARM = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Finger', 'Wand')
arm = np.array([(' R ' in d or ' L ' in d) and any(t in d for t in ARM) or d == 'Wand' for d in dom])
hand = np.array([a.side in d and any(t in d for t in ARM[3:]) for d in dom])
body = ~arm[tri].any(1)
ct = m.clip_times(a.clip); t0, t1 = float(ct[0]), float(ct[-1]); worst = (0.0, 0); frames = 0; gaps = []
for f in range(int(round((t1 - t0) * a.fps)) + 1):
    w = m.world(m.sample(a.clip, t0 + f / a.fps)); sp = m.skinned_positions(w)
    X = np.concatenate([sp[k][0] for k in USE])
    ax = w[names.index('Bip01 Pelvis')][:3, 3]
    H = X[hand]; T = X[tri[body]]
    near = np.linalg.norm(T.mean(1)[:, None] - H.mean(0)[None], axis=2)[:, 0] < 0.3
    T = T[near]; e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; n = np.cross(e1, e2)
    best = 0.0; gap = 9.0
    for p in H:
        o = np.array([ax[0], p[1], ax[2]]); d = p - o; L = np.linalg.norm(d)
        if L < 1e-6: continue
        d /= L; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = o - T[:, 0]; u = (s * h).sum(1) * inv; q = np.cross(s, e1); v = (q * d).sum(1) * inv; t = (e2 * q).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > L) & ((n @ d) > 0)
        if hit.any(): best = max(best, float(t[hit].max() - L))
        out = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t <= L) & ((n @ d) > 0)
        if out.any(): gap = min(gap, float(L - t[out].max()))
    if best > 0.01: frames += 1
    gaps.append(gap)
    if best > worst[0]: worst = (best, f)
g = np.array(gaps); print('GAP cm (hand to the trunk surface along the radial line) min', round(g.min()*100, 1), '@', int(g.argmin()), 'p10', round(float(np.percentile(g, 10))*100, 1), 'frames < 2 cm', int((g < 0.02).sum()))
print(f'RADIAL {a.clip} {a.side.strip()}: deepest {worst[0]*100:.1f} cm @frame48 {worst[1]}, frames >1 cm {frames}')
