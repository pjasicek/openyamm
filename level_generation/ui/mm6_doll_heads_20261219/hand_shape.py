"""Give the lower end of one arm layer a new outline, a closed smooth curve (a fist instead of split fingers).

usage: python hand_shape.py <character row> <layer dir> --key lho --from-row 404 --shape "x,y x,y ..."
       [--picture qwen.png --edges "row:left:right ..." --top 360 --scale 12]

Canvas points of the curve, in order; above --from-row the layer keeps its alpha, below it the alpha is the curve's
inside. Pixels it newly covers take the nearest old colours, softened. --picture: a repaint whose
hand came out wider than the layer allows (Qwen drew the fist 25 px wide, the layer ends at 20): its --edges "row:left:right ..." (picture
pixels, by picture row) are squeezed row by row onto the new outline, canvas row = --top + picture row / --scale,
eased in over 6 rows. Jeans or backdrop inside the hand's gaps become dark glove. In place.
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import splev, splprep

import conform
import poses

FINE = 8


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--key', required=True)
    parser.add_argument('--from-row', type=int, required=True)
    parser.add_argument('--shape', required=True)
    parser.add_argument('--picture')
    parser.add_argument('--edges')
    parser.add_argument('--top', type=float)
    parser.add_argument('--scale', type=float)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    path = f'{args.layer_dir}/{names[args.key]}.png'
    image = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    h, w = image.shape[:2]
    corners = np.array([[float(v) for v in item.split(',')] for item in args.shape.split()])
    corners = np.vstack([corners, corners[:1]])
    spline, _ = splprep(corners.T, s=0, per=True)
    xs, ys = splev(np.linspace(0, 1, 400), spline)
    mask = Image.new('L', (w * FINE, h * FINE))
    ImageDraw.Draw(mask).polygon([((x - ox) * FINE, (y - oy) * FINE) for x, y in zip(xs, ys)], fill=255)
    shape = np.asarray(mask.resize((w, h), Image.Resampling.BOX), float)
    start = args.from_row - oy
    solid = ndimage.binary_erosion(image[..., 3] >= 250, iterations=1)
    nearest = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    fill = image[nearest[0], nearest[1], :3]
    fill = ndimage.gaussian_filter(fill, (1.2, 1.2, 0))
    rows = np.arange(h)[:, None] >= start
    new = rows & (shape > 0) & ~solid
    image[new, :3] = fill[new]
    image[..., 3] = np.where(rows, shape, image[..., 3])
    if args.picture:
        picture = np.asarray(Image.open(args.picture).convert('RGB'), float)
        picture = ndimage.gaussian_filter(picture, (args.scale / 3, args.scale / 3, 0))
        edges = np.array([[float(v) for v in item.split(':')] for item in args.edges.split()])
        for y in range(start, h):
            covered = np.nonzero(image[y, :, 3] >= 64)[0]
            if not len(covered):
                continue
            row = (y + oy + 0.5 - args.top) * args.scale
            a, b = (np.interp(row, edges[:, 0], edges[:, i]) for i in (1, 2))
            u = np.clip((np.arange(w) - covered[0]) / max(covered[-1] - covered[0], 1), 0, 1)
            at = a + args.scale * 0.8 + u * (b - a - 1.6 * args.scale)
            line = picture[min(int(row), len(picture) - 1)]
            colour = np.stack([np.interp(at, np.arange(len(line)), line[:, c]) for c in range(3)], 1)
            # jeans are greener than the glove: a gap between the fingers, dark
            jeans = colour[:, 1] > 0.62 * colour[:, 2] + 12
            colour[jeans] = (12, 14, 30)
            ease = min(1, (y - start + 1) / 6)
            image[y, covered, :3] = (image[y, :, :3] * (1 - ease) + colour * ease)[covered]
    image[image[..., 3] < 1] = 0
    Image.fromarray(np.clip(np.round(image), 0, 255).astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
