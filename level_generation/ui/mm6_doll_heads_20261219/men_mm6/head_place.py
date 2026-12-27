"""Where the portrait goes on each man's head: the scale and shift that make its head fit MMerge's head outline best.

usage: python men_mm6/head_place.py [letters]   -> work/men_mm6/head_place.json {m: [scale factor, dx, dy]}
Laid on MMerge's eyes (head_in.py), the portrait stuck out of the outline on one side and left a gap on the other
(maleb, maleh: the cheek cut by the outline; malec, maleg: Qwen's hair beside the portrait): MMerge's heads are a
little turned, the portraits frontal. Search: scale factor 0.85-1.1 of the eye-distance scale (head_in's --scale),
shift up to 36 px; score = portrait pixels inside the head outline - 3 x those outside - 0.5 x outline pixels left
empty, over the head down to the chin (face_rigid.json's ellipse bottom).
"""
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

letters = sys.argv[1] if len(sys.argv) > 1 else 'abcdefgh'
eyes = json.load(open('men_mm6/eyes.json'))
face = json.load(open('work/men_mm6/face_rigid.json'))
path = 'work/men_mm6/head_place.json'
try:
    out = json.load(open(path))
except FileNotFoundError:
    out = {}
for m in letters:
    px0, py0, px1, py1 = eyes[m]['portrait']
    dx0, dy0, dx1, dy1 = eyes[m]['doll']
    s0 = np.hypot(dx1 - dx0, dy1 - dy0) / np.hypot(px1 - px0, py1 - py0)
    pm = ((px0 + px1) / 2, (py0 + py1) / 2)
    dm = ((dx0 + dx1) / 2, (dy0 + dy1) / 2)
    por = np.asarray(Image.open(f'../../../assets_dev/engine/icons_x2/male{m}01.png').convert('RGBA'))[..., 3] > 128
    mask = np.asarray(Image.open(f'work/men_mm6/male{m}/poses/maskP_A.png').convert('L')) > 127
    cx, cy, rx, ry = face[m]
    chin = cy + ry
    head = mask.copy()
    head[chin:] = False
    best = None
    for k in np.arange(0.85, 1.101, 0.025):
        s = s0 * 0.95 * k
        # the portrait's pixel (u, v) lands on (dm + (u - pm) * s) + shift
        for sx in range(-36, 37, 3):
            for sy in range(-36, 37, 3):
                yy, xx = np.mgrid[0:chin, max(cx - 260, 0):cx + 260]
                u = (xx - dm[0] - sx) / s + pm[0]
                v = (yy - dm[1] - sy) / s + pm[1]
                ok = (u >= 0) & (v >= 0) & (u < por.shape[1] - 1) & (v < por.shape[0] - 1)
                laid = np.zeros(u.shape, bool)
                laid[ok] = por[v[ok].astype(int), u[ok].astype(int)]
                h = head[0:chin, max(cx - 260, 0):cx + 260]
                score = (laid & h).sum() - 3 * (laid & ~h).sum() - 0.5 * (h & ~laid).sum()
                if best is None or score > best[0]:
                    best = (score, round(0.95 * k, 4), sx, sy)
    out[m] = list(best[1:])
    print(m, 'scale factor', best[1], 'shift', best[2], best[3])
json.dump(out, open(path, 'w'))
