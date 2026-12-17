"""Clearance of the rider's lower legs (vertices whose main bone is a calf, foot or toe, anklets included) from the
wolf (every non-rider triangle: body, small parts, tack) in every clip, offline on a check GLB. Signed distance to the
nearest wolf triangle (negative = behind its face, inside). Samples every clip at `fps` (default 10).
Usage: python3 leg_clearance.py <glb> [fps] [--json out.json]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
N = HERE.parent
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

GLB = sys.argv[1]
FPS = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 10.0
OUTJ = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
g = Glb(GLB)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
SK = [p for p in m.primitives if p['skinned']][0]
T = SK['triangles']
JN = np.array([names[j] for j in m.joints])
dom = JN[SK['joints'][np.arange(len(SK['positions'])), SK['weights'].argmax(1)]]
rider = np.char.startswith(dom.astype(str), 'B_')
legs = {s: np.nonzero(np.isin(dom, [f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0']))[0] for s in 'LR'}
wolf_t = T[~rider[T].any(1)]
REP = {'glb': GLB, 'fps': FPS, 'leg_verts': {s: int(len(v)) for s, v in legs.items()}, 'clips': {}}
for clip in m.clips:
    ts = m.clip_times(clip)
    t0, t1 = ts[0], ts[-1]
    row = {}
    for s, ids in legs.items():
        worst, wt, wb = np.inf, None, None
        for t in np.arange(t0, t1 + 1e-6, 1.0 / FPS):
            P = m.skinned_positions(m.world(m.sample(clip, t)))[0][0]
            near_v = np.unique(cKDTree(P[ids]).query(P[np.unique(wolf_t)], distance_upper_bound=0.4)[1])
            vt = np.unique(wolf_t)
            close = vt[np.isfinite(cKDTree(P[ids]).query(P[vt], distance_upper_bound=0.4)[0])]
            if len(close) == 0:
                continue
            tri = wolf_t[np.isin(wolf_t, close).any(1)]
            d = G.point_tri_signed(P[ids], P, tri)
            k = int(d.argmin())
            if d[k] < worst:
                worst, wt, wb = float(d[k]), round(float(t), 3), str(dom[ids[k]])
        row[s] = {'min_cm': round(worst * 100, 2) if np.isfinite(worst) else None, 'at': wt, 'bone': wb}
    REP['clips'][clip] = row
    print('CLEAR', clip, json.dumps(row))
if OUTJ:
    json.dump(REP, open(OUTJ, 'w'), indent=1)
