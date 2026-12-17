#!/usr/bin/env python3
"""Audit lane F3 (2026-12-12), audit row 3: the armpit crease's dark paint, which the attack and the walk stretch onto
the outer upper foreleg as a dark blotch, is lifted to the fur tone around it. Fur detail is kept.

Faces on the upper foreleg / scapula (UpperArm_<s> + Scapula_<s> weight >= `WMIN`) whose paint is dark at low
frequency (Gaussian `SIG` px luminance below `DARK` at the UV centroid) are the crease, plus `GROW` rings of mesh
neighbours. Over their UV triangles (feathered by `FEATHER` px), each texel is scaled by clip(target / low, 1, `GMAX`).
The target is `TFRAC` x the median low-frequency luminance of all the side's upper-arm faces. Both sides are lifted;
only the right was reported, but the left crease is the same paint. The nearest-texel gutter re-fill comes last.

    bear_paint_f3.py <mesh npz (f3_dump_mesh.py)> <basecolor in> <basecolor out>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

CS = Path(__file__).resolve().parents[2] / 'claude_shared'
sys.path.insert(0, str(CS))
from gutter_fill import coverage, pad  # noqa: E402

WMIN, SIG, DARK, GROW, FEATHER, TFRAC, GMAX = 0.3, 24, 45.0, 0, 6, 0.85, 2.2
npz, src, dst = sys.argv[1:4]
d = np.load(npz, allow_pickle=True)
W, bones = d['W'], list(d['bones'])
loops, start, total, uv = d['loops'], d['start'], d['total'], d['uv_UVMap']
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
S = im.shape[0]
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
low = gaussian_filter(lum, SIG)
v2f = {}
for f in range(len(start)):
    for v in loops[start[f]:start[f] + total[f]]: v2f.setdefault(int(v), []).append(f)


def poly(f):
    return [(u * S, (1 - v) * S) for u, v in uv[start[f]:start[f] + total[f]]]


gain = np.ones((S, S), np.float32)
for s in 'LR':
    wv = W[:, [bones.index(f'UpperArm_{s}'), bones.index(f'Scapula_{s}')]].sum(1)
    arm = [f for f in range(len(start)) if wv[loops[start[f]:start[f] + total[f]]].mean() >= WMIN]
    am = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(am)
    for f in arm: dr.polygon(poly(f), fill=255)
    target = TFRAC * float(np.median(low[np.asarray(am) > 0]))
    sel = set()
    for f in arm:
        c = uv[start[f]:start[f] + total[f]].mean(0)
        x, y = min(S - 1, max(0, int(c[0] * S))), min(S - 1, max(0, int((1 - c[1]) * S)))
        if low[y, x] < DARK: sel.add(f)
    for _ in range(GROW):
        sel |= {g for f in list(sel) for v in loops[start[f]:start[f] + total[f]] for g in v2f[int(v)]}
    mk = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(mk)
    for f in sel: dr.polygon(poly(f), fill=255)
    m = gaussian_filter((np.asarray(mk) > 0).astype(np.float32), FEATHER)
    g = np.clip(target / np.maximum(low, 1.0), 1.0, GMAX)
    gain = np.maximum(gain, 1.0 + (g - 1.0) * m)
    print('LIFT', s, 'faces', len(sel), 'target lum %.1f' % target, 'texels lifted >5%%: %d' % int(((g - 1) * m > 0.05).sum()))
out = np.clip(im * gain[..., None], 0, 255)
tri = []
for f in range(len(start)):
    q = uv[start[f]:start[f] + total[f]]
    for k in range(1, len(q) - 1): tri.append([q[0], q[k], q[k + 1]])
tri = np.array(tri, np.float64); tri[..., 1] = 1 - tri[..., 1]
out = pad(out.astype(np.uint8), coverage(tri, S, S))
Image.fromarray(out).save(dst)
print('WROTE', dst)
