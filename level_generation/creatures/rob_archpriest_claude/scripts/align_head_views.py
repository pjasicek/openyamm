"""Register the clean head masters to the front by landmark rows, for the head-only Meshy upload.

Each view is remapped vertically: output row y (front coordinates) samples source row interp(y, front rows, view rows).
Above the eye line and below the jaw the map is a plain shift (scale 1), between the landmarks piecewise linear, so
the profiles' face below the eyes is stretched to the front's proportions. Columns are untouched.
Writes references_hd/head/meshy/<view>.png and a side-by-side check sheet.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

project = sys.argv[1]
marks = json.load(open(os.path.join(project, 'scripts', 'head_landmarks.json')))
src_dir = os.path.join(project, 'references_hd', 'head', 'clean')
out_dir = os.path.join(project, 'references_hd', 'head', 'meshy')
os.makedirs(out_dir, exist_ok=True)

front = marks['views']['01_front']['rows']
order = np.argsort(front)
f_rows = np.array(front, dtype=float)[order]

sheet = []
for view in ('01_front', '03_left', '02_back', '04_right'):
    img = np.asarray(Image.open(os.path.join(src_dir, view + '.png')).convert('RGBA')).astype(np.float32)
    h, w = img.shape[:2]
    v_rows = np.array(marks['views'][view]['rows'], dtype=float)[order]
    ys = np.arange(h, dtype=float)
    src = np.interp(ys, f_rows, v_rows)
    above = ys < f_rows[0]
    below = ys > f_rows[-1]
    src[above] = ys[above] - f_rows[0] + v_rows[0]
    src[below] = ys[below] - f_rows[-1] + v_rows[-1]
    y0 = np.clip(np.floor(src).astype(int), 0, h - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    t = np.clip(src - np.floor(src), 0, 1)[:, None, None]
    # premultiplied interpolation so transparent RGB does not bleed into the edge
    pm = img.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    out = pm[y0] * (1 - t) + pm[y1] * t
    a = out[..., 3:4]
    rgb = np.where(a > 0, out[..., :3] * 255.0 / np.maximum(a, 1e-3), 0)
    alpha = np.where(a[..., 0] < 16, 0, np.where(a[..., 0] >= 240, 255, a[..., 0]))
    rgb[alpha == 0] = 0
    res = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
    Image.fromarray(res, 'RGBA').save(os.path.join(out_dir, view + '.png'))
    shown = Image.fromarray(res, 'RGBA')
    bg = Image.new('RGBA', shown.size, (90, 90, 90, 255))
    bg.alpha_composite(shown)
    d = ImageDraw.Draw(bg)
    for r in front:
        d.line([(0, r), (w, r)], fill=(0, 255, 255, 255), width=2)
    sheet.append(bg.convert('RGB').resize((w // 2, h // 2)))
    print('ALIGNED', view, 'max shift %.1f px' % float(np.max(np.abs(src - ys))))

canvas = Image.new('RGB', (sum(s.width for s in sheet), sheet[0].height))
x = 0
for s in sheet:
    canvas.paste(s, (x, 0))
    x += s.width
canvas.save(os.path.join(project, 'review', 'head', 'meshy_upload_aligned.png'))
