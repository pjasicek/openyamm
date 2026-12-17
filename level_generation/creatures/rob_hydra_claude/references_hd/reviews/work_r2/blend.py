"""Blend a base master and a repaint (difference of luminance edges) in a box, scaled.

Usage: python3 blend.py <base> <master> <out> <x0> <y0> <x1> <y1> <scale>
Output: left = 50/50 blend; right = master luminance in green, base luminance in magenta.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def lum_edges(im):
    g = im.convert('L').filter(ImageFilter.FIND_EDGES)
    return np.array(g).astype(float)


def main():
    b, m, out = sys.argv[1:4]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
    s = int(sys.argv[8])
    bi = Image.open(b).convert('RGBA').crop((x0, y0, x1, y1))
    mi = Image.open(m).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', bi.size, (128, 128, 128, 255))
    bc = Image.alpha_composite(bg, bi).convert('RGB')
    mc = Image.alpha_composite(bg, mi).convert('RGB')
    blend = Image.blend(bc, mc, 0.5)
    eb = lum_edges(bc)
    em = lum_edges(mc)
    k = 3.0
    rgb = np.zeros(eb.shape + (3,), dtype=float)
    rgb[..., 0] = eb * k
    rgb[..., 2] = eb * k
    rgb[..., 1] = em * k
    edges = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    w, h = bc.size
    sheet = Image.new('RGB', (w * 2 * s + 8, h * s), (40, 40, 40))
    sheet.paste(blend.resize((w * s, h * s), Image.NEAREST), (0, 0))
    sheet.paste(edges.resize((w * s, h * s), Image.NEAREST), (w * s + 8, 0))
    sheet.save(out)


if __name__ == '__main__':
    main()
