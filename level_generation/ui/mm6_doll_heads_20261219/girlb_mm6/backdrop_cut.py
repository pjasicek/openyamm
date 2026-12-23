"""Make body pixels transparent where a repaint left them backdrop-coloured (pose_repaint.py keeps the alpha).

usage: python girlb_mm6/backdrop_cut.py <layer dir> <pose> --box x0,y0,x1,y1 [--tol 14]
In the canvas --box, a body pixel that no other layer of the pose covers and that is within --tol of the backdrop
(52, 48, 44) in every channel becomes transparent; its neighbours within --tol * 2 get half alpha. In place.
"""
import argparse
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage
import poses

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('pose')
parser.add_argument('--box', required=True)
parser.add_argument('--tol', type=int, default=14)
args = parser.parse_args()
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
poses.BODY_POINT = (60, 47)
names = poses.assets(41)
points = poses.geometry(41)
path = f'{args.layers}/{names["bod"]}.png'
bod = np.asarray(Image.open(path).convert('RGBA')).astype(float)
bx, by = points['bod'][0] * 2, points['bod'][1] * 2
covered = np.zeros((756, 350), bool)
for key in poses.POSES[args.pose]:
    covered |= np.asarray(poses.placed(poses.layer(names, key, args.layers), points[key], (350, 756)))[..., 3] > 0
dist = np.abs(bod[..., :3] - [52, 48, 44]).max(-1)
box = np.zeros(bod.shape[:2], bool)
box[y0 - by:y1 - by, x0 - bx:x1 - bx] = True
free = ~covered[by:by + bod.shape[0], bx:bx + bod.shape[1]]
gone = box & free & (dist < args.tol)
gone = ndimage.binary_opening(gone) | (gone & ndimage.binary_dilation(gone))
half = box & free & ~gone & (dist < 2 * args.tol) & ndimage.binary_dilation(gone)
bod[gone, 3] = 0
bod[half, 3] = np.minimum(bod[half, 3], 128)
Image.fromarray(bod.round().clip(0, 255).astype(np.uint8)).save(path)
print('transparent', int(gone.sum()), 'half', int(half.sum()))
