"""Crescent floor check: poses the crescents attachment (vertices in Socket_Back's joint space) with Socket_Back's world
matrix at every key of every clip of the body GLB and reports the lowest crescent point against the floor (glTF y=0)
and against the body's own lowest point. Usage: crescent_floor.py <body glb> <crescents glb> [--json out]"""
import json, sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model

body = Glb(sys.argv[1]); m = Model(body)
cr = Glb(sys.argv[2])
pts = []
for mesh in cr.json['meshes']:
    for p in mesh['primitives']:
        pts.append(cr.accessor(p['attributes']['POSITION']).astype(np.float64))
P = np.concatenate(pts); P4 = np.c_[P, np.ones(len(P))]
sb = next(i for i, n in enumerate(body.json['nodes']) if n.get('name') == 'Socket_Back')
out = {}
for clip in m.clips:
    worst = (1e9, None, None)
    for t in m.clip_times(clip):
        W = m.world(m.sample(clip, t))
        y = (P4 @ W[sb].T)[:, 1].min()
        if y < worst[0]:
            low_body = min(float(pos[:, 1].min()) for pos, _ in m.skinned_positions(W))
            worst = (float(y), float(t), low_body)
    out[clip] = {'crescent_min_y_mm': round(worst[0] * 1000, 1), 'at_s': worst[1],
                 'body_min_y_mm': round(worst[2] * 1000, 1)}
    flag = 'FAIL' if worst[0] < -0.0005 else 'ok'
    print(f'{clip:9s} crescent lowest {worst[0]*1000:8.1f} mm at {worst[1]:.3f} s (body lowest {worst[2]*1000:7.1f}) {flag}')
if '--json' in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
