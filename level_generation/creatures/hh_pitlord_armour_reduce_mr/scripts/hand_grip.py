#!/usr/bin/env python3
"""Hand joints in the scythe's own space (Socket_Scythe local = the fitted export's coordinates) over every clip at
30 Hz, and the matching span on the source part pl_scythe (part y of the haft axis). Writes work/grip.json with the
part-space y range the fists cover (finger joints + hand bones, both hands), padded by PAD fitted metres.
    hand_grip.py <body.glb> [pad_m]"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_parts  # noqa: E402

body = sys.argv[1]
pad = float(sys.argv[2]) if len(sys.argv) > 2 else 0.10
g = glb_pose.Glb(body)
m = glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
spec = json.loads((HERE / 'scripts/fit_pitlord.json').read_text())
item = next(i for i in spec['items'] if i['name'] == 'hh_pitlord_scythe')
part = glb_pose.Glb(HERE / 'work/before/export/pl_scythe.glb')
linear, translation = fit_parts.place(item, part)
inv_lin = np.linalg.inv(linear)
sides = {s: [i for n, i in names.items() if n and n.startswith(f'B_{s}_') and ('Hand' in n or 'Finger' in n)]
         for s in 'LR'}
print({s: [g.json['nodes'][i]['name'] for i in v] for s, v in sides.items()})
res = {}
for clip in m.clips:
    ts = m.clip_times(clip)
    rows = {s: [] for s in sides}
    for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
        W = m.world(m.sample(clip, t))
        S = np.linalg.inv(W[names['Socket_Scythe']])
        for s, ids in sides.items():
            pts = np.array([(S @ W[i])[:3, 3] for i in ids])
            pp = (pts - translation) @ inv_lin.T          # part space
            rows[s].append(pp)
    out = {}
    for s in sides:
        a = np.concatenate(rows[s])
        out[s] = {'part_y': [round(float(a[:, 1].min()), 3), round(float(a[:, 1].max()), 3)],
                  'radial_max': round(float(np.hypot(a[:, 0] - 0.035, a[:, 2]).max()), 3)}
    res[clip] = out
    print(clip, out)
scale = float(np.linalg.norm(linear[:, 1]))
print('part->fitted scale', round(scale, 4))
(HERE / 'work/grip.json').write_text(json.dumps({'clips': res, 'scale': scale}, indent=1))
