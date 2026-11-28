#!/usr/bin/env python3
"""Clay contact sheet of every clip of a GLB without Blender (claude_shared/floor/glb_pose.py + a numpy rasteriser),
plus the lowest point per clip (world units at scale 100).
    clip_sheet.py <glb> <out.png> [view front|tq|side] [frames per clip] [px per metre]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared' / 'floor'))
import glb_pose

path, outp = sys.argv[1], sys.argv[2]
view = sys.argv[3] if len(sys.argv) > 3 else 'tq'
per = int(sys.argv[4]) if len(sys.argv) > 4 else 5
ppm = float(sys.argv[5]) if len(sys.argv) > 5 else 30
model = glb_pose.Model(glb_pose.Glb(Path(path)))
import os
clips = [a['name'] for a in model.glb.json['animations']]
if os.environ.get('CLIPS'):
    clips = [c for c in os.environ['CLIPS'].split(',') if c in clips]


def to_zup(p):              # glTF (x, y up, z) -> (x, -z, y)
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)


def project(co):
    if view == 'front':
        return co[:, 0], co[:, 2], co[:, 1]
    if view == 'side':
        return -co[:, 1], co[:, 2], -co[:, 0]
    a = np.radians(35)       # three-quarter from the front-right, slightly above
    x = co[:, 0] * np.cos(a) + co[:, 1] * np.sin(a)
    d = -co[:, 0] * np.sin(a) + co[:, 1] * np.cos(a)
    e = np.radians(12)
    y = co[:, 2] * np.cos(e) + d * np.sin(e)
    dep = d * np.cos(e) - co[:, 2] * np.sin(e)
    return x, y, dep


def render(posed, box, size):
    W, H = size
    u0, v1 = box
    zb = np.full((H, W), np.inf)
    sh = np.zeros((H, W))
    L = np.array([0.4, -0.7, 0.6]) / np.linalg.norm([0.4, -0.7, 0.6])
    for pts, tri in posed:
        co = to_zup(pts)
        u, v, dep = project(co)
        X, Y = (u - u0) * ppm, (v1 - v) * ppm
        p = co[tri]
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        area = np.linalg.norm(n, axis=1)
        keep = area > 1e-8
        n = n / np.maximum(area[:, None], 1e-12)
        shade = np.clip(n @ L, 0, 1) * 0.75 + 0.25
        for t in np.nonzero(keep)[0]:
            a, b, c = tri[t]
            xs = np.array([X[a], X[b], X[c]]); ys = np.array([Y[a], Y[b], Y[c]]); ds = np.array([dep[a], dep[b], dep[c]])
            x0, x1 = int(max(0, xs.min())), int(min(W - 1, xs.max()) + 1)
            y0, y1 = int(max(0, ys.min())), int(min(H - 1, ys.max()) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9:
                continue
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            w2 = 1 - w0 - w1
            m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * ds[0] + w1 * ds[1] + w2 * ds[2]
            sub = zb[y0:y1, x0:x1]; ss = sh[y0:y1, x0:x1]
            upd = m & (z < sub)
            sub[upd] = z[upd]; ss[upd] = shade[t]
    img = np.full((H, W, 3), 45, np.uint8)
    hit = np.isfinite(zb)
    img[hit] = (sh[hit, None] * np.array([235, 222, 210])).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    fy = (v1 - 0) * ppm
    d.line([(0, fy), (W, fy)], fill=(90, 160, 90))
    return im


# Frame bounds from the rest pose of the first clip.
posed0 = model.skinned_positions(model.world(model.sample(clips[0], 0.0)))
allp = np.concatenate([to_zup(p) for p, _ in posed0])
u, v, _ = project(allp)
pad = 1.2
u0, u1, v0, v1 = u.min() - pad, u.max() + pad, min(v.min(), 0) - 0.4, v.max() + pad
size = (int((u1 - u0) * ppm), int((v1 - v0) * ppm))
rows = []
for clip in clips:
    times = model.clip_times(clip)
    T = times[-1]
    ims = []
    low = min(model.lowest(clip, t) for t in times)
    for k in range(per):
        t = T * k / max(per - 1, 1)
        posed = model.skinned_positions(model.world(model.sample(clip, t)))
        im = render(posed, (u0, v1), size)
        ImageDraw.Draw(im).text((4, 4), f'{clip} {t:.2f}s', fill=(255, 255, 0))
        ims.append(im)
    print(f'{clip:10s} {T:5.2f} s lowest {low * 100:7.1f} units', flush=True)
    row = Image.new('RGB', (size[0] * per, size[1]))
    for k, im in enumerate(ims):
        row.paste(im, (k * size[0], 0))
    rows.append(row)
sheet = Image.new('RGB', (size[0] * per, size[1] * len(rows)))
for i, r in enumerate(rows):
    sheet.paste(r, (0, i * size[1]))
sheet.save(outp)
print('sheet', outp, sheet.size)
