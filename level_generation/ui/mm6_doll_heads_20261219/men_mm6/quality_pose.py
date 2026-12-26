"""A man's pose painting from Qwen's quality-only repaint of MMerge's own pose, cut to MMerge's outline:
python men_mm6/quality_pose.py <letter> <pose A|C> <qwen painting>

The painting (padded frame, prompts/men_quality_only*.txt on poses/inP_<pose>_soft2.png) keeps MMerge's pose, so
nothing is warped: hands and feet stay as painted. Its alpha is the pose mask minus Qwen's backdrop inside it: near the
outline, pixels whose colour matches the backdrop around them (Qwen paints a lit gradient and a floor shadow there, no
flat grey), grown from the outline inward; in the lowest third floor-coloured pixels grown from outside (the floor
under the shoes), and the grey gaps between the fingers of the hanging hands (men_mm6/gaps.py). Pose A gets the portrait laid on the head
(men_mm6/head_in.py, place from head_place.py); at face height only the portrait shows, below the chin Qwen's neck and
chest take the portrait's neck tone over a soft band. Writes final/qwen_pose<pose>.png (unpadded RGBA, pose C also
as qwen_poseB.png) and final/<pose>_frame.png.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from gaps import finger_gaps, floor_like

ap = argparse.ArgumentParser()
ap.add_argument('m')
ap.add_argument('pose', choices='AC')
ap.add_argument('painting')
ap.add_argument('--band', type=int, default=14, help='how far inside the outline backdrop is looked for (frame px)')
ap.add_argument('--match', type=float, default=16, help='colour distance up to which a pixel is backdrop')
ap.add_argument('--neck', default='feather', choices=('none', 'gain', 'feather', 'both'),
                help='below the chin: fade the portrait out softly (feather), give Qwen\'s skin its tone (gain)')
ap.add_argument('--depth', type=float, default=999, help='how far inside the outline floor is looked for')
ap.add_argument('--chroma', type=float, default=40, help='colour spread up to which a pixel may be floor')
a = ap.parse_args()
W = f'work/men_mm6/male{a.m}'
F = f'{W}/final'
os.makedirs(F, exist_ok=True)
frame = f'{F}/{a.pose}_frame.png'
laid = None
if a.pose == 'A':
    scale, dx, dy = json.load(open('work/men_mm6/head_place.json'))[a.m]
    subprocess.run([sys.executable, 'men_mm6/head_in.py', a.m, a.painting, f'{F}/headQ_in.png', '--frame', frame,
                    '--weight', f'{F}/A_portrait_weight.png', '--scale', str(scale), '--shift', f'{dx},{dy}'],
                   check=True, capture_output=True)
    laid = np.asarray(Image.open(f'{F}/A_portrait_weight.png')).astype(float)
else:
    shutil.copy(a.painting, frame)
qwen = np.asarray(Image.open(a.painting).convert('RGB')).astype(float)
rgb = np.asarray(Image.open(frame).convert('RGB')).astype(float)
mask = np.asarray(Image.open(f'{W}/poses/maskP_{a.pose}.png').convert('L')) > 127

# Qwen's backdrop as it lies around the figure, carried into the outline by normalised blurring.
outside = ~ndimage.binary_dilation(mask, iterations=4)
weight = ndimage.gaussian_filter(outside * 1.0, 10)
backdrop = np.dstack([ndimage.gaussian_filter(qwen[..., k] * outside, 10) for k in range(3)])
backdrop /= np.maximum(weight, 1e-6)[..., None]
near = mask & (ndimage.distance_transform_edt(mask) <= a.band)
alike = near & (np.abs(qwen - backdrop).max(axis=2) < a.match) & (weight > 0.02)
rim = mask & ~ndimage.binary_erosion(mask)
back = ndimage.binary_propagation(alike & rim, mask=alike)
low = np.zeros(mask.shape, bool)
low[int(0.68 * mask.shape[0]):] = True
floor = floor_like(qwen, a.chroma) & low
floor &= ndimage.distance_transform_edt(mask) <= a.depth  # the shine on black shoes is as grey as the floor
back |= ndimage.binary_propagation(~mask & low, mask=(floor & mask) | (~mask & low)) & mask
yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
hands = (json.load(open('work/men_mm6/parts_rigid.json'))[a.m][:2] if a.pose == 'A'
         else json.load(open('work/men_mm6/parts_rigid_c.json'))[a.m][2:3])  # pose C's fist has no gaps
for x, y, rx, ry in hands:
    zone = (np.hypot((xx - x) / (rx * 1.1), (yy - y) / (ry * 1.1)) < 1.3) & (yy > y - 0.1 * ry)
    back |= finger_gaps(qwen, zone) & mask
alpha = np.where(mask & ~back, 255.0, 0.0)
alpha = np.minimum(alpha, ndimage.gaussian_filter(alpha, 0.7) * 1.2)
print('backdrop inside the outline', int(back.sum()), 'px')

if laid is not None:
    cx, cy, rx, ry = json.load(open('work/men_mm6/face_rigid.json'))[a.m]
    # The portrait's oval ends on the neck just below the chin, where its rim read as a light line: there it fades
    # out over 12 px instead of 6 (eased in over 10 rows, the jaw above keeps the portrait's own edge).
    w = laid / 255
    feather = a.neck in ('feather', 'both')
    portrait = (rgb - qwen * (1 - w[..., None])) / np.maximum(w, 1e-3)[..., None]
    soft = ndimage.gaussian_filter(np.clip(ndimage.distance_transform_edt(w > 0.5) / 12, 0, 1), 2)
    ramp = np.clip((np.arange(mask.shape[0]) - (cy + ry + 6)) / 10, 0, 1)[:, None]
    w = w * (1 - ramp * (1 - soft)) if feather else w
    rgb = np.where((w > 0.01)[..., None], qwen * (1 - w[..., None]) + portrait * w[..., None], qwen)
    laid = w * 255
    # At face height only the portrait (Qwen paints its own ears and hair beside the cheeks).
    rows = np.zeros(mask.shape)
    rows[cy - 30:cy + ry] = 1
    rows = ndimage.gaussian_filter1d(rows, 6, axis=0)
    near_laid = ndimage.gaussian_filter(ndimage.binary_dilation(laid > 128, iterations=3) * 255.0, 1.5)
    alpha = alpha * (1 - rows) + np.minimum(alpha, near_laid) * rows
    # Below the chin Qwen's skin takes the portrait's tone: the gain between skin just inside and just outside the
    # portrait's edge, full at the edge, gone 120 px away from it.
    lum, spread = qwen.mean(2), qwen.max(2) - qwen.min(2)
    skin = (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & (spread > 30) & (lum > 50) & mask
    below = np.zeros(mask.shape, bool)
    below[cy + ry - 20:] = True
    inside = laid > 128
    ring_in = skin & below & (laid > 230) & (ndimage.distance_transform_edt(inside) <= 15)
    away = ndimage.distance_transform_edt(~inside)
    ring_out = skin & below & (laid < 20) & (away <= 15)
    if a.neck in ('gain', 'both') and ring_in.sum() > 50 and ring_out.sum() > 50:
        gain = rgb[ring_in].mean(0) / rgb[ring_out].mean(0)
        t = (np.clip(1 - away / 120, 0, 1) * skin * below * (1 - laid / 255))[..., None]
        rgb = rgb * (1 - t) + rgb * gain * t
        print('neck tone gain', np.round(gain, 3))
out = np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8)
Image.fromarray(out, 'RGBA').crop((32, 64, out.shape[1] - 32, out.shape[0] - 64)).save(f'{F}/qwen_pose{a.pose}.png')
if a.pose == 'C':
    shutil.copy(f'{F}/qwen_poseC.png', f'{F}/qwen_poseB.png')
print('quality pose', a.m, a.pose)
