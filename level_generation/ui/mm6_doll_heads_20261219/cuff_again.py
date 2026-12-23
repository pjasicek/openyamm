"""Draw one glove cuff again (arm_dress.draw_cuff) over the finished layer: the outstretched arm's lower end had faded
into black, its studs were uneven; the hip arm's outer stud was cut off (the user, 2026-12-21).

usage: python cuff_again.py <character row> <layer dir> --cuff x0,y0,x1,y1,height [--sag 2.2] [--key rhd]

Canvas points: the cuff's edge at the elbow from its upper to its lower end, the height toward the hand. Written into
--key where it is opaque; gold left over just beyond the cuff becomes glove, and rhd's brown backdrop specks between
the fingers become dark.
"""
import argparse

import numpy as np
from PIL import Image

import conform
import poses
from arm_dress import SIZE, draw_cuff


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--cuff', required=True, type=lambda s: tuple(float(v) for v in s.split(',')))
    parser.add_argument('--sag', type=float, default=2.2)
    parser.add_argument('--key', default='rhd')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    layer = Image.open(f'{args.layer_dir}/{names[args.key]}.png').convert('RGBA')
    canvas = np.asarray(poses.placed(layer, (ox // 2, oy // 2), SIZE)).astype(float)
    picture = canvas[..., :3].copy()
    x0, y0, x1, y1, height = args.cuff
    length = np.hypot(x1 - x0, y1 - y0)
    ys, xs = np.mgrid[0:canvas.shape[0], 0:canvas.shape[1]]
    along = ((xs - x0) * (x1 - x0) + (ys - y0) * (y1 - y0)) / length
    down = (-(xs - x0) * (y1 - y0) + (ys - y0) * (x1 - x0)) / length
    brown = (canvas[..., 3] > 0) & (picture[..., 0] > 0.62 * picture[..., 2])
    beyond = (along > -4) & (along < length + 4) & (down > height - 2) & (down < height + 6)
    glove = beyond & ~brown & (canvas[..., 3] > 200) & (down > height + 2)
    picture[beyond & brown] = np.median(picture[glove], 0)
    if args.key == 'rhd':
        picture[brown & (down > height + 6)] = (8, 10, 24)
    draw_cuff(picture, (canvas[..., 3] > 0).astype(float), args.cuff, sag=args.sag)
    image = np.asarray(layer).copy()
    h, w = image.shape[:2]
    image[..., :3] = np.clip(np.round(picture[oy:oy + h, ox:ox + w]), 0, 255)
    image[image[..., 3] == 0] = 0
    Image.fromarray(image, 'RGBA').save(f'{args.layer_dir}/{names[args.key]}.png')


if __name__ == '__main__':
    main()
