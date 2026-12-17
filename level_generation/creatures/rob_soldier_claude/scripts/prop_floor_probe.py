"""Polearm butt against the floor: per clip, the lowest point of a prop held on Xbase (all its LOD0 vertices) and the
body's own lowest point, sampled at 60 Hz. Floor = the body's lowest point in Standing (the soles). A prop point below
the floor goes into the ground.

Usage: prop_floor_probe.py <body glb> <prop glb> [<prop glb> ...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in body.glb.json['nodes']]
XB = names.index('Xbase')
props = []
for p in sys.argv[2:]:
    pm = Model(Glb(p))
    props.append((Path(p).name, pm.primitives[0]['positions'].astype(float)))
rows = {}
for clip in body.clips:
    times = body.clip_times(clip)
    for t in np.arange(0, times[-1] + 1e-6, 1 / 60):
        w = body.world(body.sample(clip, t))
        posed = body.skinned_positions(w)
        blow = min(float(pts[vis, 1].min()) for (pts, _), vis in zip(posed, body.visible_vertices(posed)) if len(vis))
        xb = w[XB]
        r = rows.setdefault(clip, dict(body=1e9, props={n: (1e9, 0) for n, _ in props}))
        r['body'] = min(r['body'], blow)
        for n, pp in props:
            y = float((pp @ xb[:3, :3].T + xb[:3, 3])[:, 1].min())
            if y < r['props'][n][0]:
                r['props'][n] = (y, t)
floor = rows['Standing']['body']
print(f'floor (Standing soles) y = {floor * 1000:.1f} mm')
print(f'{"clip":14s} {"body low":>9s} ' + ' '.join(f'{n[:24]:>30s}' for n, _ in props))
for clip, r in rows.items():
    cells = ' '.join(f'{(y - floor) * 1000:9.1f} mm at {t:5.2f} s{"  BELOW" if y < floor - 0.002 else "       "}'
                     for y, t in r['props'].values())
    print(f'{clip:14s} {(r["body"] - floor) * 1000:7.1f} mm {cells}')
