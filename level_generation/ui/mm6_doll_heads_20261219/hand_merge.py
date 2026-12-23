"""Lay a Qwen repaint of a doll hand (painted over a flat dark backdrop) back into its layer.

usage: python hand_merge.py <layer.png> <qwen.png> <out.png> --box x0,y0,x1,y1 [--bg 40,30,25]

The Qwen image covers --box of the layer, scaled up. What is near the backdrop colour and connected to the image
border is backdrop; the rest is the hand, whose coverage lowers the layer's alpha (the gaps between fingers open
up), never raises it, so the outline stays inside the old one. Colours are the hand's own pixels.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('qwen')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--bg', default='40,30,25')
parser.add_argument('--limit', help='layer whose alpha bounds the hand (default: <layer>), e.g. the unsmoothed one')
parser.add_argument('--shrink', help='X,Y,F,ramp: shrink_part.py the repaint about the wrist X,Y by F first')
parser.add_argument('--toward', help='X,Y of the fingertips, for --shrink')
args = parser.parse_args()

x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
bg = np.array([float(v) for v in args.bg.split(',')])
layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
big = np.asarray(Image.open(args.qwen).convert('RGB')).astype(np.float64)
# backdrop: near the flat backdrop colour and connected to the image border (the gaps between fingers reach it)
near = np.linalg.norm(big - bg, axis=-1) < 14
labels, _ = ndimage.label(near)
border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
backdrop = np.isin(labels, list(border))
hand = ndimage.gaussian_filter((~backdrop).astype(np.float64), 1.0)
size = (x1 - x0, y1 - y0)
cover = np.asarray(Image.fromarray((hand * 255).astype(np.uint8)).resize(size, Image.Resampling.BOX)) / 255
# colours from the hand's own pixels only, so the backdrop does not darken the edge
weight = np.asarray(Image.fromarray((~backdrop * 255).astype(np.uint8)).resize(size, Image.Resampling.BOX),
                    np.float64) / 255
rgb = np.dstack([np.asarray(Image.fromarray((big[..., c] * ~backdrop).astype(np.uint8)).resize(
    size, Image.Resampling.BOX), np.float64) for c in range(3)]) / np.maximum(weight[..., None], 1e-3)
hand_layer = np.zeros_like(layer)
hand_layer[y0:y1, x0:x1, :3] = rgb.clip(0, 255)
hand_layer[y0:y1, x0:x1, 3] = cover * 255
if args.shrink:
    x, y, factor, ramp = args.shrink.split(',')
    with tempfile.TemporaryDirectory() as folder:
        raw, shrunk = Path(folder) / 'raw.png', Path(folder) / 'shrunk.png'
        Image.fromarray(hand_layer.round().astype(np.uint8), 'RGBA').save(raw)
        subprocess.run([sys.executable, str(Path(__file__).with_name('shrink_part.py')), str(raw), str(shrunk),
                        '--center', f'{x},{y}', '--toward', args.toward, '--scale', factor, '--ramp', ramp],
                       check=True)
        hand_layer = np.asarray(Image.open(shrunk)).astype(np.float64)
limit = np.asarray(Image.open(args.limit or args.layer).convert('RGBA')).astype(np.float64)[..., 3]
# the repaint replaces the layer inside the box, eased in over its top rows (the forearm above stays)
ease = np.zeros(layer.shape[:2])
ease[y0:y1, x0:x1] = np.clip((np.arange(y1 - y0) / 8.0), 0, 1)[:, None]
hand_alpha = np.minimum(limit, hand_layer[..., 3])
alpha = layer[..., 3] * (1 - ease) + hand_alpha * ease
for c in range(3):
    layer[..., c] = np.where(hand_alpha > 0, layer[..., c] * (1 - ease) + hand_layer[..., c] * ease, layer[..., c])
layer[..., 3] = alpha
Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
