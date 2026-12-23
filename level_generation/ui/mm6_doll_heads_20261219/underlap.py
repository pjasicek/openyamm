"""Let the body's skin run on under the arm layers, so no line shows where the game scales the doll.

usage: python underlap.py <character row> <layer dir> <out body.png>

A layer's first row is mixed with nothing when the game scales it; where the body has no pixel below, the background
shines through as a thin dark line. A body pixel is added only where the arm layers cover it completely in every pose.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import poses

DEPTH, SIZE = 5, (350, 756)


def hidden(row, layer_dir):
    """Canvas pixels an arm layer covers in every pose."""
    points, names = poses.geometry(row), poses.assets(row)
    cover = np.ones(SIZE[::-1], bool)
    for layers in poses.POSES.values():
        pose = np.zeros(SIZE[::-1], bool)
        for name in layers:
            image = poses.placed(poses.layer(names, name, layer_dir), points[name], SIZE)
            pose |= np.asarray(image)[..., 3] == 255
        cover &= pose
    return cover


def missing(row, layer_dir, depth=2):
    """Hidden pixels within depth of the visible body that the body leaves empty."""
    points, names = poses.geometry(row), poses.assets(row)
    body = np.asarray(poses.placed(poses.layer(names, 'bod', layer_dir), points['bod'], SIZE))
    below, solid = hidden(row, layer_dir), body[..., 3] >= 250
    away = ndimage.distance_transform_edt(~(solid & ~below))  # from the body one sees
    return below & ~solid & (away <= depth), body


def main():
    row, layer_dir, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    fill, body = missing(row, layer_dir, DEPTH)
    body = body.copy()
    inner = ndimage.binary_erosion(body[..., 3] >= 250, iterations=1)
    index = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    body[fill] = np.dstack([body[index[0], index[1], c] for c in range(4)])[fill]
    body[..., 3][fill] = 255
    x, y = (2 * v for v in poses.geometry(row)['bod'])
    old = poses.layer(poses.assets(row), 'bod', layer_dir)
    Image.fromarray(body[y:y + old.height, x:x + old.width], 'RGBA').save(out)
    print(row, 'pixels added below the arms:', int(fill.sum()))


if __name__ == '__main__':
    main()
