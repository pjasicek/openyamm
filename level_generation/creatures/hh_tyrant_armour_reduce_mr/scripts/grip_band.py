#!/usr/bin/env python3
"""Where the hands hold the scythe, in the unreduced part's own coordinates (work/before/ty_scythe.glb, haft along +Y):
hand and finger joints of both hands over every clip (30 Hz) of the installed body, mapped through the fit's placement.
Per hand: the range of the haft coordinate y for joints within R of the haft axis, and the distance to the axis.
    grip_band.py <body.glb> [--out work/grip_band.json]"""
import json
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE))
import glb_pose
import fit_parts
P = HERE.parents[0]
spec = json.loads((P / 'work/before/fit_tyrant.json').read_text())
item = next(i for i in spec['items'] if i['name'] == 'hh_tyrant_scythe')
part = glb_pose.Glb(P / 'work/before/ty_scythe.glb')
linear, translation = fit_parts.place(item, part)
inv = np.linalg.inv(linear)
pts = fit_parts.part_points(part)
# haft axis: centre of the cross-section of the bottom 15 %
lo, hi = pts.min(0), pts.max(0)
low = pts[pts[:, 1] < lo[1] + 0.15 * (hi[1] - lo[1])]
axis_xz = np.array([low[:, 0].mean(), low[:, 2].mean()])
g = glb_pose.Glb(sys.argv[1]); m = glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
hands = {s: [n for n in names if n and n.startswith(f'B_{s}_') and ('Finger' in n or n.endswith('Hand'))] for s in 'LR'}
sock = names['Socket_Scythe']
out = {'axis_xz': axis_xz.tolist(), 'part_height': float(hi[1] - lo[1]), 'scale': float(np.cbrt(np.linalg.det(linear))),
       'clips': {}}
allys = {'L': [], 'R': []}
for clip in m.clips:
    ts = m.clip_times(clip)
    rec = {}
    for s in 'LR':
        ys, ds = [], []
        for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
            W = m.world(m.sample(clip, t))
            Sinv = np.linalg.inv(W[sock])
            for n in hands[s]:
                p = Sinv[:3, :3] @ W[names[n]][:3, 3] + Sinv[:3, 3]
                q = inv @ (p - translation)
                ds.append(float(np.hypot(q[0] - axis_xz[0], q[2] - axis_xz[1])))
                ys.append(float(q[1]))
        ys, ds = np.array(ys), np.array(ds)
        near = ds < 0.6   # part units (about 0.27 body units)
        rec[s] = {'y_near': [float(ys[near].min()), float(ys[near].max())] if near.any() else None,
                  'near_share': float(near.mean()), 'dist_median': float(np.median(ds))}
        if near.any():
            allys[s] += ys[near].tolist()
    out['clips'][clip] = rec
    print(clip, {s: (np.round(r['y_near'], 2).tolist() if r['y_near'] else None, round(r['near_share'], 2),
                     round(r['dist_median'], 2)) for s, r in rec.items()})
for s in 'LR':
    if allys[s]:
        out[s] = [float(np.min(allys[s])), float(np.max(allys[s]))]
print('bands (part units, haft y):', {s: np.round(out.get(s), 3).tolist() if s in out else None for s in 'LR'},
      'height', round(out['part_height'], 3), 'scale', round(out['scale'], 4))
json.dump(out, open(P / 'work/grip_band.json', 'w'), indent=1)
