"""Close the gap between the hanging arm and the breast in pose A with the arm's own skin (the user's sketch,
2026-12-20: the arm's outer edge runs straight up until it meets the breast's lower edge).

usage: python arm_gap.py <character row> <layer dir> --arm rhd --rows y0,y1 --left x [--source y]

Canvas coordinates. In rows y0..y1-1 the arm layer becomes opaque from column x to where the body turns solid; its
colour is the arm's skin of row --source (default y1 + 1) in the same column, with the body's half transparent
edge laid over it (the arm is drawn above the body, so the breast keeps its soft edge). Column x itself gets the
alpha the arm's edge has at --source. Only the arm layer changes; the body is shared with the other poses, which
show no arm here. In place.
"""
import argparse

import numpy as np
from PIL import Image

import conform
import poses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--arm', default='rhd')
    parser.add_argument('--rows', required=True)
    parser.add_argument('--left', type=int, required=True)
    parser.add_argument('--source', type=int)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    y0, y1 = (int(v) for v in args.rows.split(','))
    source = args.source if args.source is not None else y1 + 1
    body = np.asarray(poses.layer(names, 'bod', args.layer_dir)).astype(float)
    arm = np.asarray(poses.layer(names, args.arm, args.layer_dir)).astype(float)
    bx, by = points['bod'][0] * 2, points['bod'][1] * 2
    ax, ay = points[args.arm][0] * 2, points[args.arm][1] * 2
    edge_alpha = arm[source - ay, args.left - ax, 3]
    for y in range(y0, y1):
        x = args.left
        while x - bx < body.shape[1] and body[y - by, x - bx, 3] < 255:
            skin = arm[source - ay, x - ax, :3]
            cover = body[y - by, x - bx, 3] / 255
            colour = body[y - by, x - bx, :3] * cover + skin * (1 - cover)
            alpha = edge_alpha if x == args.left else 255
            if alpha > arm[y - ay, x - ax, 3]:
                arm[y - ay, x - ax] = (*colour, alpha)
            x += 1
    Image.fromarray(np.clip(np.round(arm), 0, 255).astype(np.uint8), 'RGBA').save(
        f'{args.layer_dir}/{names[args.arm]}.png')


if __name__ == '__main__':
    main()
