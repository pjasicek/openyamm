"""Second opinion on the rider's lower legs against the wolf in the solved clips (rider_clips_v2.npz on the dump's
wolf poses), every frame:
  body   generalised winding number against the wolf body (group 0, closed after the zip repair): inside when > 0.5;
         depth = distance to the body mesh
  tack   signed distance to the nearest tack triangle (group 2, open shells), within 6 cm
  small  signed distance to the nearest small-part triangle (group 1: eyes, studs, teeth), within 6 cm
Per clip and side: the deepest of each (cm, negative = inside), its frame and bone, and the count of frames with
anything inside the body. Usage: python3 leg_verify.py [clip ...] [--json out]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402
import rider_geom as G  # noqa: E402

N = HERE.parent
R = F.Rig()
C = np.load(N / 'work' / 'rider_clips_v2.npz', allow_pickle=True)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUTJ = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
if OUTJ:
    args = [a for a in args if a != OUTJ]
CLIPS = args or ['Standing', 'Walking', 'Running', 'Fidget', 'Hit', 'AttackMelee', 'Death', 'Dead']
names = np.array(R.names)
dom = names[R.W.argmax(1)]
gr = R.group
T = R.tris
TB = T[(gr[T] == 0).all(1)]
TT = T[(gr[T] == 2).all(1)]
TS = T[(gr[T] == 1).all(1)]
LEGS = {s: np.nonzero((gr == 3) & np.isin(dom, [f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0']))[0] for s in 'LR'}


def near_signed(X, P, tri, reach=0.06):
    vt = np.unique(tri)
    d, _ = cKDTree(X).query(P[vt], distance_upper_bound=reach + 0.15)
    close = vt[np.isfinite(d)]
    if len(close) == 0:
        return np.full(len(X), np.inf)
    sub = tri[np.isin(tri, close).any(1)]
    s = G.point_tri_signed(X, P, sub)
    s[np.abs(s) > reach] = np.inf
    return s


rep = {}
for clip in CLIPS:
    B = C['basis_' + clip]
    row = {}
    for s in 'LR':
        row[s] = {'body_cm': 99.0, 'body_frame': None, 'body_bone': None, 'body_frames_inside': 0,
                  'tack_cm': 99.0, 'small_cm': 99.0}
    for f in range(len(B)):
        basis = R.carry.copy()
        basis[R.rider] = B[f]
        P4 = R.fk(R.wolf_pose(clip, f), basis)
        P = R.skin(P4)
        for s in 'LR':
            ids = LEGS[s]
            X = P[ids]
            w = G.winding(X, P, TB)
            inside = w > 0.5
            r = row[s]
            if inside.any():
                r['body_frames_inside'] += 1
                dist = G.point_tri_distance(X[inside], P, TB)
                k = int(dist.argmax())
                if -dist[k] * 100 < r['body_cm']:
                    r['body_cm'] = round(-float(dist[k]) * 100, 2)
                    r['body_frame'] = f
                    r['body_bone'] = str(dom[ids[np.nonzero(inside)[0][k]]])
            else:
                dist = G.point_tri_distance(X, P, TB)
                if dist.min() * 100 < r['body_cm']:
                    r['body_cm'] = round(float(dist.min()) * 100, 2)
                    r['body_frame'] = f
                    r['body_bone'] = str(dom[ids[int(dist.argmin())]])
            for key, tri in (('tack_cm', TT), ('small_cm', TS)):
                d = near_signed(X, P, tri)
                if np.isfinite(d).any():
                    r[key] = round(min(r[key], float(d[np.isfinite(d)].min()) * 100), 2)
    rep[clip] = row
    print('LEGS', clip, json.dumps(row))
if OUTJ:
    json.dump(rep, open(OUTJ, 'w'), indent=1)
