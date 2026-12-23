"""Move one side of the neck to a smooth curve from under the jaw to the collar: the neck keeps its texture and the
necklace runs to the edge; no notch where the necklace sits, no bump below it (girlc, the user's sketch 2026-12-23).

usage: python girlc_mm6/neck_edge.py <body.png> <out.png> --edge "y:x ..." [--anchor 64] [--min-x 45] [--rim 1.08]
       [--cut-until Y] [--hair-dy 8]
Layer coordinates, the viewer's left side. --edge: the neck's new left edge, row by row (a monotone spline through the
points, x of the edge between hair and skin). In each row the old edge is the first pixel from --min-x on that is
skin or necklace (not the dark hair); the pixels from the old edge to --anchor are resampled into the span from the
new edge to --anchor, so a narrower neck is squeezed a little, never cut (the necklace's end is foreshortened, as it
runs round the neck). Where the neck gets narrower, the freed pixels take the hair just left of the old edge (moved
over, so it keeps its texture); the hair further out, the earring and the outline stay. The edge pixel is
anti-aliased and the first neck pixel lightened by --rim (the rim light).
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator


def old_edge(row, min_x):
    r, g, b = row[:, 0], row[:, 1], row[:, 2]
    luma = row[:, :3].mean(1)
    neck = (row[:, 3] > 128) & (luma > 45) & (r - b > 25)
    for x in range(min_x, len(row) - 2):
        if neck[x] and neck[x + 1] and neck[x + 2]:
            return x
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('body')
    parser.add_argument('out')
    parser.add_argument('--edge', required=True)
    parser.add_argument('--anchor', type=int, default=64)
    parser.add_argument('--min-x', type=int, default=45)
    parser.add_argument('--rim', type=float, default=1.08)
    parser.add_argument('--cut-until', type=int, default=-1)
    parser.add_argument('--hair-dy', type=int, default=8)
    args = parser.parse_args()
    body = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
    out = body.copy()
    pts = np.array([[float(v) for v in p.split(':')] for p in args.edge.split()])
    curve = PchipInterpolator(pts[:, 0], pts[:, 1])
    anchor = args.anchor
    for y in range(int(pts[0, 0]), int(pts[-1, 0]) + 1):
        row = body[y]
        old = old_edge(row, args.min_x)
        if old is None:
            continue
        new = float(curve(y))
        cut = y < args.cut_until
        hair_row, hair_old = row, old
        if cut:
            hair_row = body[y + args.hair_dy]
            hair_old = old_edge(hair_row, args.min_x) or old
        xs = np.arange(min(old, int(np.floor(new))), anchor)
        for x in xs:
            centre = x + 0.5
            if cut and centre >= new:
                continue
            if centre >= new:
                # neck: map [new, anchor] onto [old, anchor]
                source = old + (centre - new) * (anchor - old) / (anchor - new) - 0.5
                i = int(np.floor(source))
                f = source - i
                colour = row[i, :3] * (1 - f) + row[i + 1, :3] * f
                out[y, x, :3] = colour
                out[y, x, 3] = 255
            else:
                k = int(np.floor(new - centre))
                out[y, x] = hair_row[hair_old - 1 - k]
        # anti-alias the edge pixel and light the rim
        e = int(np.floor(new))
        share = new - e  # the part of pixel e left of the edge (hair)
        if 0 < share < 1:
            out[y, e, :3] = body[y, e, :3] * (1 - share) + hair_row[hair_old - 1, :3] * share if cut else \
                out[y, e, :3] * (1 - share) + row[old - 1, :3] * share
        rim = int(np.ceil(new)) if share > 0 else e
        out[y, rim, :3] = np.clip(out[y, rim, :3] * args.rim, 0, 255)
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
