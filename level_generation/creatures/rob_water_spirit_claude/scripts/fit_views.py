"""Fits the cut body's orthographic silhouette to a master view (scale in px per metre, offset, horizontal sign) by the
IoU of the torso band, so pixels of the master map to model coordinates. Writes the fit and an overlay.
Views: 03_left (horizontal axis model z, the creature's left side), 01_front (model x).
Usage: fit_views.py <glb> <master png> <view: side|front> <out json> <overlay png> [band y0 y1 (m)]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

glb, master, view, out_json, overlay = sys.argv[1:6]
y0, y1 = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (0.95, 1.55)
m = gp.Model(gp.Glb(glb))
P = np.concatenate([p['positions'] for p in m.primitives])
T = np.concatenate([p['triangles'] + sum(len(q['positions']) for q in m.primitives[:i])
                    for i, p in enumerate(m.primitives)])
A = np.asarray(Image.open(master).convert('RGBA'))[..., 3] > 16
H, W = A.shape
hax = 2 if view == 'side' else 0


def raster(s, dx, dy, sign, band=None):
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    u = dx + sign * s * P[:, hax]
    v = dy - s * P[:, 1]
    for t in T:
        if band is not None and not ((P[t, 1] > band[0]) & (P[t, 1] < band[1])).any():
            continue
        d.polygon([(u[i], v[i]) for i in t], fill=255)
    return np.asarray(img) > 0


best = None
for sign in (1.0, -1.0):
    for s in np.arange(480, 640, 8):
        # dy from the figure's lowest row (the tail on the floor, model y 0), dx from the band's column centres, then a
        # small search around them
        dy = float(np.nonzero(A.any(1))[0].max()) + s * float(P[:, 1].min())
        sil = raster(s, 0, dy, sign, (y0, y1))
        r0, r1 = int(dy - s * y1), int(dy - s * y0)
        ma = A[max(r0, 0):r1]
        if not sil.any() or not ma.any():
            continue
        cx_m = np.nonzero(ma.any(0))[0].mean()
        cx_s = np.nonzero(sil[max(r0, 0):r1].any(0))[0].mean()
        dx = cx_m - cx_s
        for ddx in range(-24, 25, 6):
            for ddy in range(-24, 25, 6):
                sil = raster(s, dx + ddx, dy + ddy, sign, (y0, y1))[max(r0, 0):r1]
                iou = (sil & ma).sum() / max((sil | ma).sum(), 1)
                if best is None or iou > best[0]:
                    best = (iou, float(s), float(dx + ddx), float(dy + ddy), sign)
iou, s, dx, dy, sign = best
fit = {'view': view, 'scale': s, 'dx': dx, 'dy': dy, 'sign': sign, 'axis': 'z' if hax == 2 else 'x',
       'band_iou': round(float(iou), 4), 'band': [y0, y1],
       'map': 'px = dx + sign*scale*model[axis]; py = dy - scale*model_y'}
json.dump(fit, open(out_json, 'w'), indent=1)
sil = raster(s, dx, dy, sign)
ov = np.zeros((H, W, 3), np.uint8)
ov[A] = (90, 160, 220)
ov[sil] = (230, 120, 60)
ov[A & sil] = (200, 200, 200)
Image.fromarray(ov).save(overlay)
print('FIT', fit)
