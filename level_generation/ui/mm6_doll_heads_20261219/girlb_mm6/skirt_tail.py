"""Cut the skirt's tail that runs down the side of the thigh: below the hem the leg goes on straight up instead.

usage: python girlb_mm6/skirt_tail.py <layer dir> <out body.png> --box x0,y0,x1,y1 --ref-row Y
In the canvas --box every body pixel that is no skin (the dark leather of the tail, its studs) takes the body pixel of
the same column in canvas row --ref-row (the leg just below the tail), alpha included, so the leg's outline and
shading continue upward. Over the box's top three rows it eases in.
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
parser.add_argument('--box', required=True)
parser.add_argument('--ref-row', type=int, required=True)
args = parser.parse_args()
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
poses.BODY_POINT = (60, 47)
bx, by = (v * 2 for v in poses.geometry(41)['bod'])
names = poses.assets(41)
bod = np.asarray(Image.open(f'{args.layers}/{names["bod"]}.png').convert('RGBA')).astype(float)
out = bod.copy()
ref = bod[args.ref_row - by]
for y in range(y0, y1):
    w = min(1.0, (y - y0 + 1) / 3)
    for x in range(x0, x1):
        p = bod[y - by, x - bx]
        r, g, b, a = p
        skin = a > 0 and r > 120 and g > 0.45 * r and r - b > 25
        if skin or a == 0 and ref[x - bx, 3] == 0:
            continue
        out[y - by, x - bx] = p * (1 - w) + ref[x - bx] * w
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
