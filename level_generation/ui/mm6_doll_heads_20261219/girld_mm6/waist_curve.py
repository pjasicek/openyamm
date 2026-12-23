"""Move the body's left outline inward onto a smooth curve, the rim shading with it.

usage: python girld_mm6/waist_curve.py <bod.png> <out.png> --rows y0,y1 [--depth 4] [--width 16]
       python girld_mm6/waist_curve.py <bod.png> <out.png> --points y:x,y:x,... [--width 16]
       [--side right --near X] [--outward]

girld's bare midriff showed the body layer's left outline as one straight vertical line in poses B and C (the arm
hides it in A). Between layer rows y0 and y1 the left edge moves inward by up to --depth px: on a line from the edge
at y0 to the edge at y1, plus depth * sin(pi * t). --points gives the new edge directly (layer rows and columns, a
smooth PCHIP curve through them): girld's bust and midriff, one curve from the bust's widest row to the waist so the
corner under the bust goes (a curve that ends where the old outline still runs straight leaves a new corner there).

--side right works on a right edge (the image is mirrored, so --points then count columns from the right border:
x = width - column); --near X picks, in each row, the edge nearest to column X (the waist, not the arm beside it).
girld's waist on the right of the picture narrowed to a V just under the top; check_doll's corner check found it.

The outline only moves inward, unless --outward: then the curve may also lie outside the edge, and the first --width
px are stretched out to it. girld's left bust in poses B and C: the original outline cut its lower half off along a
diagonal (rows 170-192); the arm hides those rows in pose A. Edges are measured and set to a fraction of a pixel:
a row's edge is where its coverage starts (the first opaque column minus the anti-aliased pixels' alpha). The
first --width px of the row are squeezed into the narrower span, so the darker rim of the body's side stays at the
edge, and the new edge pixel gets the coverage of the part of it right of the curve.
"""
import argparse

import numpy as np
from PIL import Image


def coverage_edge(alpha_row, near=None):
    """A left edge of the row to a fraction of a pixel (the first, or the one nearest column near), its first opaque
    column and the first column of the soft pixels before it."""
    solid_columns = alpha_row >= 250
    starts = np.nonzero(solid_columns & ~np.concatenate([[False], solid_columns[:-1]]))[0]
    solid = int(starts[0] if near is None else starts[np.argmin(np.abs(starts - near))])
    low = solid
    while low > 0 and 0 < alpha_row[low - 1] < 250:
        low -= 1
    return solid - alpha_row[low:solid].sum() / 255, solid, low


def carve(row, target, width, near=None, outward=False):
    """Squeeze (or with outward stretch) the width px right of the edge into [target, edge + width)."""
    edge, solid, low = coverage_edge(row[:, 3], near)
    if target <= edge + 0.02 and not (outward and target < edge - 0.02):
        return row, edge
    end = solid + width
    rgb = row[:, :3]
    start = min(low, int(np.floor(target)))
    xs = np.arange(start, end)
    centre = xs + 0.5
    old = edge + (centre - target) * (end - edge) / (end - target)
    old = np.clip(old - 0.5, solid, end - 1)
    x0 = np.floor(old).astype(int)
    x1 = np.minimum(x0 + 1, end - 1)
    f = (old - x0)[:, None]
    out = row.copy()
    out[start:end, :3] = rgb[x0] * (1 - f) + rgb[x1] * f
    out[start:end, 3] = 255 * np.clip(xs + 1 - target, 0, 1)
    out[out[:, 3] == 0, :3] = 0
    return out, target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('src')
    parser.add_argument('out')
    parser.add_argument('--rows')
    parser.add_argument('--points')
    parser.add_argument('--depth', type=float, default=4)
    parser.add_argument('--width', type=int, default=16)
    parser.add_argument('--side', choices=('left', 'right'), default='left')
    parser.add_argument('--near', type=float)
    parser.add_argument('--outward', action='store_true')
    args = parser.parse_args()
    image = np.asarray(Image.open(args.src).convert('RGBA')).astype(float)
    near = args.near
    if args.side == 'right':
        image = image[:, ::-1].copy()
        near = None if near is None else image.shape[1] - near
    out = image.copy()
    if args.points:
        from scipy.interpolate import PchipInterpolator
        knots = np.array([[float(v) for v in p.split(':')] for p in args.points.split(',')])
        curve = PchipInterpolator(knots[:, 0], knots[:, 1])
        y0, y1 = int(knots[0, 0]), int(knots[-1, 0])
    else:
        curve = None
        y0, y1 = (int(v) for v in args.rows.split(','))
    l0, l1 = coverage_edge(image[y0, :, 3], near)[0], coverage_edge(image[y1, :, 3], near)[0]
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        target = float(curve(y)) if curve is not None else l0 + (l1 - l0) * t + args.depth * np.sin(np.pi * t)
        out[y], edge = carve(image[y], target, args.width, near, args.outward)
        print(y, 'edge', round(coverage_edge(image[y, :, 3], near)[0], 2), '->', round(edge, 2))
    if args.side == 'right':
        out = out[:, ::-1]
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
