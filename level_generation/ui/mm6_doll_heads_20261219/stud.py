"""Repaint one stud of a cuff as a small round ball (the sleeve's outer one was a smeared streak).

usage: python stud.py <in.png> <out.png> --box x0,y0,x1,y1 --at x,y [--size 1.5] [--narrow 0.8]

Layer pixels. Everything lighter than the cloth inside --box becomes cloth (the box's darker median), then the stud is
drawn at --at with a shadow, --narrow times as wide as high (it sits at the arm's side). Alpha stays.
"""
import argparse

import numpy as np
from PIL import Image

from arm_dress import STUD, STUD_DARK

FINE = 8


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source')
    parser.add_argument('out')
    parser.add_argument('--box', required=True)
    parser.add_argument('--at', required=True)
    parser.add_argument('--size', type=float, default=1.5)
    parser.add_argument('--narrow', type=float, default=0.8)
    args = parser.parse_args()
    image = np.asarray(Image.open(args.source).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    ax, ay = (float(v) for v in args.at.split(','))
    part = image[y0:y1, x0:x1]
    solid = part[..., 3] > 200
    light = part[..., :3].mean(2)
    cloth = np.median(part[solid & (light <= np.median(light[solid]))][:, :3], 0)
    part[light > cloth.mean() + 6, :3] = cloth
    ys, xs = np.mgrid[0:(y1 - y0) * FINE, 0:(x1 - x0) * FINE]
    dx, dy = ((xs + 0.5) / FINE - 0.5 + x0 - ax) / args.narrow, (ys + 0.5) / FINE - 0.5 + y0 - ay
    fine = np.repeat(np.repeat(part[..., :3], FINE, 0), FINE, 1)
    fine[np.hypot(dx - 0.25, dy - 0.45) <= args.size + 0.25] = STUD_DARK * 0.6
    ball = np.hypot(dx, dy) <= args.size
    glow = np.clip(1.1 - np.hypot(dx + 0.45, dy + 0.45) / 2.6, 0.35, 1)
    fine[ball] = (STUD * glow[..., None])[ball]
    part[..., :3] = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))
    Image.fromarray(np.clip(np.round(image), 0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
