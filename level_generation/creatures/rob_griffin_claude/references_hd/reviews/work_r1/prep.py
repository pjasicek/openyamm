"""Reviewer 1 helper: flatten RGBA images on grey, upscale small sheets, side-by-side base vs tier, crops.

usage:
  prep.py flat <in> <out> [scale] [bg r,g,b]
  prep.py pair <base> <new> <out> [maxw]      base | new side by side on grey, resized
  prep.py crop <in> <out> x0 y0 x1 y1 [scale]
  prep.py alpha <in>                          alpha stats: semi-transparent px, opaque px, RGB under alpha 0
  prep.py diff <base> <new> <out>             alpha xor map (red = base only, green = new only)
"""
import sys
from PIL import Image, ImageChops
import numpy as np


def flat(im, bg=(128, 128, 128)):
    im = im.convert('RGBA')
    b = Image.new('RGBA', im.size, bg + (255,))
    b.alpha_composite(im)
    return b.convert('RGB')


def main():
    cmd = sys.argv[1]
    if cmd == 'flat':
        im = Image.open(sys.argv[2])
        s = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        bg = tuple(int(v) for v in sys.argv[5].split(',')) if len(sys.argv) > 5 else (128, 128, 128)
        out = flat(im, bg)
        if s != 1.0:
            out = out.resize((int(out.width * s), int(out.height * s)), Image.NEAREST if s > 1 else Image.LANCZOS)
        out.save(sys.argv[3])
    elif cmd == 'pair':
        a = flat(Image.open(sys.argv[2]))
        b = flat(Image.open(sys.argv[3]))
        maxw = int(sys.argv[5]) if len(sys.argv) > 5 else 1800
        w = a.width + b.width
        s = min(1.0, maxw / w)
        out = Image.new('RGB', (w, max(a.height, b.height)), (128, 128, 128))
        out.paste(a, (0, 0))
        out.paste(b, (a.width, 0))
        out = out.resize((int(out.width * s), int(out.height * s)), Image.LANCZOS)
        out.save(sys.argv[4])
    elif cmd == 'crop':
        im = flat(Image.open(sys.argv[2]))
        x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
        s = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
        c = im.crop((x0, y0, x1, y1))
        if s != 1.0:
            c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
        c.save(sys.argv[3])
    elif cmd == 'alpha':
        im = np.array(Image.open(sys.argv[2]).convert('RGBA'))
        a = im[..., 3]
        semi = ((a > 0) & (a < 255)).sum()
        print(sys.argv[2], 'size', im.shape[1], im.shape[0], 'opaque', int((a == 255).sum()), 'semi', int(semi),
              'rgb_under_zero', int((im[..., :3][a == 0] != 0).any(axis=1).sum()),
              'border_alpha', int(a[0].max()), int(a[-1].max()), int(a[:, 0].max()), int(a[:, -1].max()))
        ys, xs = np.nonzero(a > 0)
        print('  bbox', xs.min(), ys.min(), xs.max(), ys.max())
    elif cmd == 'diff':
        a = np.array(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 127
        b = np.array(Image.open(sys.argv[3]).convert('RGBA'))[..., 3] > 127
        out = np.zeros(a.shape + (3,), np.uint8)
        out[a & b] = (90, 90, 90)
        out[a & ~b] = (255, 0, 0)
        out[~a & b] = (0, 255, 0)
        inter = (a & b).sum()
        uni = (a | b).sum()
        print('iou', inter / uni, 'base_only', int((a & ~b).sum()), 'new_only', int((~a & b).sum()))
        Image.fromarray(out).save(sys.argv[4])


main()
