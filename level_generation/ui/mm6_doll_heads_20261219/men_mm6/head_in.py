"""Head pass input for a man: the portrait (frame 01, face and hair) laid on the doll's head in the padded pose-A
frame, scaled by the eye distance times --scale and put on the doll's eye middle; then head_box.py's crop, 3x.

usage: python men_mm6/head_in.py <letter> <body frame.png> <out crop.png> [--scale 0.95] [--shift dx,dy]
       [--frame out_frame.png] [--weight out_weight.png]   # where the portrait lies (0-255), for the frame's alpha
The portrait's oval rim is eased in over 6 px so Qwen sees no hard edge. The face is frontal, as on the portrait.
"""
import argparse
import json
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('m'); ap.add_argument('body'); ap.add_argument('out')
ap.add_argument('--scale', type=float, default=0.95)
ap.add_argument('--shift', default='0,0', help='dx,dy in frame px after placing on the eyes (head_place.py)')
ap.add_argument('--frame')
ap.add_argument('--weight')
a = ap.parse_args()
e = json.load(open('men_mm6/eyes.json'))[a.m]
px0, py0, px1, py1 = e['portrait']; dx0, dy0, dx1, dy1 = e['doll']
s = np.hypot(dx1 - dx0, dy1 - dy0) / np.hypot(px1 - px0, py1 - py0) * a.scale
pm = ((px0 + px1) / 2, (py0 + py1) / 2); dm = ((dx0 + dx1) / 2, (dy0 + dy1) / 2)
por = Image.open(f'../../../assets_dev/engine/icons_x2/male{a.m}01.png').convert('RGBA')
big = por.resize((round(por.width * s), round(por.height * s)), Image.LANCZOS)
rgba = np.asarray(big).astype(float)
alpha = rgba[..., 3] / 255
inner = ndimage.binary_erosion(alpha > 0.5, iterations=4)
soft = ndimage.gaussian_filter(inner.astype(float), 3) * (alpha > 0.05)
sx, sy = (int(v) for v in a.shift.split(','))
ox, oy = round(dm[0] - pm[0] * s) + sx, round(dm[1] - pm[1] * s) + sy
body = np.asarray(Image.open(a.body).convert('RGB')).astype(float)
H, W = body.shape[:2]
y0, x0 = max(oy, 0), max(ox, 0)
y1, x1 = min(oy + big.height, H), min(ox + big.width, W)
sub = rgba[y0 - oy:y1 - oy, x0 - ox:x1 - ox, :3]
w = soft[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None]
body[y0:y1, x0:x1] = body[y0:y1, x0:x1] * (1 - w) + sub * w
frame = Image.fromarray(body.clip(0, 255).astype(np.uint8))
if a.weight:
    laid = np.zeros((H, W))
    laid[y0:y1, x0:x1] = w[..., 0] * 255
    Image.fromarray(laid.astype(np.uint8)).save(a.weight)
if a.frame:
    frame.save(a.frame)
tmp = a.out + '.frame.png'
frame.save(tmp)
subprocess.run([sys.executable, 'men_mm6/head_box.py', a.m, tmp, a.out], check=True)
print(f'scale {s:.3f} at {ox},{oy}')
