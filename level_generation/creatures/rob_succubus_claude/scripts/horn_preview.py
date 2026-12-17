#!/usr/bin/env python3
"""Horn placement check: the witch's head region (rob_witch_claude/work/head_tris.npz, grey) and the horns
(horn_mesh.py, red, flat-shaded) drawn over the Succubus masters 01 (front) and 04 (side) at the masters' own scales
(front 589 px/m about column 511.5, feet row 1316; side 636 px/m vertically, depth 700 px/m about the hair's back at
px 444), plus a clay three-quarter view. Writes review/horn_preview.png. Args: none"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from horn_mesh import horn_tube

D = np.load(HERE.parent / 'rob_witch_claude' / 'work' / 'head_tris.npz')
P = D['p']; keep = (P.mean(1)[:, 2] > 1.5) & (D['part'] != 10)
tris = [P[keep]]; col = [np.full(keep.sum(), 0)]
for side in ('right', 'left'):
    V, F, _, _ = horn_tube(side); tris.append(V[F]); col.append(np.full(len(F), 1))
T = np.concatenate(tris); K = np.concatenate(col)


def draw(img, sx, sy, depth, alpha=0.6):
    a = np.asarray(img.convert('RGB')).astype(np.float32).copy(); H, W = a.shape[:2]
    Z = np.full((H, W), -1e9); out = a.copy()
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    for k in np.argsort(depth.mean(1)):
        x, y, z = sx[k], sy[k], depth[k]
        x0, x1 = int(max(x.min(), 0)), int(min(x.max() + 1, W - 1)); y0, y1 = int(max(y.min(), 0)), int(min(y.max() + 1, H - 1))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-12: continue
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        zz = l0 * z[0] + l1 * z[1] + l2 * z[2]; sub = Z[y0:y1 + 1, x0:x1 + 1]; w = m & (zz > sub); sub[w] = zz[w]
        shade = 0.5 + 0.5 * abs(n[k] @ np.array([0.3, -0.6, 0.7]))
        c = np.array([230, 40, 40]) * shade if K[k] else np.array([200, 200, 200]) * shade
        o = out[y0:y1 + 1, x0:x1 + 1]
        o[w] = a[y0:y1 + 1, x0:x1 + 1][w] * (1 - alpha) + c * alpha if K[k] else a[y0:y1 + 1, x0:x1 + 1][w] * 0.85 + c * 0.15
    return Image.fromarray(out.astype(np.uint8))


REF = HERE / 'references_hd'
f = Image.open(REF / '01_front.png').convert('RGBA'); bg = Image.new('RGBA', f.size, (128, 128, 128, 255)); bg.alpha_composite(f)
A = draw(bg, 511.5 + T[..., 0] * 589, 1316 - T[..., 2] * 589, -T[..., 1]).crop((330, 20, 700, 330))
s = Image.open(REF / '04_right.png').convert('RGBA'); bg = Image.new('RGBA', s.size, (128, 128, 128, 255)); bg.alpha_composite(s)
B = draw(bg, 444 - (T[..., 1] - 0.177) * 700, 1382 - T[..., 2] * 636, T[..., 0]).crop((320, 20, 690, 330))
q = Image.open(REF / '00_three_quarter.png').convert('RGBA'); bg = Image.new('RGBA', q.size, (128, 128, 128, 255)); bg.alpha_composite(q)
th = np.radians(17)
u = T[..., 0] * np.cos(th) + T[..., 1] * np.sin(th)
C = draw(bg, 505 + u * 600, 1345 - T[..., 2] * 600, -(T[..., 1] * np.cos(th) - T[..., 0] * np.sin(th))).crop((320, 20, 690, 330))
o = Image.new('RGB', (1110, 310)); o.paste(A, (0, 0)); o.paste(B, (370, 0)); o.paste(C, (740, 0))
o.save(HERE / 'review' / 'horn_preview.png'); print('PREVIEW', HERE / 'review' / 'horn_preview.png')
