"""Lane F1: per frame of a clip, the hand's turn relative to the forearm (from the reference pose), the prop's axis
direction and the angle between the prop axis and the forearm. Usage: wrist_track.py <glb> <clip> <socket> [--side R]
[--ref-clip Standing] [--fps 48]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

glb, clip, sock = sys.argv[1:4]
side = 'L' if '--side' in sys.argv and sys.argv[sys.argv.index('--side') + 1] == 'L' else 'R'
fps = float(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 48.0
g = Glb(glb)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pfx = next(p for p in (f'Bip01 {side} ', f'B_{side}_') if p + 'Hand' in ni)
hand, fore = ni[pfx + 'Hand'], ni[pfx + 'Forearm']
s = ni[sock]


def rotn(M):
    R = M[:3, :3]
    return R / np.linalg.norm(R, axis=0, keepdims=True)


W0 = m.world(m.sample('Standing', 0.0))
rel0 = rotn(W0[fore]).T @ rotn(W0[hand])
# prop axis in socket space: +Y (the sword's blade direction in its own file)
dur = m.clip_times(clip)[-1]
prev = None
print(' t     wrist  blade_vs_forearm  blade_step  hand_pos')
for t in np.linspace(0, dur, int(round(dur * fps)) + 1):
    W = m.world(m.sample(clip, float(t)))
    rel = rotn(W[fore]).T @ rotn(W[hand])
    d = rel0.T @ rel
    wr = np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1)))
    blade = rotn(W[s]) @ np.array([0, 1.0, 0])
    farm = W[hand][:3, 3] - W[fore][:3, 3]
    farm /= np.linalg.norm(farm)
    ang = np.degrees(np.arccos(np.clip(blade @ farm, -1, 1)))
    step = 0.0 if prev is None else np.degrees(np.arccos(np.clip(blade @ prev, -1, 1)))
    prev = blade
    print(f'{t:5.3f} {wr:6.1f} {ang:8.1f} {step:12.1f}   {np.round(W[hand][:3, 3], 2)}')
