#!/usr/bin/env python3
"""Source vertices that are an add-on's lowest point in some frame (every clip at 30 Hz) of the installed body, per
part (left and right fits share the part's vertex indices: fit_parts.py keeps the vertex order). qem.py --keep keeps
them, so the lowest point per clip (prop_floor.py, gates.py) cannot change.
    low_vertices.py <body.glb>  -> work/low_vertices.json {part: [topological vertex indices of the source LOD0]}"""
import json
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE))
import glb_pose
from analyse import lod0, weld

FITS = {'helm': ('ty_helm', 'B_Head'), 'ribcage': ('ty_ribcage', 'B_Spine2'),
        'pauldron_l': ('ty_pauldron', 'B_L_Pauldron'), 'pauldron_r': ('ty_pauldron', 'B_R_Pauldron'),
        'bracer_l': ('ty_bracer', 'B_L_Forearm'), 'bracer_r': ('ty_bracer', 'B_R_Forearm'),
        'greave_l': ('ty_greave', 'B_L_Calf'), 'greave_r': ('ty_greave', 'B_R_Calf'),
        'scythe': ('ty_scythe', 'Socket_Scythe')}
P = HERE.parent
g = glb_pose.Glb(sys.argv[1])
m = glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
fits = {}
for fit, (part, node) in FITS.items():
    pts, *_ = lod0(P / 'work/before' / f'hh_tyrant_{fit}.glb')
    src, *_ = lod0(P / 'work/before' / f'{part}.glb')
    assert len(pts) == len(src)
    _, w = weld(src)
    fits[fit] = (part, node, pts, w)
keep = {}
for clip in m.clips:
    ts = m.clip_times(clip)
    for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
        W = m.world(m.sample(clip, t))
        for fit, (part, node, pts, w) in fits.items():
            Wn = W[names[node]]
            y = pts @ Wn[1, :3] + Wn[1, 3]
            lowest = y.min()
            for i in np.where(y < lowest + 1e-4)[0]:
                keep.setdefault(part, set()).add(int(w[i]))
out = {p: sorted(v) for p, v in keep.items()}
json.dump(out, open(P / 'work/low_vertices.json', 'w'), indent=1)
print({p: len(v) for p, v in out.items()})
