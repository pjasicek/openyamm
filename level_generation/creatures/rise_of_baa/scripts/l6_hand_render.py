#!/usr/bin/env python3
"""Lane L6 grip fixes: flat-shaded orthographic close-ups of a hand (LOD0 skin posed at <clip> <t>), with the hand's
finger bones drawn as lines (red: index..little, magenta: thumb), and optionally the held prop (its LOD0 mesh in the
socket node's space, steel). Views in the hand's frame (hand joint axes): +x, -x, +z, -z, +y (from the fingertips).
Vertex colour: by dominant joint (hand tan, fingers per finger hue, other grey).
Usage: l6_hand_render.py <body glb> <side L|R> <out png> [--clip Standing] [--t 0] [--prop glb --socket name]
       [--max-tri cm2] [--ymin m] [--span m] [--size px]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('side')
ap.add_argument('out')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--t', type=float, default=0.0)
ap.add_argument('--prop')
ap.add_argument('--socket')
ap.add_argument('--span', type=float, default=0.24)
ap.add_argument('--size', type=int, default=320)
ap.add_argument('--ymin', type=float, default=-1.0, help='hide body triangles below this hand-local y (a sleeve)')
ap.add_argument('--max-tri', type=float, default=0.0, help='cm2: hide body triangles larger than this (the sleeve flaps)')
a = ap.parse_args()
g = Glb(a.glb)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
W = m.world(m.sample(a.clip, a.t))
sp = m.skinned_positions(W)
pr = next(k for k, p in enumerate(m.primitives) if p['skinned'])
P = sp[pr][0]
p0 = m.primitives[pr]
T = p0['triangles']
dom = p0['joints'][np.arange(len(P)), p0['weights'].argmax(1)]
H = W[ni[f'B_{a.side}_Hand']]
Hr = H[:3, :3] / np.linalg.norm(H[:3, :3], axis=0)
hc = H[:3, 3]
hues = {0: (235, 120, 150), 1: (240, 200, 80), 2: (120, 220, 120), 3: (100, 170, 240), 4: (200, 120, 240)}
col = np.zeros((len(P), 3))
for k in range(len(P)):
    n = jn[dom[k]]
    if n == f'B_{a.side}_Hand':
        col[k] = (190, 150, 120)
    elif n.startswith(f'B_{a.side}_Finger'):
        col[k] = hues[int(n[len(f'B_{a.side}_Finger')])]
    else:
        col[k] = (130, 130, 130)
if a.max_tri > 0:
    _ar = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) * 1e4
    T = T[_ar < a.max_tri]
if a.ymin > -1:
    ly = (P - hc) @ Hr[:, 1]
    T = T[(ly[T] > a.ymin).all(1)]
tris = [(P, T, col, None)]
if a.prop:
    pg = Glb(a.prop)
    pp = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
    pt = pg.accessor(pg.json['meshes'][0]['primitives'][0]['indices']).astype(int).reshape(-1, 3)
    S = W[ni[a.socket]]
    pw = pp @ S[:3, :3].T + S[:3, 3]
    tris.append((pw, pt, np.tile([150.0, 165, 180], (len(pw), 1)), None))
bones = []
for n in jn:
    if n.startswith(f'B_{a.side}_Finger'):
        par = m.parent[ni[n]]
        bones.append((W[par][:3, 3], W[ni[n]][:3, 3], (255, 0, 255) if n[len(f'B_{a.side}_Finger')] == '0' else (255, 40, 40)))
# the bone-frame palmar normal (right: across x fwd, left: its negative), drawn yellow from the finger-root centroid
_mcp = np.array([W[ni[f'B_{a.side}_Finger{i}']][:3, 3] for i in (1, 2, 3, 4)])
_kn = _mcp.mean(0)
_fwd = (_kn - hc) / np.linalg.norm(_kn - hc)
_acr = _mcp[0] - _mcp[3]
_acr -= _fwd * (_acr @ _fwd)
_acr /= np.linalg.norm(_acr)
_nrm = np.cross(_acr, _fwd) * (1 if a.side == 'R' else -1)
bones.append((_kn, _kn + 0.05 * _nrm, (255, 255, 0)))
bones.append((_kn, _kn + 0.03 * _acr, (0, 255, 255)))
views = {'+x': np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]), '-x': np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]),
         '+z': np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]), '-z': np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1]]),
         '+y': np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])}
centre = hc + Hr @ np.array([0, 0.07, 0])
S_, span = a.size, a.span
sheet = Image.new('RGB', (S_ * len(views), S_ + 20), (30, 30, 30))
for vi, (vn, Rv) in enumerate(views.items()):
    R = Rv @ Hr.T          # world -> view (rows: screen x, screen y, depth towards the camera)
    img = np.full((S_, S_, 3), (92, 95, 101), np.uint8)
    zb = np.full((S_, S_), -1e9)
    sc = S_ / span
    for Pw, Tt, C, _ in tris:
        X = (Pw - centre) @ R.T
        keep = np.all(np.abs(X[Tt][:, :, :2]).max(1) < span * 0.6, axis=1) & (np.linalg.norm(Pw[Tt].mean(1) - centre, axis=1) < span * 0.7)
        px = X[:, 0] * sc + S_ / 2
        py = S_ / 2 - X[:, 1] * sc
        for t in Tt[keep]:
            xs, ys, zs = px[t], py[t], X[t, 2]
            n = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
            shade = 0.35 + 0.65 * abs(n[2]) / max(np.linalg.norm(n), 1e-12)
            x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), S_ - 1))
            y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), S_ - 1))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9:
                continue
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = ins & (z > sub)
            sub[upd] = z[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = (C[t].mean(0) * shade).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for p, q, c in bones:
        a_, b_ = (p - centre) @ R.T, (q - centre) @ R.T
        d.line([(a_[0] * sc + S_ / 2, S_ / 2 - a_[1] * sc), (b_[0] * sc + S_ / 2, S_ / 2 - b_[1] * sc)], fill=c, width=1)
        d.ellipse([b_[0] * sc + S_ / 2 - 2, S_ / 2 - b_[1] * sc - 2, b_[0] * sc + S_ / 2 + 2, S_ / 2 - b_[1] * sc + 2], fill=c)
    sheet.paste(im, (vi * S_, 20))
    ImageDraw.Draw(sheet).text((vi * S_ + 6, 4), f'camera on hand {vn}  {a.clip} {a.t:.3f}s', fill=(255, 255, 0))
sheet.save(a.out)
print('wrote', a.out)
