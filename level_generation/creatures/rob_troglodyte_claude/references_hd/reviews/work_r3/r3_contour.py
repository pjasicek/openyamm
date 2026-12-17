"""Reviewer 3: master on grey with the base outline drawn in magenta, 5 views side by side.

Usage: python3 r3_contour.py <tier_dir> <base_dir> <out_png> [scale] [view ...]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']


def panel(master_path, base_path, scale):
    master = Image.open(master_path).convert('RGBA')
    base = np.array(Image.open(base_path).convert('RGBA'))
    bg = Image.new('RGBA', master.size, (128, 128, 128, 255))
    bg.alpha_composite(master)
    img = np.array(bg.convert('RGB'))
    b = base[..., 3] > 127
    edge = b & ~ndimage.binary_erosion(b, iterations=2)
    img[edge] = (255, 0, 255)
    out = Image.fromarray(img)
    return out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)


def main():
    tier_dir, base_dir, out_png = sys.argv[1:4]
    scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    views = sys.argv[5:] or VIEWS
    panels = [panel(f'{tier_dir}/{v}', f'{base_dir}/{v}', scale) for v in views]
    w = sum(p.width for p in panels)
    h = max(p.height for p in panels)
    canvas = Image.new('RGB', (w, h), (255, 255, 255))
    x = 0
    for p in panels:
        canvas.paste(p, (x, 0))
        x += p.width
    canvas.save(out_png)


if __name__ == '__main__':
    main()
