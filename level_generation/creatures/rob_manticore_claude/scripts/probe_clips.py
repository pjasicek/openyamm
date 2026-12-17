"""Base clip probe: per clip the duration and key count, and at a few times the Spine3 world position, the direction
the back faces (the spine's rest -Z body axis carried by its rotation) and the right hand's position.
Usage: probe_clips.py <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

m = glb_pose.Model(glb_pose.Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
sp = names.index('Spine3')
rh = names.index('FrontPaw_R') if 'FrontPaw_R' in names else None
rest = m.world({})
R0 = rest[sp][:3, :3]
for a in m.glb.json['animations']:
    t = m.clip_times(a['name'])
    print(f"CLIP {a['name']} keys {len(t)} dur {t[-1] - t[0]:.3f}")
    for f in (0, 0.25, 0.5, 0.75, 1.0):
        tt = t[0] + f * (t[-1] - t[0])
        w = m.world(m.sample(a['name'], float(tt)))
        R = w[sp][:3, :3] @ np.linalg.inv(R0)
        back = R @ np.array([0, 0, -1.0])
        up = R @ np.array([0, 1.0, 0])
        hand = w[rh][:3, 3] if rh is not None else None
        print(f"   f {f:.2f} spine {np.round(w[sp][:3, 3], 2)} back {np.round(back, 2)} up {np.round(up, 2)}"
              f" rhand {np.round(hand, 2)}")
