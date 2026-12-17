#!/usr/bin/env python3
"""Tier A scalp under the hair cap painted as hair (orchestrator review of capped_a2: dark slits and wedges in the
hair at the crown and along the braid band). Where the cap's layers part, the view goes through to the head's scalp,
which no master saw (the cap hid it) and body_head_paint filled with mid brown; in the cap's shadow it reads as a
black or dark brown slit. This gives the scalp the colour of the hair above it.

A body vertex is covered when a ray from it along its normal hits a cap triangle within --dist; a texel of a body
triangle (bind pose, centroid y > --min-y) whose interpolated cover is > 0.5 takes the cap paint's colour at the
nearest cap surface point (cap triangles sampled on an 8-step barycentric grid), times --shade. The paint's mask gets
255 there. Usage: scalp_hair.py <glb with body + cap> <head png> <cap png> <out png> [--cap-material Elf_hair_a]
[--dist 0.03] [--min-y 1.40] [--shade 0.9]"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('png')
ap.add_argument('cap_png')
ap.add_argument('out')
ap.add_argument('--cap-material', default='Elf_hair_a')
ap.add_argument('--dist', type=float, default=0.03)
ap.add_argument('--min-y', type=float, default=1.40)
ap.add_argument('--shade', type=float, default=0.9)
a = ap.parse_args()

g = glb.Glb(a.glb)
d = g.doc
mesh = next(m for m in d['meshes'] if m['name'] == 'M154')
body = mesh['primitives'][0]
cap = next(p for p in mesh['primitives'] if d['materials'][p['material']]['name'] == a.cap_material)
bp = g.accessor(body['attributes']['POSITION'])
bn = g.accessor(body['attributes']['NORMAL'])
bu = g.accessor(body['attributes']['TEXCOORD_0'])
bt = g.accessor(body['indices']).reshape(-1, 3)
cp = g.accessor(cap['attributes']['POSITION'])
cu = g.accessor(cap['attributes']['TEXCOORD_0'])
ct = g.accessor(cap['indices']).reshape(-1, 3)

img = np.asarray(Image.open(a.png).convert('RGB')).astype(np.float32)
H, W, _ = img.shape
capimg = np.asarray(Image.open(a.cap_png).convert('RGB')).astype(np.float32)
CH, CW, _ = capimg.shape
mask = np.asarray(Image.open(a.png.replace('.png', '_mask.png')).convert('L')).copy()

# cover per body vertex: ray p + t n (0 < t < dist) against cap triangles (Moller-Trumbore, chunked)
sel_t = bt[bp[bt].mean(1)[:, 1] > a.min_y]
verts = np.unique(sel_t)
A, B, C = cp[ct[:, 0]], cp[ct[:, 1]], cp[ct[:, 2]]
e1, e2 = B - A, C - A
cover = np.zeros(len(bp), np.float32)
tree_c = cKDTree(cp[ct].mean(1))
for v in verts:
    o, dvec = bp[v], bn[v] / max(np.linalg.norm(bn[v]), 1e-9)
    cand = tree_c.query_ball_point(o, a.dist + 0.03)
    if not cand:
        continue
    cand = np.array(cand)
    pv = np.cross(dvec, e2[cand])
    det = (e1[cand] * pv).sum(1)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    tv = o - A[cand]
    u = (tv * pv).sum(1) * inv
    qv = np.cross(tv, e1[cand])
    w = (qv * dvec).sum(1) * inv
    t = (qv * e2[cand]).sum(1) * inv
    if np.any(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0) & (t < a.dist)):
        cover[v] = 1

# cap surface samples for the colour
st = np.array([(i, j) for i in range(9) for j in range(9 - i)], np.float32) / 8
bc = np.stack([1 - st.sum(1), st[:, 0], st[:, 1]], 1)
sp = np.einsum('kc,tcd->tkd', bc, cp[ct]).reshape(-1, 3)
su = np.einsum('kc,tcd->tkd', bc, cu[ct]).reshape(-1, 2)
scol = capimg[np.clip((su[:, 1] % 1) * CH, 0, CH - 1).astype(int), np.clip((su[:, 0] % 1) * CW, 0, CW - 1).astype(int)]
tree_s = cKDTree(sp)

out = img.copy()
n_tex = 0
for t3 in sel_t:
    cv = cover[t3]
    if cv.max() == 0:
        continue
    p3, q = bp[t3], bu[t3] * [W, H]
    x0, y0 = np.floor(q.min(0)).astype(int) - 1
    x1, y1 = np.ceil(q.max(0)).astype(int) + 1
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    P = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    T = np.array([[q[0, 0] - q[2, 0], q[1, 0] - q[2, 0]], [q[0, 1] - q[2, 1], q[1, 1] - q[2, 1]]])
    if abs(np.linalg.det(T)) < 1e-9:
        continue
    l12 = np.linalg.solve(T, (P - q[2]).T).T
    l = np.column_stack([l12, 1 - l12.sum(1)])
    ok = np.all(l > -0.02, 1) & ((l @ cv) > 0.5)
    px, py = xs.ravel()[ok], ys.ravel()[ok]
    inside = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    px, py, lw = px[inside], py[inside], l[ok][inside]
    if not len(px):
        continue
    dd, j = tree_s.query(lw @ p3, k=4)
    wgt = 1 / np.maximum(dd, 1e-5)
    out[py, px] = (scol[j] * wgt[..., None]).sum(1) / wgt.sum(1)[:, None] * a.shade
    mask[py, px] = 255
    n_tex += len(px)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(a.out)
Image.fromarray(mask).save(a.out.replace('.png', '_mask.png'))
print(f'body vertices above y {a.min_y}: {len(verts)}, covered by the cap {int(cover[verts].sum())}; '
      f'scalp texels painted as hair {n_tex} -> {a.out}')
