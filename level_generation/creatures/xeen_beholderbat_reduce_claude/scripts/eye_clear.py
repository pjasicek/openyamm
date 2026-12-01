#!/usr/bin/env python3
"""Eye clearance: the big eye turns inside the cap about its centre (bone Eye, rigid sphere R = 0.19 m; cap, lids and small eye are
rigid on Body), so in every pose the eye's surface stays inside R and nothing may come within R of the centre. Prints, per
candidate, the closest approach (exact point-triangle) of every non-eye face to the eye centre in the rest pose, and the eye's
own vertices' radius range. Usage: eye_clear.py <glb> [<glb> ...]"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE / 'scripts'))
import bglbio as gb  # noqa: E402
from cfg import NODE  # noqa: E402
from mpqem import dist_to_tris  # noqa: E402
for path in sys.argv[1:]:
    d, b = gb.read(path); node = next(n for n in d['nodes'] if n.get('name') == NODE and 'mesh' in n)
    pr = gb.prims(d, b, node['mesh'])[0]; P = pr['POSITION'].astype(float); T = pr['T']; J = pr['JOINTS_0']; W = pr['WEIGHTS_0']
    joints = [d['nodes'][j]['name'] for j in d['skins'][node['skin']]['joints']]
    eye_j = joints.index('Eye'); eyev = (J == eye_j).any(1) & (W.max(1) > 0.5) & (J[np.arange(len(J)), W.argmax(1)] == eye_j)
    C = np.array([0.0, 0.19, 0.0])
    other = ~eyev[T].any(1)
    near = other & (np.linalg.norm(P[T].mean(1) - C, axis=1) < 0.26)
    dmin = dist_to_tris(C[None], P[T[near]])[0]
    r = np.linalg.norm(P[eyev] - C, axis=1)
    print(f'{Path(path).name}: closest non-eye surface to the eye centre {dmin * 1000:.2f} mm (eye vertices radius {r.min() * 1000:.2f}-{r.max() * 1000:.2f} mm), faces checked {int(near.sum())}')
