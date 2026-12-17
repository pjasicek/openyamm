"""Fixes v2: how far the rim smoothing of zip_plan.npz moved the bind vertices (debug print)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = HERE.parent
D = N / 'work' / 'diag_v2'
plan = np.load(D / 'zip_plan.npz')
FS = np.load(D / 'fitstages.npz')
mv = np.linalg.norm(plan['P_bind'] - FS['P_end'], axis=1)
rim = plan['rim_verts']
print('rim verts', len(rim), 'moved p50/p90/p99/max', np.round(np.percentile(mv[rim], [50, 90, 99, 100]), 4))
for v in np.argsort(-mv)[:12]:
    print(int(v), round(float(mv[v]), 4), np.round(FS['P_end'][v], 3))
