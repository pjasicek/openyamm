#!/usr/bin/env python3
"""zoom.py <out.png> <level> <pose> <y0> <y1> <az,az,...> <glb> [<glb> ...] : close software pictures of one height band (back faces culled as in the game; a hole shows the sky colour). One row per file."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
H = Path(__file__).resolve().parent; src = (H / 'quick.py').read_text(); cut = src.index('names = []'); out, L, name, y0, y1, azs, *files = sys.argv[1:]; L = int(L); y0, y1 = float(y0), float(y1)
sys.argv = ['quick.py', files[0]]; __file__ = str(H / 'quick.py'); exec(src[:cut], globals()); SS = 2; PXH = 520; S = PXH * SS / (y1 - y0); rows = []
for f in files:
    d, B = load(f); M = next(m for m in d['meshes'] if (m['name'].endswith(f'_LOD{L}') if L else m is d['meshes'][0])); mats = {p['material']: tex(d, B, p['material']) for p in M['primitives']}; Q = posed(d, B, M, pose(d, B, *T[name])); off = np.cumsum([0] + [len(q[0]) for q in Q]); X, N, U = (np.concatenate([q[i] for q in Q]) for i in range(3)); C = (mats, np.concatenate([np.full(len(q[3]), q[4]) for q in Q])); F = np.concatenate([q[3] + o for q, o in zip(Q, off)]); r = []
    k = (X[F][:, :, 1].max(1) > y0 - .1) & (X[F][:, :, 1].min(1) < y1 + .1); C = (mats, C[1][k]); F = F[k]; band = X[(X[:, 1] > y0) & (X[:, 1] < y1)]; cen = np.array([(band[:, 0].min() + band[:, 0].max()) / 2, (y0 + y1) / 2, (band[:, 2].min() + band[:, 2].max()) / 2]) if f == files[0] else cen
    for az in azs.split(','): im = draw(X, N, U, C, F, np.zeros(len(F), int), float(az), 4, PXH * SS, cen)[0]; r.append(im.reshape(PXH, SS, PXH, SS, 3).mean((1, 3)))
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows).clip(0, 255).astype('u1')).save(out); print(out, np.vstack(rows).shape)
