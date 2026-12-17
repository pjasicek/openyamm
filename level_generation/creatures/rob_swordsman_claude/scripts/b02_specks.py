"""Tier B 02_back (orchestrator, 2026-12-11): stray magenta specks on the white half's armhole edge and the right
pauldron. Magenta pixels (hue 290-350, saturation >= 0.3) inside the box right of the tabard midline at shoulder
height take the colour of the nearest non-magenta opaque pixel (nearest-texel fill). Writes
requests/masters_b_src/02_back.png (the other four copied unchanged) and review/plan/b02_specks.png (before | after).
Usage (project folder): b02_specks.py"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / 'references_hd' / 'tier_b'
OUT = HERE / 'requests' / 'masters_b_src'
OUT.mkdir(parents=True, exist_ok=True)
for name in ('00_three_quarter', '01_front', '03_left', '04_right'):
    shutil.copy(SRC / f'{name}.png', OUT / f'{name}.png')
im = np.asarray(Image.open(SRC / '02_back.png').convert('RGBA')).copy()
hsv = np.asarray(Image.fromarray(im[..., :3]).convert('HSV'), np.float64)
hue, sat = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255
mag = (hue >= 290) & (hue <= 350) & (sat >= 0.3) & (im[..., 3] > 0)
box = np.zeros(mag.shape, bool)
box[380:640, 515:720] = True                  # right of the midline (x 512), shoulders and armholes
bad = ndimage.binary_dilation(mag & box, iterations=1) & box & (im[..., 3] > 0)
good = (im[..., 3] > 200) & ~mag
_, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
out = im.copy()
out[bad, :3] = im[iy[bad], ix[bad], :3]
Image.fromarray(out).save(OUT / '02_back.png')
crop = (slice(380, 700), slice(340, 720))
pair = np.concatenate([im[crop], out[crop]], 1)
bg = Image.new('RGBA', (pair.shape[1], pair.shape[0]), (60, 60, 60, 255))
bg.alpha_composite(Image.fromarray(pair))
bg.convert('RGB').resize((pair.shape[1] * 2, pair.shape[0] * 2)).save(HERE / 'review' / 'plan' / 'b02_specks.png')
print('SPECKS fixed', int(bad.sum()), 'pixels')
