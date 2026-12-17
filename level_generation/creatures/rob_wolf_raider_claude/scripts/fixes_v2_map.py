"""Fixes v2: vertex correspondence between the cleaned/fitted mesh (clean.npz / fitstages P_end) and the v1 rider rig
Body (rig_v1.npz), per group, by position. Writes work/diag_v2/map_fit_to_rig.npz (rig index per fit vertex, -1 none).
Usage: python3 fixes_v2_map.py"""
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parent.parent
D = N / 'work' / 'diag_v2'
r = np.load(D / 'rig_v1.npz')
c = np.load(D / 'clean.npz')
f = np.load(D / 'fitstages.npz')
P = f['P_end']
M = np.full(len(P), -1, np.int64)
for g in range(4):
    a = np.nonzero(c['group'] == g)[0]
    b = np.nonzero(r['group'] == g)[0]
    d, j = cKDTree(r['co'][b]).query(P[a])
    print('group', g, 'fit', len(a), 'rig', len(b), 'dist p50/max', np.round(np.percentile(d, [50, 100]), 6),
          'unique', len(set(j.tolist())))
    ok = d < 1e-4
    M[a[ok]] = b[j[ok]]
print('in order (fit i == rig i) for group 0:', bool((M[c['group'] == 0] == np.nonzero(c['group'] == 0)[0]).all()))
np.savez(D / 'map_fit_to_rig.npz', fit_to_rig=M)
