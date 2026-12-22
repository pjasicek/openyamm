"""Lay a Qwen repaint of a composed pose back into the layers that show each pixel (body and arms in one pass).

usage: python pose_repaint.py <character row> <layer dir> <pose A|B|C> <qwen.png> --box x0,y0,x1,y1
       [--write x0,y0,x1,y1] [--feather 6] [--only key] [--body-point X,Y]

<qwen.png> is a repaint of the pose picture's canvas --box (doll.pose_picture on a flat backdrop, scaled up). Inside
--write (default --box; canvas coordinates) every pixel takes the repaint's colour in the layer drawn on top there
(an arm layer of the pose, else the body), eased in over --feather px at the write box's border. Alpha never changes,
so the masks stay as they are. In place on <layer dir>. Check the other poses afterwards: the body is shared.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

BACKDROP = (52, 48, 44)  # doll.pose_picture's backdrop, which the repaints keep


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('pose')
    parser.add_argument('qwen')
    parser.add_argument('--box', required=True)
    parser.add_argument('--write')
    parser.add_argument('--feather', type=int, default=6)
    parser.add_argument('--only', help='write only into this layer key (e.g. rhd): the shared body keeps its colours')
    parser.add_argument('--body-point')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = (tuple(int(v) for v in args.body_point.split(',')) if args.body_point
                        else conform.original_points(args.row))
    points = poses.geometry(args.row)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    w0, v0, w1, v1 = (int(v) for v in (args.write or args.box).split(','))
    repaint = np.asarray(Image.open(args.qwen).convert('RGB').resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS),
                         float)
    # where the repaint shows its flat backdrop on a pixel a layer covers (its outline a little inside the layer's,
    # or a gap it drew between hair and shoulder), that pixel takes the nearest painted colour instead: else the
    # backdrop's colour sits on the doll as a grey rim or speck in the game
    backdrop = np.abs(repaint - np.array(BACKDROP, float)).max(2) <= 10
    if backdrop.any() and not backdrop.all():
        nearest = ndimage.distance_transform_edt(backdrop, return_distances=False, return_indices=True)
        repaint = repaint[nearest[0], nearest[1]]
    layers = {key: np.asarray(poses.layer(names, key, args.layer_dir)).astype(float) for key in names}
    keys = ('bod',) + poses.POSES[args.pose]
    for y in range(v0, v1):
        for x in range(w0, w1):
            edge = min(x - w0, w1 - 1 - x, y - v0, v1 - 1 - y)
            weight = min(1.0, (edge + 1) / (args.feather + 1))
            for key in reversed(keys):  # the top layer first
                px, py = x - points[key][0] * 2, y - points[key][1] * 2
                layer = layers[key]
                if 0 <= py < layer.shape[0] and 0 <= px < layer.shape[1] and layer[py, px, 3] > 128:
                    if args.only and key != args.only:
                        break
                    colour = repaint[y - y0, x - x0]
                    layer[py, px, :3] += (colour - layer[py, px, :3]) * weight
                    break
    for key in keys:
        Image.fromarray(np.clip(layers[key], 0, 255).astype(np.uint8), 'RGBA').save(
            f'{args.layer_dir}/{names[key]}.png')


if __name__ == '__main__':
    main()
