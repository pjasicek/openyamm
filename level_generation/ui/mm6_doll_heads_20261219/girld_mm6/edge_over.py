"""Let the body's side lie over the raised forearm's end, along a curve, with the body's own soft rim.

usage: python girld_mm6/edge_over.py <bod.png> <rhu.png> <bod out> <rhu out> --points y:x,... [--body-rows y0,y1]
       [--rim-rows 213,218]

girld's raised forearm (poses B and C) ended in a straight vertical cut at the body (the arm layer's last column),
dark arm skin against the light belly; the user marked it (2026-12-23). The forearm now goes behind the body: --points
(body layer rows and columns, a PCHIP curve) is the body's left outline from the bust down to the waist. The forearm
layer keeps only what lies left of the curve. In --body-rows (default: all rows of the curve; the bust above has its
outline already) the body layer gets coverage alpha right of the curve and none left of it, its first three pixels
the waist's darker rim (the colour ratios edge/inside measured on --rim-rows, where the waist's outline is its own).
rhu's columns are the body's + 34, its rows the body's - 190.
"""
import argparse
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, 'girld_mm6')
from waist_curve import coverage_edge  # noqa: E402

RHU_DX, RHU_DY = 34, -190


def rim_ratios(bod, rows):
    """Per channel: colour 0.5, 1.5, 2.5 px inside the outline over the colour 6.5 px inside, averaged over rows."""
    ratios = []
    for y in range(rows[0], rows[1] + 1):
        edge = coverage_edge(bod[y, :, 3])[0]
        inside = bod[y, int(edge + 6.5), :3]
        ratios.append([bod[y, int(edge + d), :3] / np.maximum(inside, 1) for d in (0.5, 1.5, 2.5)])
    return np.clip(np.mean(ratios, axis=0), 0, 1)  # shape (3 depths, 3 channels)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('bod')
    parser.add_argument('rhu')
    parser.add_argument('bod_out')
    parser.add_argument('rhu_out')
    parser.add_argument('--points', required=True)
    parser.add_argument('--body-rows')
    parser.add_argument('--rim-rows', default='213,218')
    args = parser.parse_args()
    bod = np.asarray(Image.open(args.bod).convert('RGBA')).astype(float)
    rhu = np.asarray(Image.open(args.rhu).convert('RGBA')).astype(float)
    knots = np.array([[float(v) for v in p.split(':')] for p in args.points.split(',')])
    curve = PchipInterpolator(knots[:, 0], knots[:, 1])
    ratios = rim_ratios(bod, [int(v) for v in args.rim_rows.split(',')])
    print('rim ratios', np.round(ratios, 2).tolist())
    out_bod, out_rhu = bod.copy(), rhu.copy()
    y0, y1 = int(knots[0, 0]), int(knots[-1, 0])
    b0, b1 = (int(v) for v in args.body_rows.split(',')) if args.body_rows else (y0, y1)
    xs = np.arange(bod.shape[1])
    for y in range(y0, y1 + 1):
        c = float(curve(y))
        ry = y + RHU_DY
        if b0 <= y <= b1:
            right = np.clip(xs + 1 - c, 0, 1)
            alpha = np.where(xs < c + 1, 255 * right, bod[y, :, 3])
            # the body's boundary pixel is opaque where the forearm lies behind it: the forearm's own coverage
            # blends the two, and no backdrop shows between them
            edge = int(np.floor(c))
            if 0 <= ry < rhu.shape[0] and 0 <= edge + RHU_DX < rhu.shape[1] and rhu[ry, edge + RHU_DX, 3] > 0:
                alpha[edge] = 255
            # pixels that become visible but were holes or soft in the body take the colour of the next opaque
            # pixel to their right (a black hole in the hem showed as a black dot)
            rgb = bod[y, :, :3].copy()
            opaque = np.nonzero(bod[y, :, 3] >= 250)[0]
            for x in np.nonzero((alpha > 0) & (bod[y, :, 3] < 250))[0]:
                after = opaque[opaque > x]
                if len(after):
                    rgb[x] = bod[y, after[0], :3]
            depth = xs + 0.5 - c
            factor = np.stack([np.interp(depth, (0.5, 1.5, 2.5, 3.5), (*ratios[:, k], 1.0)) for k in range(3)], 1)
            out_bod[y, :, 3] = alpha
            out_bod[y, :, :3] = rgb * factor
            out_bod[y, alpha == 0, :3] = 0
        if 0 <= ry < rhu.shape[0]:
            left = np.clip(c - (np.arange(rhu.shape[1]) - RHU_DX), 0, 1)
            out_rhu[ry, :, 3] = rhu[ry, :, 3] * left
            out_rhu[ry, out_rhu[ry, :, 3] == 0, :3] = 0
        print(y, 'outline', round(c, 2))
    Image.fromarray(out_bod.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.bod_out)
    Image.fromarray(out_rhu.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.rhu_out)


if __name__ == '__main__':
    main()
