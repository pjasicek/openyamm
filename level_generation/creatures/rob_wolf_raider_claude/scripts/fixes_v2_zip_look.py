"""Quick offline looks (softrender) at the wolf body: 'v1' (the cleaned body as it is in v1) or 'plan' (the repaired
body of work/diag_v2/zip_plan.npz, zip triangles green unless 'plain'), in the v1 bind. Writes
work/diag_v2/soft/<tag>_<view>.png. Usage: python3 fixes_v2_zip_look.py <tag> v1|plan [plain] [smooth]"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixes_v2_geo as G  # noqa: E402
import softrender as SR  # noqa: E402

N = HERE.parent
D = N / 'work' / 'diag_v2'
tag, mode = sys.argv[1], sys.argv[2]
plain = 'plain' in sys.argv[3:]
smooth = 'smooth' in sys.argv[3:]
FS = np.load(D / 'fitstages.npz')
clean = np.load(D / 'clean.npz')
pc = G.polys(clean['loop_verts'], clean['loop_tot'])
gc = np.array([clean['group'][p[0]] for p in pc])
if mode == 'v1':
    P = FS['P_end']
    T, own = G.tris_of(pc, gc == 0)
    cnt, _ = G.edge_use(pc, gc == 0)
    rim = np.array([any(cnt[(min(int(a), int(b)), max(int(a), int(b)))] == 1
                        for a, b in zip(pc[i], np.roll(pc[i], -1))) for i in own])
    col = np.tile([0.72, 0.72, 0.74], (len(T), 1))
    if not plain:
        col[rim] = (0.95, 0.6, 0.2)
else:
    plan = np.load(D / 'zip_plan.npz')
    P = plan['P_bind']
    body = G.polys(plan['body_loop_verts'], plan['body_loop_tot'])
    T, own = G.tris_of(body)
    newset = set(tuple(sorted(t)) for t in plan['tris'].tolist())
    isnew = np.array([tuple(sorted(body[i].tolist())) in newset for i in own])
    col = np.tile([0.72, 0.72, 0.74], (len(T), 1))
    if not plain:
        col[isnew] = (0.3, 0.85, 0.35)
out = D / 'soft'
out.mkdir(exist_ok=True)
B = clean['group'] == 0
VIEWS = (('front', ((-0.6, 0.6), (-1.75, -0.2), (0.9, 2.4)), ((0, -1, 0.12), (0, 0, 1))),
         ('tq', ((-0.6, 0.7), (-1.75, -0.2), (0.9, 2.4)), ((0.62, -0.72, 0.3), (0, 0, 1))),
         ('under', ((-0.6, 0.6), (-1.75, -0.2), (0.9, 2.4)), ((0, -0.5, -1), (0, -1, 0))),
         ('zneckL', ((0.0, 0.7), (-1.25, -0.35), (1.3, 2.3)), ((1, -0.2, 0.1), (0, 0, 1))),
         ('zneckR', ((-0.7, 0.0), (-1.25, -0.35), (1.3, 2.3)), ((-1, -0.2, 0.1), (0, 0, 1))),
         ('zthroat', ((-0.45, 0.45), (-1.45, -0.6), (1.1, 1.95)), ((0, -0.5, -1), (0, -1, 0))),
         ('zcheek', ((-0.3, 0.45), (-1.7, -0.85), (1.4, 2.2)), ((0.7, -0.7, 0.1), (0, 0, 1))),
         ('haunch', ((-0.7, 0.7), (0.2, 1.6), (0.9, 2.2)), ((0.4, 1, 0.6), (0, 0, 1))))
for nm, box, (d, up) in VIEWS:
    m = B & (P[:, 0] > box[0][0]) & (P[:, 0] < box[0][1]) & (P[:, 1] > box[1][0]) & (P[:, 1] < box[1][1]) & \
        (P[:, 2] > box[2][0]) & (P[:, 2] < box[2][1])
    SR.render(P, T, d, up, out / f'{tag}_{nm}.png', colours=col, frame_pts=P[m], size=700, margin=1.02,
              smooth=smooth)
print('LOOKS', out, tag)
