"""swordview.py <sword.glb> <out.png>: every level of the sword from the front, the side and the guard close up, shaded, back faces red, beside the outline difference against LOD0 (pixels)"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb
g = Glb(sys.argv[1]); rows = []; ref = {}
def draw(V, F, N, box, S):
    x0, y0, x1, y1 = box; k = S / (y1 - y0); w = int((x1 - x0) * k); z = np.full((S, w), -9.); im = np.full((S, w, 3), 38, 'u1'); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    o_ = np.argsort(fn[:, 2] <= 0, kind='stable'); front = None      # front faces first; a back face shows (red) only where no front face is
    for f, n in zip(F[o_], fn[o_]):
        if n[2] <= 0 and front is None: front = z > -9
        q = V[f]; p = np.c_[(q[:, 0] - x0) * k, (y1 - q[:, 1]) * k]; a, b = np.maximum(np.floor(p.min(0)).astype(int), 0), np.minimum(np.ceil(p.max(0)).astype(int) + 1, (w, S)); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-9 or (b <= a).any(): continue
        X, Y = np.meshgrid(np.arange(a[0], b[0]) + .5, np.arange(a[1], b[1]) + .5); u = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (Y - p[0, 1]) * (p[2, 0] - p[0, 0])) / d; v = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (p[1, 1] - p[0, 1]) * (X - p[0, 0])) / d; m = (u >= 0) & (v >= 0) & (u + v <= 1); Z = q[0, 2] + u * (q[1, 2] - q[0, 2]) + v * (q[2, 2] - q[0, 2]); s = z[a[1]:b[1], a[0]:b[0]]; m &= Z > s; m &= True if front is None else ~front[a[1]:b[1], a[0]:b[0]]; s[m] = Z[m]
        nn = N[f[0]] * (1 - u - v)[..., None] + N[f[1]] * u[..., None] + N[f[2]] * v[..., None]; nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9; c = 60 + 180 * np.clip(nn @ [.4, .5, .77], 0, 1); im[a[1]:b[1], a[0]:b[0]][m] = np.stack([c, c, c], -1)[m] if n[2] > 0 else [200, 30, 30]
    return im, z > -9
for l, m in enumerate(g.d['meshes']):
    p = m['primitives'][0]; X = g.acc(p['attributes']['POSITION']).astype(float); N = g.acc(p['attributes']['NORMAL']).astype(float); F = g.acc(p['indices']).reshape(-1, 3).astype(int); t = []; e = []
    for i, (R, box, S) in enumerate((([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-.1, -.1, .1, .8), 900), ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], (-.05, -.1, .05, .8), 900), ([[1, 0, 0], [0, 0, 1], [0, -1, 0]], (-.1, -.1, .1, .14), 900), ([[.6, .8, 0], [0, 0, 1], [.8, -.6, 0]], (-.1, -.1, .1, .14), 900))):
        R = np.array(R, float); im, o = draw(X @ R.T, F, N @ R.T, box, S); ref.setdefault(i, o); e.append('%.1f' % (100 * (o & ref[i]).sum() / (o | ref[i]).sum())); t += [im, np.full((S, 6, 3), 90, 'u1')]
    r = Image.fromarray(np.hstack(t)); ImageDraw.Draw(r).text((4, 4), f'LOD{l} {len(F)}  outline IoU {e}', fill='yellow'); rows.append(r); print(l, len(F), e)
s = Image.new('RGB', (rows[0].width * 2, 1800)); [s.paste(r, ((i % 2) * r.width, i // 2 * 900)) for i, r in enumerate(rows)]; s.save(sys.argv[2])
