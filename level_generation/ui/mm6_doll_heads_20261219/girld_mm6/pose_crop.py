"""The input for pose_repaint.py: a box of a composed pose (doll.pose_picture), scaled up.

usage: python girld_mm6/pose_crop.py <character row> <layer dir> <pose> <out.png> --box x0,y0,x1,y1 [--scale 4]
"""
import argparse
import sys

sys.path.insert(0, '.')
from PIL import Image  # noqa: E402

import conform  # noqa: E402
import doll  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layers')
parser.add_argument('pose')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--scale', type=int, default=4)
args = parser.parse_args()
box = tuple(int(v) for v in args.box.split(','))
picture = doll.pose_picture(args.row, args.layers, conform.original_points(args.row), args.pose).crop(box)
picture.convert('RGB').resize((picture.width * args.scale, picture.height * args.scale), Image.LANCZOS).save(args.out)
