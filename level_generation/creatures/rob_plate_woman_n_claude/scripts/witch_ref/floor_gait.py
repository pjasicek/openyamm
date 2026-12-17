"""Model-space floor and gait check before a binding exists (floor_audit.py needs an installed binding).
Per clip at 48 fps (glTF y up): the lowest visible point (model units, floor 0), and for Walking/Running the share of frames
with both feet off the floor by more than 2 % of the standing height.
Usage: floor_gait.py <glb> <out json>"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

glb = Glb(Path(sys.argv[1])); m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
clips = [a['name'] for a in glb.json['animations']]
foot = {}
for side in ('L', 'R'):
    ids = [i for i, n in enumerate(names) if n and f' {side} ' in n and ('Foot' in n or 'Toe' in n)]
    foot[side] = ids
out = {}
h0 = None
for clip in clips:
    t0, t1 = m.clip_times(clip)[0], m.clip_times(clip)[-1]
    ts = np.arange(t0, t1 + 1e-6, 1 / 48)
    lows, fz = [], {'L': [], 'R': []}
    for t in ts:
        w = m.world(m.sample(clip, t))
        lows.append(m.lowest(clip, t))
        for side, ids in foot.items():
            fz[side].append(min(float(w[i][1, 3]) for i in ids) if ids else 0.0)
    if clip == 'Standing':
        h0 = m.highest(clip, 0.0) - lows[0]
    r = {'lowest_min': round(float(np.min(lows)), 4), 'lowest_max': round(float(np.max(lows)), 4),
         'lowest_first': round(float(lows[0]), 4)}
    if clip in ('Walking', 'Running') and h0:
        fl, fr = np.array(fz['L']), np.array(fz['R'])
        base = min(fl.min(), fr.min())
        both_off = ((fl - base) > 0.02 * h0) & ((fr - base) > 0.02 * h0)
        r['both_feet_off_pct'] = round(float(both_off.mean() * 100), 1)
    out[clip] = r
    print('FLOOR', clip, r)
Path(sys.argv[2]).write_text(json.dumps({'height': h0, 'clips': out}, indent=1))
