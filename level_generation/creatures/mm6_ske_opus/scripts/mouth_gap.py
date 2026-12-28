"""mouth_gap.py [out.png] [body.npz]: where the background shows through the mouth. Flat picture of the head alone, back faces left out as in the game: bone grey, teeth yellow, dark of the mouth blue, background magenta. Rows: jaw at rest, wide open (23.6 degrees, Hit)."""
import sys, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; out = sys.argv[1] if len(sys.argv) > 1 else str(P / 'work/head/gap.png'); z = np.load(sys.argv[2] if len(sys.argv) > 2 else P / 'work/head/body.npz'); pn = z['parts'].astype(str); fp = pn[z['part'][z['f'][:, 0]]]; keep = np.array([x.split('.')[0] in ('Teeth', 'Eye', 'Dark', 'Skull', 'Jaw', 'Neck') for x in fp]); f, fp = z['f'][keep], fp[keep]; jw = z['w'][:, list(z['names'].astype(str)).index('Jaw')]; J = np.array([0, -.104, 1.465]); N = 420; S = .11; C = np.array([0, -.11, 1.425])
col = {'Teeth': (230, 200, 60), 'Eye': (255, 60, 40), 'Dark': (40, 60, 200), 'Skull': (170, 165, 155), 'Jaw': (130, 150, 130), 'Neck': (90, 90, 90)}; K = np.array([col[x.split('.')[0]] for x in fp], float); rows = []; VIEWS = ((0, 0), (15, 0), (30, 0), (45, 0), (60, 0), (90, 0), (0, 12), (0, -12), (30, 10), (180, 0))
for deg in (0, 23.6):
    a = np.radians(deg); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); v = z['v'] + ((z['v'] - J) @ R.T + J - z['v']) * jw[:, None]; row = []
    for az, el in VIEWS:
        e, y = np.radians(el), np.radians(az); d = np.array([np.sin(y) * np.cos(e), -np.cos(y) * np.cos(e), np.sin(e)]); r = np.array([np.cos(y), np.sin(y), 0]); u = np.cross(d, r); q = np.c_[(v - C) @ r / S * N + N / 2, N / 2 - (v - C) @ u / S * N, (v - C) @ d]; t = q[f]; ar = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]; im = np.full((N, N, 3), (255., 0, 255)); zb = np.full((N, N), -9.)
        for i in np.flatnonzero(ar < -1e-9):
            T = t[i]; lo = np.maximum(np.floor(T[:, :2].min(0)).astype(int), 0); hi = np.minimum(np.ceil(T[:, :2].max(0)).astype(int) + 1, N)
            if (hi <= lo).any(): continue
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); w1 = ((gx - T[0, 0]) * (T[2, 1] - T[0, 1]) - (gy - T[0, 1]) * (T[2, 0] - T[0, 0])) / ar[i]; w2 = ((T[1, 0] - T[0, 0]) * (gy - T[0, 1]) - (T[1, 1] - T[0, 1]) * (gx - T[0, 0])) / ar[i]; de = T[0, 2] * (1 - w1 - w2) + T[1, 2] * w1 + T[2, 2] * w2; b = zb[lo[1]:hi[1], lo[0]:hi[0]]; ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (de > b); b[ok] = de[ok]; im[lo[1]:hi[1], lo[0]:hi[0]][ok] = K[i] * (.45 + .55 * max(n[i] @ (d * .6 + r * .5 + u * .6), 0))
        row.append(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows, 0); Image.fromarray(np.vstack([A[:, :5 * N], A[:, 5 * N:]]).astype('u1')).save(out); print(out)
