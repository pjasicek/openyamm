#!/usr/bin/env python3
"""Lane L6 grip fixes: the bind-pose hand of a body GLB (LOD0 vertices dominated by the hand joint, as stored) with the
bind-pose joint positions of the hand and its finger chains (from the inverse binds) and, separately, the joints posed
at Standing 0 s, drawn in three orthographic views of the hand's bind frame. Prints the finger-joint chains.
Usage: l6_hand_bind_plot.py <body glb> <side L|R> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
side = sys.argv[2]
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in m.joints]
ibm = g.accessor(doc['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = np.linalg.inv(ibm.astype(np.float64))
hand = f'B_{side}_Hand'
hj = jn.index(hand)
p = next(pr for pr in m.primitives if pr['skinned'])
w_hand = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
V = p["positions"][w_hand > 0.5]
V = V[np.linalg.norm(V - bind[hj][:3, 3], axis=1) < 0.16]
fj = [k for k, n in enumerate(jn) if n.startswith(f'B_{side}_Finger')]
JB = {jn[k]: bind[k][:3, 3] for k in fj + [hj]}
print('hand bind pos', JB[hand].round(4), 'vertices', len(V), 'bbox', V.min(0).round(3), V.max(0).round(3))
for n in sorted(JB):
    print(f'  {n:18s} bind {JB[n].round(4)}')
# frame: hand bind axes
H = bind[hj][:3, :3]
H = H / np.linalg.norm(H, axis=0)
loc = (V - JB[hand]) @ H
jl = {n: (q - JB[hand]) @ H for n, q in JB.items()}
S, span = 480, 0.3
img = Image.new('RGB', (S * 3, S), (40, 40, 40))
d = ImageDraw.Draw(img)
for vi, (a, b) in enumerate(((0, 1), (2, 1), (0, 2))):
    ox = vi * S
    for q in loc:
        x, y = ox + S / 2 + q[a] / span * S, S / 2 - q[b] / span * S
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(200, 170, 140))
    for n, q in jl.items():
        x, y = ox + S / 2 + q[a] / span * S, S / 2 - q[b] / span * S
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 60, 60) if 'Finger' in n else (60, 200, 255))
    d.text((ox + 6, 6), f'axes {"xyz"[a]} right, {"xyz"[b]} up (hand bind frame)', fill=(255, 255, 0))
img.save(sys.argv[3])
print('wrote', sys.argv[3])
