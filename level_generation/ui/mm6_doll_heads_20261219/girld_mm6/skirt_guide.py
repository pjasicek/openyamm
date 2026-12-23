"""Paint a short skirt into girld's pose-A input, so Qwen paints the skirt that short from the start.

usage: python girld_mm6/skirt_guide.py <in_poseA.png> <mask_A.png> <layer dir> <out.png> [--top 760] [--hem 958]
       [--hem-x 418 --slope 0.21] [--curve x:y,x:y,...]
       [--legs <fitted painting.png> --legs-from 1110]

The outline's legs part at row 972 of the pose-A frame; a skirt painted longer had to be bent into that gap
(fit_warp.py made a dent) or cut. The guide is flat emerald green from --top to --hem with a gold band above --hem,
inside the outline right of x 200 (the hanging right hand) and outside the hanging left arm (lho), which stay. --legs takes the legs from row
--legs-from down out of an earlier painting fitted to the same frame (girld: breeches to below the knee, bare calves,
sandals); with the old long trousers and boots below the guide Qwen kept those. --slope lets the hem fall to the left
(Qwen paints MM6's slant, about 0.21, whatever the guide); --hem is its row at column --hem-x. --curve gives the hem
as points instead (girld: MM6's wave, an arch whose top lies just above the legs' gap).
"""
import argparse
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, '.')
import poses

BOX_A = (53, 100, 284, 686)
ROW = 45

parser = argparse.ArgumentParser()
parser.add_argument('picture')
parser.add_argument('mask')
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--top', type=int, default=760)
parser.add_argument('--hem', type=int, default=958)
parser.add_argument('--hem-x', type=int, default=418)
parser.add_argument('--slope', type=float, default=0.0)
parser.add_argument('--curve')
parser.add_argument('--legs')
parser.add_argument('--legs-from', type=int, default=1110)
args = parser.parse_args()
img = np.asarray(Image.open(args.picture).convert('RGB')).astype(float)
mask = np.asarray(Image.open(args.mask).convert('L')) > 127
H, W = mask.shape
yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
names, points = poses.assets(ROW), poses.geometry(ROW)
canvas = poses.placed(poses.layer(names, 'lho', args.layers), points['lho'], (350, 756)).crop(BOX_A)
lho = np.zeros(img.shape[:2], bool)
a = np.asarray(canvas.getchannel('A').resize((canvas.width * 3, canvas.height * 3), Image.BICUBIC)) > 127
lho[:a.shape[0], :a.shape[1]] = a
full = np.zeros(img.shape[:2], bool)
full[:H, :W] = mask
hem = args.hem + args.slope * (args.hem_x - xx)
if args.curve:
    points = np.array([[float(v) for v in p.split(':')] for p in args.curve.split(',')])
    line = ndimage.gaussian_filter1d(np.interp(np.arange(img.shape[1]), points[:, 0], points[:, 1]), 12)
    hem = np.broadcast_to(line[None, :], img.shape[:2])
skirt = full & ~ndimage.binary_dilation(lho, iterations=3) & (yy >= args.top) & (yy < hem) & (xx >= 200)
# soft vertical light: brighter in the middle of each row's span
light = np.ones(img.shape[:2])
for y in range(args.top, int(hem.max()) + 1):
    cols = np.flatnonzero(skirt[y])
    if len(cols):
        u = (cols - cols.min()) / max(cols.max() - cols.min(), 1)
        light[y, cols] = 0.7 + 0.45 * np.sin(u * np.pi)
for c, v in enumerate((30, 140, 60)):
    img[..., c] = np.where(skirt, v * light, img[..., c])
band = skirt & (yy >= hem - 12)
for c, v in enumerate((214, 178, 88)):
    img[..., c] = np.where(band, v * light, img[..., c])
under = full & ~lho & (yy >= hem) & (yy < hem + 8) & (xx >= 200)
img[under] *= 0.6
if args.legs:
    legs = np.asarray(Image.open(args.legs).convert('RGB')).astype(float)
    weight = np.clip((yy - args.legs_from) / 30.0, 0, 1)[..., None]
    img = img * (1 - weight) + legs * weight
Image.fromarray(img.round().clip(0, 255).astype(np.uint8)).save(args.out)
print('skirt', int(skirt.sum()))
