"""MM9 EBORA finger curl direction per hand (Blender frame): finger rotations of a clip frame applied alone to the rest pose;
the palm normal is where Finger1's chain tip moves. Args: <ebora glb> <clip> <time>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); clip, t = sys.argv[2], float(sys.argv[3])
names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
B = lambda p: np.array([p[0], -p[2], p[1]])
W0 = m.world({})
loc = m.sample(clip, t); loc = {k: v for k, v in loc.items() if 'Finger' in (names[k] or '')}
W1 = m.world(loc)
for S in 'LR':
    h = B(W0[ix[f'Bip01 {S} Hand']][:3, 3]); f1 = B(W0[ix[f'Bip01 {S} Finger1']][:3, 3])
    tip0 = B(W0[ix[f'Bip01 {S} Finger11']] @ np.array([0.05, 0, 0, 1]))[:3] if False else None
    M0 = W0[ix[f'Bip01 {S} Finger11']]; M1 = W1[ix[f'Bip01 {S} Finger11']]
    p0 = B((M0 @ np.array([0.05, 0, 0, 1]))[:3]); p1 = B((M1 @ np.array([0.05, 0, 0, 1]))[:3])
    hd = (f1 - h) / np.linalg.norm(f1 - h); mv = p1 - p0; mv -= hd * (mv @ hd)
    th = B(W0[ix[f'Bip01 {S} Finger0']][:3, 3]) - h
    print('MITTEN', S, 'hd', hd.round(3).tolist(), 'palm', (mv / max(np.linalg.norm(mv), 1e-9)).round(3).tolist(), 'curl_mm', round(float(np.linalg.norm(mv)) * 1000, 1), 'thumb', th.round(3).tolist())
