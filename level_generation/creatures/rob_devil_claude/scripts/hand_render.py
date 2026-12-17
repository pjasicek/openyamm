#!/usr/bin/env python3
"""Quick software render (painter's algorithm, Lambert) of the right hand and whip handle of a GLB, posed at a clip
time or at rest with an optional fist json (grip_solve_dv.py) applied: front / side / below / palm views in one sheet.
For solving only; the acceptance shots are the viewer's. Args: <glb> <out png> [clip:t|rest] [fist json]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
src, out = sys.argv[1:3]
pose = sys.argv[3] if len(sys.argv) > 3 else 'rest'
fj = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
m = Model(Glb(src)); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
local = {} if pose == 'rest' else m.sample(pose.split(':')[0], float(pose.split(':')[1]))
if fj:
    for k, q in fj['quats'].items():
        local[ix[k]] = [m.rest[ix[k]][0], np.array(q), m.rest[ix[k]][2]]
W = m.world(local)
pr = m.primitives[0]; X = m.skinned_positions(W)[0][0]; T = pr['triangles']
jn = [names[j] for j in m.joints]
dom = np.array([jn[j] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]])
c = W[ix['Bip01 R Middle1']][:3, 3]
whip = np.char.startswith(dom.astype(str), 'Whip')
grip = dom == 'Whip_Grip'
thumb = np.char.startswith(dom.astype(str), 'Bip01 R Thumb')
near = np.linalg.norm(X - c, axis=1) < 0.2
tri = T[near[T].all(1)]
H = W[ix['Bip01 R Hand']][:3, :3]; H = H / np.linalg.norm(H, axis=0)
pn = None
if fj:
    pn = np.array(fj['palm_n']); ph = np.array(fj['palm_h'])
    W0 = m.world({}); R0 = W0[ix['Bip01 R Hand']][:3, :3]; R0 = R0 / np.linalg.norm(R0, axis=0)
    pn = H @ R0.T @ pn; ph = H @ R0.T @ ph; pa = H @ R0.T @ np.array(fj['grip_axis'])
views = [('front', np.array([0, 0.15, 1.0])), ('side', np.array([-1, 0.1, 0.05])), ('below', np.array([0, -1, 0.35]))]
if pn is not None:
    views += [('palm', pn), ('back', -pn), ('from the pinky (butt)', -pa), ('from the thumb side', pa), ('knuckles', ph)]
S = 900; size = 0.30
tiles = []
for nm, d in views:
    d = d / np.linalg.norm(d)
    up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([0, 0, 1.0])
    r = np.cross(up, d); r /= np.linalg.norm(r); u = np.cross(d, r)
    im = Image.new('RGB', (S, S), (70, 72, 78)); dr = ImageDraw.Draw(im)
    P = X[tri] - c
    depth = (P @ d).mean(1)
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    L = np.clip(np.abs(nrm @ (d * 0.8 + u * 0.4 + r * 0.2) / np.linalg.norm(d * 0.8 + u * 0.4 + r * 0.2)), 0.15, 1)
    for k in np.argsort(depth):
        t = tri[k]
        base = (200, 140, 40) if grip[t].any() else (150, 110, 60) if whip[t].any() else (70, 110, 200) if thumb[t].any() else (190, 60, 55)
        col = tuple(int(x * L[k]) for x in base)
        pts = [(S / 2 + (p @ r) / size * S, S / 2 - (p @ u) / size * S) for p in P[k]]
        dr.polygon(pts, fill=col)
    dr.text((10, 10), f'{nm}  {pose}', fill=(255, 255, 255))
    tiles.append(im)
cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * S // 2, rows * S // 2))
for k, t in enumerate(tiles):
    sheet.paste(t.resize((S // 2, S // 2)), ((k % cols) * S // 2, (k // cols) * S // 2))
sheet.save(out)
print('HANDRENDER', out)
