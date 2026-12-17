"""Reviewer 3: full-resolution crops with the base outline in magenta.

Usage: python3 r3_crop.py <master_png> <base_png> <out_png> x0 y0 x1 y1 [x0 y0 x1 y1 ...]
Crops are placed side by side; base crop below each master crop.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def on_grey(img):
    bg = Image.new('RGBA', img.size, (128, 128, 128, 255))
    bg.alpha_composite(img)
    return np.array(bg.convert('RGB'))


def main():
    master_path, base_path, out_png = sys.argv[1:4]
    boxes = [int(v) for v in sys.argv[4:]]
    master = Image.open(master_path).convert('RGBA')
    base_img = Image.open(base_path).convert('RGBA')
    base = np.array(base_img)
    b = base[..., 3] > 127
    edge = b & ~ndimage.binary_erosion(b, iterations=1)
    m_rgb = on_grey(master)
    m_rgb[edge] = (255, 0, 255)
    b_rgb = on_grey(base_img)
    tiles = []
    for i in range(0, len(boxes), 4):
        x0, y0, x1, y1 = boxes[i:i + 4]
        top = m_rgb[y0:y1, x0:x1]
        bot = b_rgb[y0:y1, x0:x1]
        tiles.append(np.concatenate([top, bot], axis=0))
    h = max(t.shape[0] for t in tiles)
    padded = [np.pad(t, ((0, h - t.shape[0]), (0, 8), (0, 0)), constant_values=255) for t in tiles]
    Image.fromarray(np.concatenate(padded, axis=1)).save(out_png)


if __name__ == '__main__':
    main()
