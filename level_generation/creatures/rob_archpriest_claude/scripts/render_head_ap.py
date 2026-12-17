#!/usr/bin/env python3
"""Quick textured orthographic renders of the head at rest (numpy, no GL): head faces with the head set through HeadUV,
the rest with the body paint through UVMap, soft Lambert light; front, three-quarter, profile, low three-quarter.
Beside each, the clean master of that side at the same eye line for comparison.
Args: <out png> [head basecolor png] (default textures/ap_head_basecolor.png)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work' / 'head_tris.npz')
P, N, HU, BU, PT, HD = D['p'], D['n'], D['hu'], D['bu'], D['part'], D['head'].astype(bool)
headtex = np.asarray(Image.open(sys.argv[2] if len(sys.argv) > 2 else HERE / 'textures' / 'ap_head_basecolor.png').convert('RGB')).astype(np.float32) / 255
bodytex = np.asarray(Image.open(HERE / 'textures' / 'ap_basecolor.png').convert('RGB')).astype(np.float32) / 255
keep = ~np.isin(PT, [4, 6]) & (P.mean(1)[:, 2] > 0.7)
C = np.array([0.0, 0.05, 0.93]); HALF = 0.17; RES = 600
import os
CLASSMAP = os.environ.get('CLASSMAP') == '1'
if os.environ.get('ZOOM'):   # debug: 'cx,cy,cz,half'
    _z = [float(v) for v in os.environ['ZOOM'].split(',')]; C = np.array(_z[:3]); HALF = _z[3]   # tint: head skin green, head hair cyan, body skin red, body hair blue


def render(az, el):
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r); u = np.cross(d, r)
    img = np.full((RES, RES, 3), 0.25, np.float32); Z = np.full((RES, RES), -1e9)
    light = d * 0.6 + np.array([0.2, -0.3, 0.6]); light /= np.linalg.norm(light)
    for k in np.nonzero(keep)[0]:
        Q = P[k] - C; sx = (Q @ r / HALF + 1) * RES / 2; sy = (1 - Q @ u / HALF) * RES / 2; zz = Q @ d
        x0, x1 = int(max(sx.min(), 0)), int(min(sx.max() + 1, RES - 1)); y0, y1 = int(max(sy.min(), 0)), int(min(sy.max() + 1, RES - 1))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
        if abs(den) < 1e-12: continue
        l0 = ((sy[1] - sy[2]) * (xs - sx[2]) + (sx[2] - sx[1]) * (ys - sy[2])) / den
        l1 = ((sy[2] - sy[0]) * (xs - sx[2]) + (sx[0] - sx[2]) * (ys - sy[2])) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        z = l0 * zz[0] + l1 * zz[1] + l2 * zz[2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; w = m & (z > sub)
        if not w.any(): continue
        sub[w] = z[w]
        uv = (HU if HD[k] else BU)[k]; tex = headtex if HD[k] else bodytex
        uu = l0[w] * uv[0, 0] + l1[w] * uv[1, 0] + l2[w] * uv[2, 0]; vv = l0[w] * uv[0, 1] + l1[w] * uv[1, 1] + l2[w] * uv[2, 1]
        th, tw = tex.shape[:2]
        c = tex[np.clip(((1 - vv) * th).astype(int), 0, th - 1), np.clip((uu * tw).astype(int), 0, tw - 1)]
        if CLASSMAP:   # debug: which texture set and part each face uses
            tint = {(1, 1): (0.2, 1, 0.2), (2, 1): (0.2, 1, 1), (1, 0): (1, 0.2, 0.2), (2, 0): (0.2, 0.2, 1)}.get((int(PT[k]), int(HD[k])), (1, 1, 1))
            c = c * 0.5 + np.array(tint, np.float32) * 0.25
        n = l0[w, None] * N[k, 0] + l1[w, None] * N[k, 1] + l2[w, None] * N[k, 2]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        sh = 0.55 + 0.45 * np.clip(n @ light, 0, 1)
        img[y0:y1 + 1, x0:x1 + 1][w] = c * sh[:, None]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


views = [(0, 0), (35, 0), (90, 0), (-35, -20), (-90, 0)]
if os.environ.get('VIEWS'):   # debug: 'az:el,az:el'
    views = [tuple(float(x) for x in v.split(':')) for v in os.environ['VIEWS'].split(',')]
tiles = [render(az, el) for az, el in views]
W = Image.new('RGB', (RES * len(tiles), RES), (40, 40, 40))
for i, t in enumerate(tiles): W.paste(t, (i * RES, 0))
W.save(sys.argv[1]); print('RENDER', sys.argv[1])
