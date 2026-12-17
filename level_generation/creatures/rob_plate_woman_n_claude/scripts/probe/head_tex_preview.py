"""Textured preview of one tier's head (numpy raster, orthographic, rest pose): head faces sample the head set through
HeadUV, the tier's other faces near the head the body paint through UV_<T>. Views front, quarter, left, back.
Args: <tier> <head basecolor png> <out png> [body basecolor png (default textures/pw_<t>_basecolor.png)]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[2]
T = sys.argv[1]
D = np.load(HERE / f'work/head_tris_{T}.npz')
P, N, HU, BU, HD = D['p'], D['n'], D['hu'], D['bu'], D['head'].astype(bool)
head = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
body = np.asarray(Image.open(sys.argv[4] if len(sys.argv) > 4 else HERE / f'textures/pw_{T}_basecolor.png').convert('RGB')).astype(np.float32)
ctr = P[HD].reshape(-1, 3).mean(0)
near = np.linalg.norm(P.mean(1) - ctr, axis=1) < 0.25
S = 900; half = 0.17
tiles = []
for name, yaw in (('front', 0), ('quarter', 35), ('left', 90), ('back', 180)):
    a = np.radians(yaw)
    d = np.array([np.sin(a), -np.cos(a), 0.0])           # toward the viewer
    r = np.array([np.cos(a), np.sin(a), 0.0]); u = np.array([0, 0, 1.0])
    Q = P[near] - ctr; sx = (Q @ r / half + 1) * S / 2; sy = (1 - Q @ u / half) * S / 2; zz = Q @ d
    nn = N[near]; hd = HD[near]; huv = HU[near]; buv = BU[near]
    Z = np.full((S, S), -1e9); img = np.full((S, S, 3), 70.0)
    L = np.array([0.3, -0.8, 0.5]); L /= np.linalg.norm(L)
    for k in range(len(Q)):
        ax, bx, cx = sx[k]; ay, by, cy = sy[k]
        x0, x1 = int(max(min(ax, bx, cx), 0)), int(min(max(ax, bx, cx) + 1, S - 1))
        y0, y1 = int(max(min(ay, by, cy), 0)), int(min(max(ay, by, cy) + 1, S - 1))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12: continue
        l0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den; l1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        z = l0 * zz[k, 0] + l1 * zz[k, 1] + l2 * zz[k, 2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; w = m & (z > sub)
        if not w.any(): continue
        sub[w] = z[w]
        uvs = huv[k] if hd[k] else buv[k]; tex = head if hd[k] else body
        uu = l0[w] * uvs[0, 0] + l1[w] * uvs[1, 0] + l2[w] * uvs[2, 0]
        vv = l0[w] * uvs[0, 1] + l1[w] * uvs[1, 1] + l2[w] * uvs[2, 1]
        th, tw = tex.shape[:2]
        c = tex[np.clip(((1 - vv) * th).astype(int), 0, th - 1), np.clip((uu * tw).astype(int), 0, tw - 1)]
        n = (l0[w, None] * nn[k, 0] + l1[w, None] * nn[k, 1] + l2[w, None] * nn[k, 2])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        sh = 0.55 + 0.45 * np.clip(n @ L, 0, 1) + 0.15 * np.clip(n @ d, 0, 1)
        img[y0:y1 + 1, x0:x1 + 1][w] = np.clip(c * sh[:, None], 0, 255)
    im = Image.fromarray(img.astype(np.uint8)); ImageDraw.Draw(im).text((6, 6), name, fill=(255, 255, 255))
    tiles.append(im)
out = Image.new('RGB', (S * 4, S))
for i, im in enumerate(tiles): out.paste(im, (i * S, 0))
out.save(sys.argv[3]); print('PREVIEW', sys.argv[3])
