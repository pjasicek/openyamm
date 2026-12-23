"""Put an arm layer behind the body layer in some rows (the game always draws the arm over the body).

usage: python girld_mm6/arm_behind.py <bod.png> <arm.png> <arm out.png> --offset dx,dy --rows y0,y1

--offset is the arm layer's position against the body layer (arm column = body column + dx, arm row = body row + dy);
--rows are body layer rows. In those rows the arm keeps only what lies outside the body: where the body is opaque the
arm goes, where the body's edge is half transparent the arm pixel becomes the body's edge over the arm, so drawn over
the body it shows the body in front. girld's hanging arm (rhd, pose A, offset 70,-170) carried the sleeve's top over
the bust (its old painting, with big sequins and a light rim of the bust beside it, which the user marked,
2026-12-23); with rows 170-192 the sleeve comes out from under the bust's curve.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('bod')
    parser.add_argument('arm')
    parser.add_argument('out')
    parser.add_argument('--offset', required=True)
    parser.add_argument('--rows', required=True)
    args = parser.parse_args()
    bod = np.asarray(Image.open(args.bod).convert('RGBA')).astype(float)
    arm = np.asarray(Image.open(args.arm).convert('RGBA')).astype(float)
    dx, dy = (int(v) for v in args.offset.split(','))
    y0, y1 = (int(v) for v in args.rows.split(','))
    out = arm.copy()
    for y in range(y0, y1 + 1):
        row = y + dy
        if not 0 <= row < arm.shape[0]:
            continue
        for col in range(arm.shape[1]):
            x = col - dx
            if not 0 <= x < bod.shape[1] or arm[row, col, 3] == 0:
                continue
            body_alpha = bod[y, x, 3] / 255
            if body_alpha == 0:
                continue
            if body_alpha == 1:
                out[row, col] = 0
                continue
            arm_alpha = arm[row, col, 3] / 255
            alpha = body_alpha + arm_alpha * (1 - body_alpha)
            colour = (body_alpha * bod[y, x, :3] + arm_alpha * (1 - body_alpha) * arm[row, col, :3]) / alpha
            out[row, col, :3] = colour
            out[row, col, 3] = alpha * 255
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
