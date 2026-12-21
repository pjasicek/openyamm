"""Enlarge the hand in a Qwen hand repaint below the wrist row, about the wrist point (the forearm stays).

usage: python grow_hand.py <qwen.png> <out.png> --wrist X,Y --scale 1.2 [--bg 40,30,25]

X,Y in the repaint's own pixels. Rows below Y are scaled by --scale about (X, Y) and laid over the backdrop.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('qwen')
parser.add_argument('out')
parser.add_argument('--wrist', required=True)
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--bg', default='40,30,25')
args = parser.parse_args()

x, y = (int(v) for v in args.wrist.split(','))
image = Image.open(args.qwen).convert('RGB')
w, h = image.size
part = image.crop((0, y, w, h))
big = part.resize((round(w * args.scale), round((h - y) * args.scale)), Image.Resampling.LANCZOS)
out = image.copy()
out.paste(Image.new('RGB', (w, h - y), tuple(int(v) for v in args.bg.split(','))), (0, y))
out.paste(big, (round(x - x * args.scale), y))
out.save(args.out)
