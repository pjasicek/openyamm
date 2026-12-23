"""Repaint the body only where one arm layer covers it (paint that shows when that arm is not drawn).

usage: python patch_under.py <character row> <layer dir> <qwen.png> <out dir> --box x0,y0,x1,y1 --under <key>
       [--bg 40,30,25] [--body-point X,Y]

<qwen.png> is a repaint of the canvas box --box (x2 canvas pixels) of the body alone over the flat --bg backdrop,
scaled up. Body pixels under <key> (its alpha, grown by 2 px) take the repaint's colour; where the repaint shows the
backdrop (fingers that stuck out past the hip), the body becomes transparent there. Nothing is added. --body-point:
the body's table point when it differs from git main (a free doll with extra rows on top, girlb: 60,35).
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layers')
parser.add_argument('qwen')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--under', required=True)
parser.add_argument('--bg', default='40,30,25')
parser.add_argument('--body-point')
args = parser.parse_args()

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
for path in Path(args.layers).glob('*.png'):
    shutil.copyfile(path, out / path.name)
names = poses.assets(args.row)
poses.BODY_POINT = (tuple(int(v) for v in args.body_point.split(',')) if args.body_point
                    else conform.original_points(args.row))
points = poses.geometry(args.row)
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
bg = np.array([float(v) for v in args.bg.split(',')])
body_path = Path(args.layers) / f"{names['bod']}.png"
body = np.asarray(Image.open(body_path).convert('RGBA')).astype(np.float64)
width = body.shape[1]
body = np.pad(body, ((0, 0), (0, 64), (0, 0)))  # the box may reach past the body layer's right edge
bx, by = points['bod'][0] * 2, points['bod'][1] * 2
canvas = np.zeros((756, 350), bool)
arm = np.asarray(Image.open(Path(args.layers) / f'{names[args.under]}.png').convert('RGBA'))[..., 3] > 0
ax, ay = points[args.under][0] * 2, points[args.under][1] * 2
canvas[ay:ay + arm.shape[0], ax:ax + arm.shape[1]] = arm
under = ndimage.binary_dilation(canvas, iterations=2)[by:by + body.shape[0], bx:bx + body.shape[1]]
big = np.asarray(Image.open(args.qwen).convert('RGB')).astype(np.float64)
near = np.linalg.norm(big - bg, axis=-1) < 14
labels, _ = ndimage.label(near)
border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
backdrop = np.isin(labels, list(border))
size = (x1 - x0, y1 - y0)
cover = np.asarray(Image.fromarray((~backdrop * 255).astype(np.uint8)).resize(size, Image.Resampling.BOX),
                   np.float64) / 255
rgb = np.dstack([np.asarray(Image.fromarray((big[..., c] * ~backdrop).astype(np.uint8)).resize(
    size, Image.Resampling.BOX), np.float64) for c in range(3)]) / np.maximum(cover[..., None], 1e-3)
patch_rgb = np.zeros(body.shape[:2] + (3,))
patch_cover = np.ones(body.shape[:2])
py0, px0 = y0 - by, x0 - bx
patch_rgb[py0:py0 + size[1], px0:px0 + size[0]] = rgb
patch_cover[py0:py0 + size[1], px0:px0 + size[0]] = cover
inside = np.zeros(body.shape[:2], bool)
inside[py0:py0 + size[1], px0:px0 + size[0]] = True
change = under & inside & (body[..., 3] > 0)
body[..., :3][change] = patch_rgb[change].clip(0, 255)
body[..., 3][change] = np.minimum(body[..., 3][change], patch_cover[change] * 255)
body[body[..., 3] == 0] = 0
print('body px repainted', int(change.sum()))
Image.fromarray(body[:, :width].round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / body_path.name)
