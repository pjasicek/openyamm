"""head_edge.py: outline and facets of the head, detailed / before (work/before_spots) / now, in the views where the outline was jagged -> work/head/edge.png; prints how far (mm) the outline of the thin head runs from the detailed one"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; H = P / 'work/head'; ZOOM = 'nose' in sys.argv; N = 560; S = .055 if ZOOM else .10; C = np.array([0, -.16, 1.468] if ZOOM else [0, -.135, 1.482]); VIEWS = ((40, 5), (-40, 5), (90, 0), (-60, 0), (60, 0), (0, 0))
def view(v, f, az, el):
    e, y = np.radians(el), np.radians(az); d = np.array([np.sin(y) * np.cos(e), -np.cos(y) * np.cos(e), np.sin(e)]); r = np.array([np.cos(y), np.sin(y), 0]); u = np.cross(d, r); q = np.c_[(v - C) @ r / S * N + N / 2, N / 2 - (v - C) @ u / S * N, (v - C) @ d]; t = q[f]; ar = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]; im = np.full((N, N, 3), (150., 160, 190)); zb = np.full((N, N), -9.); s = r * .6 + u * .7 + d * .4
    for i in np.flatnonzero(ar < -1e-9):
        T = t[i]; lo = np.maximum(np.floor(T[:, :2].min(0)).astype(int), 0); hi = np.minimum(np.ceil(T[:, :2].max(0)).astype(int) + 1, N)
        if (hi <= lo).any(): continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); w1 = ((gx - T[0, 0]) * (T[2, 1] - T[0, 1]) - (gy - T[0, 1]) * (T[2, 0] - T[0, 0])) / ar[i]; w2 = ((T[1, 0] - T[0, 0]) * (gy - T[0, 1]) - (T[1, 1] - T[0, 1]) * (gx - T[0, 0])) / ar[i]; de = T[0, 2] * (1 - w1 - w2) + T[1, 2] * w1 + T[2, 2] * w2; b = zb[lo[1]:hi[1], lo[0]:hi[0]]; ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (de > b); b[ok] = de[ok]; im[lo[1]:hi[1], lo[0]:hi[0]][ok] = np.array([215, 205, 185]) * (.35 + .65 * max(n[i] @ s, 0))
    return im, zb
rows, Z = [], []
for f in (H / 'v_high.npz', P / 'work/before_spots/v_low.npz', H / 'v_low.npz'): z = np.load(f); r = [view(z['v'], z['f'], *a) for a in VIEWS]; rows.append(np.concatenate([x[0] for x in r], 1)); Z.append([x[1] for x in r])
Image.fromarray(np.concatenate(rows, 0).astype('u1')).save(H / 'edge.png')
def edge(z): b = z < -8; return ((ndimage.grey_dilation(z, 3) - z) > .004) | (b != ndimage.binary_erosion(b))      # a step in depth of over 4 mm: outline against sky or against bone further back
for i, a in enumerate(VIEWS):
    e = [edge(x[i]) for x in Z]; w = slice(int(N * .05), int(N * .72)); d = [np.percentile(np.minimum(ndimage.distance_transform_edt(~e[k])[w][e[0][w]], 40), [80, 95, 99]) * S / N * 1000 for k in (1, 2)]; print(a, 'outline off by, 80/95/99 %, before', d[0].round(2), 'now', d[1].round(2))
