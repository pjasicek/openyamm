#!/usr/bin/env python3
"""Quick posed look without Blender or a browser (gltf venv): the body's LOD0 skinned at clip times, plus the prop
GLB on its socket node, flat-shaded orthographic rasters from the front, the right side and above, prop in orange,
floor line at y = 0. Usage: pose_look.py <body glb> <prop glb|-> <socket|-> <out png> <clip:t> [...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
from glb_mesh import read_mesh  # noqa: E402

body, prop, sock, out = sys.argv[1:5]; specs = sys.argv[5:]
m = Model(Glb(body)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]
P0 = m.primitives; USE = [k for k, pr in enumerate(P0) if pr['node'] == P0[0]['node'] and pr['skinned']]
tris, off = [], 0
for k in USE:
    tris.append(P0[k]['triangles'] + off); off += len(P0[k]['positions'])
tris = np.concatenate(tris)
if prop != '-':
    PP, _, _, PT = read_mesh(prop)
    nd = doc['nodes'][names.index(sock)]
    from glb_pose import trs_matrix
    Ls = trs_matrix(nd.get('translation', [0, 0, 0]), nd.get('rotation', [0, 0, 0, 1]), nd.get('scale', [1, 1, 1]))
    par = next(i for i, n in enumerate(doc['nodes']) if names.index(sock) in n.get('children', []))
S = 300


def draw(X, F, col, img, zb, view, lo, sc, ox):
    a = {0: (0, 1, 2, 1), 1: (2, 1, 0, -1), 2: (0, 2, 1, -1)}[view]   # front: x,y depth z; side: z,y depth -x; top: x,z
    u, v, dsel, dsign = a
    U = (X[:, u] - lo[0]) * sc + ox; V = S * 2 - 20 - (X[:, v] - lo[1]) * sc if view != 2 else (X[:, v] - lo[1]) * sc + 20
    D = X[:, dsel] * dsign
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    L = np.array([0.4, 0.7, 0.6]); L /= np.linalg.norm(L)
    sh = 0.35 + 0.65 * np.abs(n @ L)
    H, W = zb.shape
    for fi, f in enumerate(F):
        x0, y0 = U[f], V[f]
        mnx, mxx = int(max(np.floor(x0.min()), 0)), int(min(np.ceil(x0.max()), W - 1))
        mny, mxy = int(max(np.floor(y0.min()), 0)), int(min(np.ceil(y0.max()), H - 1))
        if mxx < mnx or mxy < mny: continue
        gx, gy = np.meshgrid(np.arange(mnx, mxx + 1) + .5, np.arange(mny, mxy + 1) + .5)
        d = (y0[1] - y0[2]) * (x0[0] - x0[2]) + (x0[2] - x0[1]) * (y0[0] - y0[2])
        if abs(d) < 1e-9: continue
        l0 = ((y0[1] - y0[2]) * (gx - x0[2]) + (x0[2] - x0[1]) * (gy - y0[2])) / d
        l1 = ((y0[2] - y0[0]) * (gx - x0[2]) + (x0[0] - x0[2]) * (gy - y0[2])) / d
        l2 = 1 - l0 - l1; mk = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not mk.any(): continue
        dz = (l0 * D[f[0]] + l1 * D[f[1]] + l2 * D[f[2]])[mk]
        yy, xx = gy[mk].astype(int), gx[mk].astype(int); keep = dz > zb[yy, xx]
        zb[yy[keep], xx[keep]] = dz[keep]; img[yy[keep], xx[keep]] = (np.array(col) * sh[fi]).astype(np.uint8)


panels = []
for spec in specs:
    clip, t = spec.split(':'); t = float(t)
    W = m.world(m.sample(clip, t))
    sp = m.skinned_positions(W); X = np.concatenate([sp[k][0] for k in USE])
    objs = [(X, tris, (200, 190, 185))]
    if prop != '-':
        M = W[names.index(sock)]; objs.append((PP @ M[:3, :3].T + M[:3, 3], PT, (255, 150, 40)))
    allX = np.concatenate([o[0] for o in objs])
    lo3 = allX.min(0) - 0.05; hi3 = allX.max(0) + 0.05; lo3[1] = min(lo3[1], -0.05)
    sc = (S * 2 - 40) / max((hi3 - lo3).max(), 1e-6)
    for view in (0, 1, 2):
        img = np.full((S * 2, S * 2, 3), 70, np.uint8); zb = np.full((S * 2, S * 2), -1e9)
        lo = {0: (lo3[0], lo3[1]), 1: (lo3[2], lo3[1]), 2: (lo3[0], lo3[2])}[view]
        for X_, F_, c in objs:
            draw(X_, F_, c, img, zb, view, lo, sc, 20)
        im = Image.fromarray(img); dr = ImageDraw.Draw(im)
        if view != 2:
            fy = S * 2 - 20 - (0 - lo[1]) * sc; dr.line([(0, fy), (S * 2, fy)], fill=(90, 200, 90))
        dr.text((6, 6), f'{clip} {t:.2f}s ' + ('front' if view == 0 else 'side' if view == 1 else 'top'), fill=(255, 255, 160))
        panels.append(im)
cols = 3; rows = len(specs)
sheet = Image.new('RGB', (cols * S * 2, rows * S * 2))
for i, p in enumerate(panels): sheet.paste(p, ((i % cols) * S * 2, (i // cols) * S * 2))
sheet.save(out); print('LOOK', out, sheet.size)
