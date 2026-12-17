"""Bind-pose measurements for the parts (work/base_lod0.npz): left foot length/width in the sole band, left leg
cross-sections (skin + trousers) by height, head: skull top, eye centres, ear tops, skull widths by height.
Writes work/measure_parts.json. Usage: python3 measure_parts.py"""
import json
from pathlib import Path

import numpy as np

C = Path(__file__).resolve().parents[1]
d = np.load(C / 'work' / 'base_lod0.npz')
pos, tri, comp, part = d['pos'], d['tri'], d['comp'], d['part']
jn = [str(n) for n in d['joint_names']]
dom = np.array([jn[j[np.argmax(w)]] for j, w in zip(d['joints'], d['weights'])])
out = {}
# left foot piece (comp 14) and left lower leg
fv = np.unique(tri[comp == 14])
F = pos[fv]
sole = F[F[:, 1] < 0.03]
out['left_foot'] = {'bbox_min': F.min(0).tolist(), 'bbox_max': F.max(0).tolist(),
                    'sole_z': [float(sole[:, 2].min()), float(sole[:, 2].max())],
                    'sole_x': [float(sole[:, 0].min()), float(sole[:, 0].max())],
                    'length': float(np.ptp(sole[:, 2])), 'width': float(np.ptp(sole[:, 0]))}
legv = np.unique(tri[np.isin(comp, [4, 14])])
L = pos[legv]
L = L[L[:, 0] > 0.04]           # left leg side (body centre x ~ -0.045)
sec = []
for h in np.arange(0.0, 0.62, 0.02):
    s = L[np.abs(L[:, 1] - h) < 0.01]
    if len(s):
        sec.append({'y': round(float(h), 3), 'n': int(len(s)), 'x': [float(s[:, 0].min()), float(s[:, 0].max())],
                    'z': [float(s[:, 2].min()), float(s[:, 2].max())]})
out['left_leg_sections'] = sec
# trouser piece (comp 4) left hem: lowest trouser vertices on the left leg
T = pos[np.unique(tri[comp == 4])]
TL = T[T[:, 0] > 0.04]
out['left_trouser_min_y'] = float(TL[:, 1].min())
# head
hv = np.unique(tri[part == 1])
H = pos[hv]
out['skull_top'] = H[np.argmax(H[:, 1])].tolist()
eyes = [pos[np.unique(tri[comp == c])].mean(0).tolist() for c in (10, 13)]
out['eyes'] = eyes
skin = pos[np.unique(tri[(comp == 1) & (part == 1)])]
hs = []
for h in np.arange(1.56, 1.76, 0.01):
    s = skin[np.abs(skin[:, 1] - h) < 0.005]
    if len(s):
        hs.append({'y': round(float(h), 3), 'x': [float(s[:, 0].min()), float(s[:, 0].max())],
                   'z': [float(s[:, 2].min()), float(s[:, 2].max())]})
out['head_sections'] = hs
json.dump(out, open(C / 'work' / 'measure_parts.json', 'w'), indent=1)
print(json.dumps(out['left_foot']))
print('trouser min y', out['left_trouser_min_y'])
for s in sec:
    print('leg', s)
print('skull top', out['skull_top'], 'eyes', eyes)
for s in hs:
    print('head', s)
