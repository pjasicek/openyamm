"""Even out the skin of the neck between the chin and the neckline: tone of the face and chest, no bright streaks.

usage: python girlc_mm6/neck_tone.py <body.png> <out.png> --box x0,y0,x1,y1 --top x0,y0,x1,y1 --bottom x0,y0,x1,y1
       [--sigma 2] [--keep 0.35] [--feather 2]
Inside --box the skin pixels (not the choker's gold, the hair or the cloth) are smoothed: a blur of the skin only, plus
--keep of the detail it removes. Their colour is then scaled per channel, row by row, so the median runs from the skin
in --top (under the chin) to the skin in --bottom (the chest). The change fades out over --feather px at the skin's
border, so the outline and the choker stay as they are.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage


def skin_mask(rgba):
    r, g, b, a = (rgba[..., i] for i in range(4))
    return (a > 250) & (r > 140) & (r - b > 40) & (b > 0.42 * r) & (g > 0.55 * r) & (g < 0.8 * r)


def median_in(rgba, mask, box):
    x0, y0, x1, y1 = box
    region = rgba[y0:y1, x0:x1][mask[y0:y1, x0:x1]]
    return np.median(region[:, :3], 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('body')
    parser.add_argument('out')
    parser.add_argument('--box', required=True)
    parser.add_argument('--top', required=True)
    parser.add_argument('--bottom', required=True)
    parser.add_argument('--sigma', type=float, default=2.0)
    parser.add_argument('--keep', type=float, default=0.35)
    parser.add_argument('--feather', type=int, default=2)
    args = parser.parse_args()
    body = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    skin = skin_mask(body)
    region = np.zeros(skin.shape, bool)
    region[y0:y1, x0:x1] = True
    work = skin & region
    work = ndimage.binary_opening(work, iterations=1) | (work & ndimage.binary_erosion(work))
    top = median_in(body, skin, [int(v) for v in args.top.split(',')])
    bottom = median_in(body, skin, [int(v) for v in args.bottom.split(',')])
    weight = work.astype(float)
    blurred = np.stack([ndimage.gaussian_filter(body[..., c] * weight, args.sigma) for c in range(3)], -1)
    blurred /= np.maximum(ndimage.gaussian_filter(weight, args.sigma), 1e-6)[..., None]
    smooth = blurred + args.keep * (body[..., :3] - blurred)
    out = body.copy()
    rows = np.nonzero(work.any(1))[0]
    for y in rows:
        t = (y - rows[0]) / max(rows[-1] - rows[0], 1)
        target = top + (bottom - top) * t
        line = work[y]
        current = np.median(smooth[y][line], 0)
        smooth[y] *= target / current
    fade = np.clip(ndimage.distance_transform_edt(work) / max(args.feather, 1), 0, 1)[..., None]
    out[..., :3] = body[..., :3] * (1 - fade) + smooth * fade
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
