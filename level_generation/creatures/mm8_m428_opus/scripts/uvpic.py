"""uvpic.py <Head|Body>: the UV layout by part, with texels per metre of every part."""
import sys, colorsys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw; import raster
P = Path(__file__).resolve().parents[1]; w = sys.argv[1]; S = dict(Head=1024, Body=2048)[w]; q = np.load(P / f'work/geo_{w}.npz'); names, base = raster.names(); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; I = Image.new('RGB', (S, S)); D = ImageDraw.Draw(I); T = q['v'][q['f']]
for t, p in zip(uv * S, q['part']): D.polygon([tuple(x) for x in t], fill=tuple(int(255 * c) for c in colorsys.hsv_to_rgb((p * .381966) % 1, .6, .9)), outline=(0, 0, 0))
A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); u = uv * S; B = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1]))
print(w, 'filled', round(B.sum() / 2 / S / S, 3), {str(b): int(np.sqrt(B[k].sum() / A[k].sum())) for b in np.unique(base[q['part']]) if (k := base[q['part']] == b).any()}, 'tiny triangles', int((B < .2).sum())); I.save(P / f'review/uv_{w}.png')
