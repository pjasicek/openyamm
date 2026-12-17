"""Faces joining the two legs below the knees: each vertex below the knees goes to the leg whose knee-ankle-toe
polyline is nearest; faces with vertices of both legs are bridges. Usage: leg_bridges.py <npz> <rig_joints.json>"""
import sys, json
import numpy as np

d = np.load(sys.argv[1]); J = json.load(open(sys.argv[2]))['joints']
co = d['co']; tris = d['tris']


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


dist = {}
for s in ('Left', 'Right'):
    pts = [np.array(J[s + n]) for n in ('Leg', 'Foot', 'ToeBase')]
    tip = pts[2] + (pts[2] - pts[1]) * 0.6
    pts.append(tip)
    dist[s] = np.min([seg_dist(co, pts[i], pts[i + 1]) for i in range(3)], axis=0)
knee = max(J['LeftLeg'][2], J['RightLeg'][2])
low = co[:, 2] < knee
side = np.where(dist['Left'] < dist['Right'], 1, -1) * low
bridge = (side[tris] == 1).any(1) & (side[tris] == -1).any(1)
print('bridges', int(bridge.sum()), 'z', co[tris[bridge]].reshape(-1, 3)[:, 2].min().round(3) if bridge.any() else None,
      co[tris[bridge]].reshape(-1, 3)[:, 2].max().round(3) if bridge.any() else None)
