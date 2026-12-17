"""Where do the hands hold the prop? For every clip, the hand and middle-finger joints in Xbase coordinates (the
attachment frame) over time: position along the prop's shaft axis and distance off it. Uses the shared gate runner's
GLB pose sampler. Usage: grip_probe.py <body glb> <prop glb>"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rg', HERE.parent / 'claude_shared' / 'gates' / 'run_gates.py')
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)

body = rg.Glb(sys.argv[1])
prop = rg.Glb(sys.argv[2])
P = np.concatenate([prop.accessor(p['attributes']['POSITION']) for p in prop.doc['meshes'][0]['primitives']])
c = P.mean(0)
w, v = np.linalg.eigh(np.cov((P - c).T))
ax = v[:, -1] * np.sign(v[2, -1])
names = body.names
xb = names['Xbase']
for name, anim, t0, t1 in body.clips():
    times = rg.sample_grid(t0, t1, 24)
    pose = body.pose(anim, times)
    inv = np.linalg.inv(pose[:, xb])
    row = [name]
    for j in ('Bip01 R Finger0', 'Bip01 L Finger0'):
        p = np.einsum('tij,tj->ti', inv, pose[:, names[j], :, 3])[:, :3]
        s = (p - c) @ ax
        off = np.linalg.norm((p - c) - np.outer(s, ax), axis=1)
        row.append(f'{j[6]} along {s.min():+.3f}..{s.max():+.3f} off {off.min()*1000:.0f}..{off.max()*1000:.0f} mm')
    print(' | '.join(row))
print('prop centre', c.round(4), 'axis', ax.round(4))
