#!/usr/bin/env python3
"""Source vertices farthest from the reduced surface (sampled densely): surf_dev.py <part> <tag> [n]
Prints the top deviations (part units and % of the longest side) with positions and the source face group."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
part, tag = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
s = np.load(HERE / f'work/{part}.npz'); r = np.load(HERE / f'work/{part}_{tag}.npz')
H = float(np.ptp(s['verts'], 0).max())
tri = r['verts'][r['faces']]
k = 10
i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = i + j <= k
b = np.stack([i[m], j[m], k - i[m] - j[m]], 1) / k
pts = np.einsum('sb,fbc->fsc', b, tri).reshape(-1, 3)
dist, _ = cKDTree(pts).query(s['verts'])
order = np.argsort(-dist)[:n]
print(part, tag, 'p99', round(float(np.percentile(dist, 99)) / H * 100, 3), '% max', round(float(dist.max()) / H * 100, 3), '%')
for o in order:
    print('  ', round(float(dist[o]), 4), round(float(dist[o]) / H * 100, 2), '%', s['verts'][o].round(3))
