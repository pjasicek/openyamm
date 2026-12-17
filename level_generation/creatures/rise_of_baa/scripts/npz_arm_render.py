#!/usr/bin/env python3
"""Quick software render of a body dump (f3_dump_mesh.py npz: rest pose, Blender Z-up) round one joint segment:
textured (per-pixel UV interpolation, nearest texel) with simple diffuse light, back faces dark magenta (so holes and
inside-out bands show). Audit lane F3 helper for blend-stage checks before a full rebuild.
Usage: npz_arm_render.py <npz> <basecolor png> <out png> --joints 'Bip01 L Forearm,Bip01 L Hand' [--views front,side,back]
       [--size 500] [--span 0.32] [--at 0.5 (view centre, elbow 0 -> wrist 1)]"""
import argparse

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('npz'); ap.add_argument('tex'); ap.add_argument('out')
ap.add_argument('--joints', required=True)
ap.add_argument('--views', default='front,side,back,inner')
ap.add_argument('--size', type=int, default=500)
ap.add_argument('--span', type=float, default=0.32)
ap.add_argument('--head-skip', type=int, default=1)
ap.add_argument('--at', type=float, default=0.5)
a = ap.parse_args()
D = np.load(a.npz)
P = D['P']; loops = D['loops']; start = D['start']; total = D['total']
uv = D['uv_UVMap']
bones = list(D['bones']); H = D['H']
ja, jb = a.joints.split(',')
A = H[bones.index(ja)]; B = H[bones.index(jb)]
C = A + a.at * (B - A); ax = (B - A) / np.linalg.norm(B - A)
head = D['f_head'] if 'f_head' in D and a.head_skip else np.zeros(len(start), int)
tris, tuv = [], []
for f in range(len(start)):
    if head[f]:
        continue
    s, n = start[f], total[f]
    for k in range(1, n - 1):
        tris.append((loops[s], loops[s + k], loops[s + k + 1])); tuv.append((s, s + k, s + k + 1))
tris = np.array(tris); tuv = np.array(tuv)
tex = np.asarray(Image.open(a.tex).convert('RGB')).astype(np.float32)
th, tw = tex.shape[:2]
up = np.array([0, 0, 1.0]); side = np.cross(ax, up); side /= np.linalg.norm(side)
nrm = np.cross(side, ax)
views = {'front': -np.array([0, -1.0, 0]), 'back': np.array([0, -1.0, 0]) * -1, 'side': side, 'inner': -side}
views['front'] = np.array([0, -1.0, 0]); views['back'] = np.array([0, 1.0, 0])
panels = []
for vname in a.views.split(','):
    d = views[vname]; d = d - (d @ ax) * ax * 0.0; d /= np.linalg.norm(d)   # camera looks along -d (from C + d)
    xr = np.cross(up, d); xr = xr / np.linalg.norm(xr) if np.linalg.norm(xr) > 1e-6 else side
    yr = np.cross(d, xr)
    S = a.size; scale = S / a.span
    X = (P - C) @ xr * scale + S / 2; Y = S / 2 - (P - C) @ yr * scale; Z = (P - C) @ d
    img = np.full((S, S, 3), 90, np.float32); zb = np.full((S, S), -1e9)
    sel = np.nonzero(((np.abs(X[tris] - S / 2) < S * 0.6).all(1)) & ((np.abs(Y[tris] - S / 2) < S * 0.6).all(1)))[0]
    for t in sel:
        i0, i1, i2 = tris[t]
        p0 = np.array([X[i0], Y[i0]]); p1 = np.array([X[i1], Y[i1]]); p2 = np.array([X[i2], Y[i2]])
        n3 = np.cross(P[i1] - P[i0], P[i2] - P[i0]); ln = np.linalg.norm(n3)
        if ln < 1e-12:
            continue
        n3 /= ln
        front = n3 @ d > 0
        x0, x1 = int(max(0, np.floor(min(p0[0], p1[0], p2[0])))), int(min(S - 1, np.ceil(max(p0[0], p1[0], p2[0]))))
        y0, y1 = int(max(0, np.floor(min(p0[1], p1[1], p2[1])))), int(min(S - 1, np.ceil(max(p0[1], p1[1], p2[1]))))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
        if abs(den) < 1e-9:
            continue
        w0 = ((p1[1] - p2[1]) * (gx - p2[0]) + (p2[0] - p1[0]) * (gy - p2[1])) / den
        w1 = ((p2[1] - p0[1]) * (gx - p2[0]) + (p0[0] - p2[0]) * (gy - p2[1])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        z = w0 * Z[i0] + w1 * Z[i1] + w2 * Z[i2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        win = inside & (z > sub)
        if not win.any():
            continue
        sub[win] = z[win]
        if front:
            u = w0 * uv[tuv[t, 0], 0] + w1 * uv[tuv[t, 1], 0] + w2 * uv[tuv[t, 2], 0]
            v = w0 * uv[tuv[t, 0], 1] + w1 * uv[tuv[t, 1], 1] + w2 * uv[tuv[t, 2], 1]
            tx = np.clip((u * tw).astype(int), 0, tw - 1); ty = np.clip(((1 - v) * th).astype(int), 0, th - 1)
            col = tex[ty, tx]
            shade = 0.45 + 0.55 * max(0.0, float(n3 @ (d + 0.4 * up) / np.linalg.norm(d + 0.4 * up)))
            img[y0:y1 + 1, x0:x1 + 1][win] = col[win] * shade
        else:
            img[y0:y1 + 1, x0:x1 + 1][win] = (200, 0, 200)
    panels.append(img)
out = np.concatenate(panels, axis=1).clip(0, 255).astype(np.uint8)
Image.fromarray(out).save(a.out)
print('RENDER', a.out, out.shape)
