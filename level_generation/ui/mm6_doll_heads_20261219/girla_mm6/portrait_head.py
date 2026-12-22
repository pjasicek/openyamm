"""Put the original portrait (frame 01) itself onto the doll's body layer, as MM6 does: no repainting.

usage: python girla_mm6/portrait_head.py <body layer.png> <portrait frame.png> <out.png> [--scale F] [--drop N]
       [--over <outline layer>] [--mask-out <png>] [--face-only] [--shift-x N]
       [--portrait-eyes X,Y] [--chin Y] [--band y0,y1] [--doll-eyes X,Y]
Defaults are girla's: portrait eyes 58.7,73.7, chin row 148, headband rows 37-50, doll eye middle of head_in.py.
--over: lay the portrait over the body without trimming the body (its hair ends were painted already), the alpha only
limited by the outline layer's; --face-only takes only the portrait's face skin (with eyes, brows, mouth) and its
headband, so the body layer's own hair and earrings stay; --mask-out writes the portrait's coverage (0-255) in layer pixels.
The portrait is scaled by F (layer pixels per portrait pixel) about its eye middle, which lands on the doll's eye
middle moved down by N layer pixels. Its own alpha (the oval) is the new head; the doll's old hair beside it and
above the neck goes (the outline only shrinks). Below the chin the portrait fades into the doll's neck.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

body_path, portrait_path, out = sys.argv[1:4]
scale = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 0.5
drop = float(sys.argv[sys.argv.index('--drop') + 1]) if '--drop' in sys.argv else 3.0
pair = lambda name, default: tuple(float(v) for v in sys.argv[sys.argv.index(name) + 1].split(',')) \
    if name in sys.argv else default
PORTRAIT_EYES = pair('--portrait-eyes', (58.7, 73.7))
DOLL_EYES = pair('--doll-eyes', (13.33 + 442 / 9, 467 / 9))  # head_in.py's measured eye middle of girla's body layer
PORTRAIT_CHIN = float(sys.argv[sys.argv.index('--chin') + 1]) if '--chin' in sys.argv else 148.0
BAND = tuple(int(v) for v in pair('--band', (37, 50)))
body = np.asarray(Image.open(body_path).convert('RGBA')).astype(float)
portrait = Image.open(portrait_path).convert('RGBA')
h, w = body.shape[:2]
# premultiplied so the oval's soft rim carries no dark fringe
big = np.asarray(portrait).astype(float)
yy, xx = np.mgrid[0:h, 0:w].astype(float)
shift_x = float(sys.argv[sys.argv.index('--shift-x') + 1]) if '--shift-x' in sys.argv else 0.0
ex, ey = DOLL_EYES[0] + shift_x, DOLL_EYES[1] + drop
sx = PORTRAIT_EYES[0] + (xx - ex) / scale
sy = PORTRAIT_EYES[1] + (yy - ey) / scale
# area-correct downscale: sample a supersampled copy
K = 4
if '--face-only' in sys.argv:
    q = np.asarray(portrait).astype(float)
    qr, qg, qb = q[..., 0], q[..., 1], q[..., 2]
    face = (qr - qb > 30) & (qr > 110) & (qg > 0.5 * qr) & (q[..., 3] > 128)
    lab, n = ndimage.label(face)
    face = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    face = ndimage.binary_fill_holes(ndimage.binary_closing(face, iterations=3))
    face = ndimage.binary_opening(face, iterations=2)
    band = np.zeros_like(face)
    band[BAND[0]:BAND[1], 14:104] = True
    face = face | (band & (q[..., 3] > 128))
    keep_p = ndimage.gaussian_filter(face.astype(float), 1.2)
    q[..., 3] = q[..., 3] * keep_p
    portrait = Image.fromarray(q.clip(0, 255).astype(np.uint8), 'RGBA')
sup = np.asarray(portrait.resize((portrait.width * K, portrait.height * K), Image.LANCZOS)).astype(float)
pm = sup[..., :3] * sup[..., 3:4] / 255
smooth = lambda a: ndimage.gaussian_filter(a, 0.5 * K / scale / 2)
alpha = ndimage.map_coordinates(smooth(sup[..., 3]), [sy * K, sx * K], order=1, mode='constant')
colour = np.dstack([ndimage.map_coordinates(smooth(pm[..., c]), [sy * K, sx * K], order=1, mode='constant')
                    for c in range(3)])
a = alpha / 255
colour = colour / np.maximum(a[..., None], 1e-3)
chin = ey + (PORTRAIT_CHIN - PORTRAIT_EYES[1]) * scale  # the portrait's chin row in the layer
rows = np.arange(h)[:, None]
# below the chin the portrait's neck fades into the doll's neck over 8 rows
keep = a * np.clip((chin + 6 - rows) / 8, 0, 1)
r, g, b = body[..., 0], body[..., 1], body[..., 2]
# skin of the doll's neck takes the portrait's skin colour at the chin
skin = lambda q: (q[..., 0] - q[..., 2] > 30) & (q[..., 0] > 120) & (q[..., 1] > 0.55 * q[..., 0])
band_p = (np.abs(rows - (chin - 2)) < 3) & (a > 0.95) & skin(colour)
band_d = (np.abs(rows - (chin + 6)) < 4) & (body[..., 3] > 250) & skin(body)
if band_p.sum() > 10 and band_d.sum() > 10:
    gain = np.clip(np.median(colour[band_p], 0) / np.median(body[band_d][:, :3], 0), 0.92, 1.08)
else:
    gain = np.ones(3)  # no skin found in one of the bands: leave the neck as it is
print('neck gain', gain.round(3), 'chin row %.1f' % chin)
fade = np.clip((chin + 30 - rows) / 30, 0, 1)
neck = skin(body) & (rows > chin - 10) & (rows < chin + 30)
body[..., :3] = np.where(neck[..., None], body[..., :3] * (1 + (gain - 1) * fade[..., None]), body[..., :3])
result = body.copy()
result[..., :3] = body[..., :3] * (1 - keep[..., None]) + colour * keep[..., None]
# the head rows: only the portrait's oval stays; beside the neck the old long hair goes
head_rows = rows < chin
gold = (g > 0.62 * r) & (b < 0.62 * r) & (r > 80) & (g - b > 30) & ~skin(body)
old_hair = (rows >= chin) & (rows < chin + 40) & gold
old_hair = ndimage.binary_opening(old_hair, iterations=1)
new_alpha = np.where(head_rows, np.minimum(body[..., 3], np.maximum(a, 0) * 255 + (body[..., 3] > 0) * 0), body[..., 3])
new_alpha = np.where(head_rows, np.maximum(new_alpha, np.where(skin(body) & (rows > chin - 12), body[..., 3], 0)), new_alpha)
new_alpha = np.where(old_hair, 0, new_alpha)
result[..., 3] = np.minimum(new_alpha, body[..., 3])
if '--over' in sys.argv:
    outline = np.asarray(Image.open(sys.argv[sys.argv.index('--over') + 1]).convert('RGBA')).astype(float)[..., 3]
    result[..., 3] = np.minimum(np.maximum(body[..., 3], keep * 255), outline)
if '--face-only' in sys.argv:
    # the portrait face sits inside the doll's own head; Qwen's grey backdrop left between hair strands and earrings
    # around the head goes transparent
    grey = (np.abs(body[..., :3] - 128).max(-1) < 14) & (rows < chin + 40) & (keep < 0.5)
    grey = ndimage.binary_dilation(grey, iterations=1) & (np.abs(body[..., :3] - 128).max(-1) < 30)
    cut = np.where(grey, 0, body[..., 3])
    if '--over' in sys.argv:
        cut = np.minimum(cut, outline)
    result[..., 3] = cut
if '--mask-out' in sys.argv:
    Image.fromarray((keep * 255).clip(0, 255).astype(np.uint8)).save(sys.argv[sys.argv.index('--mask-out') + 1])
Image.fromarray(result.clip(0, 255).astype(np.uint8), 'RGBA').save(out)
