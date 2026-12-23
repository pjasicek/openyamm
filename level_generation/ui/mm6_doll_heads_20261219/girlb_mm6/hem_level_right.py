"""Rough fill for a level hem over the right leg (Qwen then draws the lappet tips): in canvas columns x0..x1, skin above
row --hem takes the skirt colour 12 rows higher, skirt below it takes the leg of row --ref-row (alpha too), and the
right edge's slanted corner fills out down to the hem (alpha 255 up to --edge).

usage: python girlb_mm6/hem_level_right.py <layer dir> <out body.png> --cols x0,x1 --top Y --hem Y --ref-row R
       --edge X
"""
import argparse
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import poses

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--cols', required=True)
parser.add_argument('--top', type=int, required=True)
parser.add_argument('--hem', type=int, required=True)
parser.add_argument('--ref-row', type=int, required=True)
parser.add_argument('--edge', type=int, required=True)
args = parser.parse_args()
x0, x1 = (int(v) for v in args.cols.split(','))
poses.BODY_POINT = (60, 47)
names = poses.assets(41)
bx, by = (v * 2 for v in poses.geometry(41)['bod'])
bod = np.asarray(Image.open(f'{args.layers}/{names["bod"]}.png').convert('RGBA')).astype(float)
out = bod.copy()


def skin(p):
    r, g, b, a = p
    return a > 0 and r > 120 and g > 0.45 * r and r - b > 25 and b > 0.33 * r


ref = bod[args.ref_row - by]
for y in range(args.top, args.ref_row):
    for x in range(x0, x1):
        p = bod[y - by, x - bx]
        if y < args.hem:
            if x < args.edge and (p[3] < 255 or skin(p)):
                q = out[y - 12 - by, x - bx]
                out[y - by, x - bx] = (q[0], q[1], q[2], 255) if q[3] > 0 else p
        elif p[3] > 0 and not skin(p):
            out[y - by, x - bx] = ref[x - bx]
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
