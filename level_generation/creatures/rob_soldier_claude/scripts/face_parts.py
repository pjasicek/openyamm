"""Garment part per body face of the installed mesh, carried from the base rebuild's labelled mesh
(mm6_gua_rebuild_claude/work/final_v1_uv.npz: part, garm per face, bind-pose corners P) by nearest face centre with a
normal check. Writes work/face_parts.npz (part, garm per face of work/lod0_before.npz) and prints per-part face count,
centre height range and mean |x|, to name the parts.
Usage: face_parts.py"""
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
src = np.load(HERE.parent / 'mm6_gua_rebuild_claude' / 'work' / 'final_v1_uv.npz')
d = np.load(HERE / 'work' / 'lod0_before.npz')
P0 = src["P"][..., [0, 2, 1]] * np.array([1.0, 1.0, -1.0])   # Blender Z-up -> glTF Y-up
c0 = P0.mean(1)
n0 = np.cross(P0[:, 1] - P0[:, 0], P0[:, 2] - P0[:, 0])
n0 /= np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-12)
P1 = d['pos'][d['tri']]
c1 = P1.mean(1)
n1 = np.cross(P1[:, 1] - P1[:, 0], P1[:, 2] - P1[:, 0])
n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12)
# the base npz may be in another frame (pre-fit export): align by bounding boxes of both
lo0, hi0, lo1, hi1 = c0.min(0), c0.max(0), c1.min(0), c1.max(0)
print('base bbox', lo0.round(3), hi0.round(3), 'installed bbox', lo1.round(3), hi1.round(3))
scale = (hi1 - lo1) / (hi0 - lo0)
c0a = (c0 - (lo0 + hi0) / 2) * scale + (lo1 + hi1) / 2
tree = cKDTree(c0a)
dist, cand = tree.query(c1, k=8)
dots = (n0[cand] * n1[:, None]).sum(-1)
cost = dist + np.where(dots < 0.3, 1.0, 0.0)
best = cand[np.arange(len(c1)), np.argmin(cost, 1)]
part, garm = src['part'][best], src['garm'][best]
print('match distance p50/p95/max mm', (np.percentile(dist.min(1), [50, 95, 100]) * 1000).round(1))
for p in np.unique(part):
    s = part == p
    print(f'part {p:2d}: faces {s.sum():5d} y {c1[s, 1].min():.2f}..{c1[s, 1].max():.2f} mean|x| {np.abs(c1[s, 0]).mean():.2f}'
          f' garm {np.unique(garm[s]).tolist()}')
np.savez(HERE / 'work' / 'face_parts.npz', part=part, garm=garm)
