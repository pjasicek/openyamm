"""Corpse check: Thorax up axis and height at the end of Death / in Dead, the lowest body (thorax, abdomen) vertex,
and which leg segments touch the floor. Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
prim = m.primitives[0]
jn = [names[j] for j in m.joints]
dom = np.array(jn)[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
W0 = m.world({})
for clip in ('Dead',):
    W = m.world(m.sample(clip, 0.0))
    th = names.index('Thorax')
    R = W[th][:3, :3] @ np.linalg.inv(W0[th][:3, :3])
    up = R @ np.array([0, 1.0, 0])
    pts = m.skinned_positions(W)[0][0]
    body = np.isin(dom, ['Thorax', 'Abdomen'])
    print(f'{clip}: thorax height {W[th][1, 3]:.3f}  thorax up {np.round(up, 2).tolist()}  body lowest '
          f'{pts[body, 1].min():.3f} highest {pts[body, 1].max():.3f}')
    near = pts[:, 1] < 0.03
    print('  floor contact by bone:', {b: int(c) for b, c in zip(*np.unique(dom[near], return_counts=True))})
