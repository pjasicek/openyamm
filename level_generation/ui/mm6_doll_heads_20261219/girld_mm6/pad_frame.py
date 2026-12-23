"""Give a pose frame a grey margin, or take it off again.

usage: python girld_mm6/pad_frame.py pad <in.png> <out.png> [--x 32] [--y 64] [--fill 128]
       python girld_mm6/pad_frame.py crop <in.png> <out.png> [--x 32] [--y 64]

poses.py compose frames the figure tightly: girld's head touches the top edge and her feet the bottom one. Qwen then
paints the figure smaller with a margin, and fit_warp.py has to stretch it back (it kinked the bust, dented the hem
and shrank the face by 11 %). With a margin Qwen keeps the figure's size and place. Masks are padded with --fill 0.
"""
import argparse

from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=('pad', 'crop'))
parser.add_argument('src')
parser.add_argument('out')
parser.add_argument('--x', type=int, default=32)
parser.add_argument('--y', type=int, default=64)
parser.add_argument('--fill', type=int, default=128)
args = parser.parse_args()
image = Image.open(args.src)
if args.mode == 'pad':
    mode = 'L' if image.mode in ('L', '1') else 'RGB'
    image = image.convert(mode)
    fill = args.fill if mode == 'L' else (args.fill,) * 3
    out = Image.new(mode, (image.width + 2 * args.x, image.height + 2 * args.y), fill)
    out.paste(image, (args.x, args.y))
else:
    out = image.crop((args.x, args.y, image.width - args.x, image.height - args.y))
out.save(args.out)
