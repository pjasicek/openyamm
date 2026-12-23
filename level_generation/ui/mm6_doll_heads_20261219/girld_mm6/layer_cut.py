"""Cut a layer's right part off along a curve (coverage alpha at the curve, nothing moved).

usage: python girld_mm6/layer_cut.py <layer.png> <out.png> --points y:x,... --offset dx,dy

--points are body layer rows and columns (a PCHIP curve); --offset is the layer's position against the body layer
(layer column = body column + dx, layer row = body row + dy). girld's hanging arm (rhd, pose A, offset 70,-170)
carried pose A's painting of the body beside the sleeve: the old bust with a light spot over the sleeve's top and a
darker belly and hem beside its band, a colour edge against the body layer's own (the user marked both,
2026-12-23). Cut along the sleeve's and arm's own right side, the body layer shows there instead.
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('src')
    parser.add_argument('out')
    parser.add_argument('--points', required=True)
    parser.add_argument('--offset', required=True)
    args = parser.parse_args()
    layer = np.asarray(Image.open(args.src).convert('RGBA')).astype(float)
    dx, dy = (int(v) for v in args.offset.split(','))
    knots = np.array([[float(v) for v in p.split(':')] for p in args.points.split(',')])
    curve = PchipInterpolator(knots[:, 0], knots[:, 1])
    out = layer.copy()
    columns = np.arange(layer.shape[1]) - dx  # body columns of the layer's columns
    for y in range(int(knots[0, 0]), int(knots[-1, 0]) + 1):
        row = y + dy
        if not 0 <= row < layer.shape[0]:
            continue
        keep = np.clip(float(curve(y)) - columns, 0, 1)
        out[row, :, 3] = layer[row, :, 3] * keep
        out[row, out[row, :, 3] == 0, :3] = 0
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
