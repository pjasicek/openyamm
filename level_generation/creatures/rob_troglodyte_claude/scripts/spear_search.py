#!/usr/bin/env python3
"""Spear socket search for the troglodyte (coordinator 2026-12-11: "add the spear socket to the Troglodyte"; Maestro
xm1214-1216 hold a long spear in the right hand). The MM9 rig has no weapon socket and its right hand hangs open.
The spear runs across the palm along the hand's knuckle axis (local y), through a grip point on the palm side of the
proximal phalanges; the hand gets a constant twist THETA about its finger axis (local -x), the same offset in every
clip, which orients the knuckle axis (pronation/supination). Per candidate (theta, tip sign, grip fraction from the
butt), every clip at 24 fps: the shaft (sampled every 2 cm, scaled spear length LENGTH) against the posed body
(vertices not on the right arm): frames closer than CLEAR, the floor (lowest shaft point), and in Standing at 0 s the
shaft's angle from vertical and lean (forward +). Prints a ranked table.
Usage: spear_search.py <glb> [--length 1.5] [--grip-x -0.07] [--grip-z 0.03]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('--length', type=float, default=1.5)
ap.add_argument('--grip-x', type=float, default=-0.07)
ap.add_argument('--grip-z', type=float, default=0.03)
ap.add_argument('--clear', type=float, default=0.02)
ap.add_argument('--fps', type=float, default=24.0)
ap.add_argument('--thetas', default='-90:91:15', help='start:stop:step degrees')
ap.add_argument('--grips', default='0.3,0.4,0.5')
o = ap.parse_args()

glb = Glb(Path(o.glb))
m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
idx = {n: i for i, n in enumerate(names)}
H = idx['Bip02 R Hand']
pr = m.primitives[0]
jn = [names[j] for j in m.joints]
dom = np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))])
arm = np.array([d.startswith('Bip02 R ') and any(k in d for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger'))
                for d in dom])
keep = ~arm


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    r = np.eye(4)
    r[1:3, 1:3] = [[c, -s], [s, c]]
    return r


frames = []
for clip in m.clips:
    times = m.clip_times(clip)
    for t in np.arange(0.0, times[-1] + 1e-6, 1.0 / o.fps):
        w = m.world(m.sample(clip, float(t)))
        body = m.skinned_positions(w)[0][0][keep]
        frames.append((clip, float(t), w[H].copy(), cKDTree(body)))
print('frames', len(frames), 'body vertices', int(keep.sum()))

grip = np.array([o.grip_x, 0.0, o.grip_z, 1.0])
rows = []
for theta in range(*[int(v) for v in o.thetas.split(':')]):
    R = rot_x(np.radians(theta))
    for sign in (1, -1):
        for g in [float(v) for v in o.grips.split(',')]:
            s = np.arange(-g * o.length, (1 - g) * o.length + 1e-9, 0.02)       # butt (-) to tip (+) along the axis
            local = np.zeros((len(s), 4))
            local[:, 0], local[:, 1], local[:, 2], local[:, 3] = grip[0], sign * s, grip[2], 1.0
            hits, floor, worst = 0, 9.0, 9.0
            per_clip, low = {}, {}
            stand = None
            for clip, t, wh, tree in frames:
                pts = (wh @ R @ local.T).T[:, :3]
                near = np.abs(s) > 0.06                       # the hand's own stretch of shaft
                d, _ = tree.query(pts[near])
                dmin = float(d.min())
                worst = min(worst, dmin)
                if dmin < o.clear:
                    hits += 1
                    per_clip[clip] = per_clip.get(clip, 0) + 1
                if not clip.startswith(('Death', 'Dead')):         # lying bodies may put the spear through the floor
                    floor = min(floor, float(pts[:, 1].min()))
                    if pts[:, 1].min() < -0.02:
                        low[clip] = min(low.get(clip, 0.0), round(float(pts[:, 1].min()), 2))
                if clip == 'Standing' and t == 0.0:
                    ax = pts[-1] - pts[0]
                    ax /= np.linalg.norm(ax)
                    stand = (np.degrees(np.arccos(abs(ax[1]))), ax, pts[0], pts[-1])
            rows.append((hits, theta, sign, g, worst, floor, stand, per_clip, low))
rows.sort(key=lambda r: (r[0], -r[4]))
for hits, theta, sign, g, worst, floor, stand, per_clip, low in rows[:30]:
    ang, ax, butt, tip = stand
    print(f'theta {theta:+4d} sign {sign:+d} grip {g:.1f}: frames < {o.clear * 100:.0f} cm {hits:4d}/{len(frames)} '
          f'closest {worst * 100:5.1f} cm floor (no death) {floor:+.2f} | Standing: {ang:4.0f} deg from vertical, axis '
          f'{np.round(ax, 2).tolist()} butt y {butt[1]:+.2f} tip y {tip[1]:+.2f} | {per_clip} | under floor {low}')
