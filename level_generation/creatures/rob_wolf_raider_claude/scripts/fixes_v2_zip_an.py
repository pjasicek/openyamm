"""Fixes v2: plan the wolf body repair (zip_wr.plan) on the cleaned body, decided in fit space before the head ICP
(P_glob) and smoothed in the v1 bind (fit_v1 positions). Reports the topology before and after, the loops and the
strips. Writes work/diag_v2/zip_plan.npz (the body's final polygons in clean_v1 / fit_v1 vertex ids, the trimmed
clean faces, the zip triangles, the smoothed bind positions) and work/diag_v2/zip_an.json.
Usage: python3 fixes_v2_zip_an.py [reach] [fold_w] [smooth iterations]"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixes_v2_geo as G  # noqa: E402
import zip_wr as Z  # noqa: E402

N = HERE.parent
D = N / 'work' / 'diag_v2'
REACH = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
FOLDW = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
SMOOTH = int(sys.argv[3]) if len(sys.argv) > 3 else 3
CAP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.01
FS = np.load(D / 'fitstages.npz')
clean = np.load(D / 'clean.npz')
Pg, Pe = FS['P_glob'], FS['P_end']
pc = G.polys(clean['loop_verts'], clean['loop_tot'])
gc = np.array([clean['group'][p[0]] for p in pc])
PL = Z.plan(Pg, pc, gc == 0, reach=REACH, fold_w=FOLDW, smooth_iters=SMOOTH, P_bind=Pe, smooth_cap=CAP)
OUT = PL['report']
T = np.array(PL['new_tris'])
for nm, P in (('glob', Pg), ('bind_v1', PL['P_smooth'])):
    E = np.concatenate([np.linalg.norm(P[T[:, i]] - P[T[:, (i + 1) % 3]], axis=1) for i in range(3)])
    OUT['strip_' + nm] = {'tris': int(len(T)), 'edge_p50': round(float(np.median(E)), 4),
                          'edge_p95': round(float(np.percentile(E, 95)), 4), 'edge_max': round(float(E.max()), 4)}
used = set(int(v) for p in PL['polys'] for v in p)
body_v = np.nonzero(clean['group'] == 0)[0]
OUT['loose_after'] = int(sum(1 for i in body_v if int(i) not in used))
# folds left: zip triangles whose normal turns > 100 degrees from a neighbouring original face across a shared edge
FN = G.face_normals(Pg, np.array([p[:3] for p in PL['polys']]))
for k, v in OUT.items():
    if k != 'loops':
        print(k, v)
for r in sorted(OUT['loops'], key=lambda r: -r['n'])[:12]:
    print('LOOP', r)
tot = np.array([len(p) for p in PL['polys']])
np.savez(D / 'zip_plan.npz', body_loop_verts=np.concatenate(PL['polys']), body_loop_tot=tot,
         trim_faces=np.nonzero(PL['trimmed'])[0], tris=T, rim_verts=np.array(PL['rim_verts']),
         P_bind=PL['P_smooth'], reach=REACH, fold_w=FOLDW, smooth=SMOOTH, cap=CAP)
json.dump(OUT, open(D / 'zip_an.json', 'w'), indent=1, default=float)
