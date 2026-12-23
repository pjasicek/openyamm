"""Give the body's dark pixels under the arm ends the colours beside them.

usage: python girld_mm6/under_fill.py <bod.png> <out.png> --rows y0,y1 --cols x0,x1 [--dark 0.75]

girld's body layer kept Qwen's black outline of pose A's painting under the arm ends (layer columns 13-22, rows
194-211): the arms hide it in every pose, but the game scales the doll and the arm's last soft column lets it
through, a dark vertical line where the arm ends (the user marked the black pixels, 2026-12-23). In each row,
from the right end of --cols leftward, the first pixel darker than --dark times the row's skin or hem just right of
it starts the dark part; every pixel of the dark part takes the colour mirrored about its right end. Alpha stays.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('src')
    parser.add_argument('out')
    parser.add_argument('--rows', required=True)
    parser.add_argument('--cols', required=True)
    parser.add_argument('--dark', type=float, default=0.75)
    args = parser.parse_args()
    image = np.asarray(Image.open(args.src).convert('RGBA')).astype(float)
    out = image.copy()
    y0, y1 = (int(v) for v in args.rows.split(','))
    x0, x1 = (int(v) for v in args.cols.split(','))
    for y in range(y0, y1 + 1):
        luminance = image[y, :, :3] @ np.array([0.299, 0.587, 0.114])
        reference = np.median(luminance[x1:x1 + 6])
        dark = (luminance < args.dark * reference) & (image[y, :, 3] > 0)
        end = x1
        while end > x0 and not dark[end - 1]:
            end -= 1
        if end == x0:
            continue
        changed = 0
        for x in range(x0, end):
            if image[y, x, 3] > 0:
                out[y, x, :3] = image[y, min(end + (end - 1 - x), image.shape[1] - 1), :3]
                changed += 1
        print(y, 'dark part', x0, '..', end - 1, 'pixels', changed)
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
