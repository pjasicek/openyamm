"""Qwen input for a hand repaint: a box of one or more layers (drawn in order) over a flat dark backdrop, scaled up.

    python hand_input.py <out.png> --box x0,y0,x1,y1 [--scale 12] [--bg 40,30,25] <layer.png> [layer.png ...]

The layers share their origin (rhu and rhb do); hand_merge.py lays the repaint back with the same --box.
"""
import argparse

from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('out')
parser.add_argument('layers', nargs='+')
parser.add_argument('--box', required=True)
parser.add_argument('--scale', type=int, default=12)
parser.add_argument('--bg', default='40,30,25')
args = parser.parse_args()

x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
canvas = Image.new('RGBA', (x1 - x0, y1 - y0), tuple(int(v) for v in args.bg.split(',')) + (255,))
for path in args.layers:
    canvas.alpha_composite(Image.open(path).convert('RGBA').crop((x0, y0, x1, y1)))
canvas.convert('RGB').resize((canvas.width * args.scale, canvas.height * args.scale),
                             Image.Resampling.LANCZOS).save(args.out)
