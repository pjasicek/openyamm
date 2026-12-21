"""Take the outfit detail pass into a doll whose head is already merged (merge_head.py), and match the arm layers.

usage: python merge_outfit.py <set> <doll dir> <qwen full.png> <out dir> [--scale 3] [--cut ROW] [--feather PX]
       [--arm-box x0,y0,x1,y1]

<doll dir> holds <set>bod.png from merge_head.py. The Qwen image is that doll on grey 128 at --scale, padded at the
right and bottom. Rows below --cut take Qwen's colours; the alpha stays the doll's, so the arm layers still join.
Doll pixels where Qwen left background get the nearest Qwen colour. The arm layers are scaled to the colour the
body's upper arm changed to inside --arm-box.
"""
import argparse
import os

import numpy as np
from PIL import Image
from scipy import ndimage

from merge_head import ARMS, GREY, load, recolour, save, skin_weight


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('set')
    parser.add_argument('doll')
    parser.add_argument('qwen')
    parser.add_argument('out')
    parser.add_argument('--scale', type=int, default=3)
    parser.add_argument('--cut', type=int, default=130)
    parser.add_argument('--feather', type=int, default=10)
    parser.add_argument('--arm-box', default='138,160,160,200')
    args = parser.parse_args()

    doll = np.asarray(Image.open(os.path.join(args.doll, args.set + 'bod.png')).convert('RGBA')).astype(np.float64)
    height, width = doll.shape[:2]
    big = Image.open(args.qwen).convert('RGB').crop((0, 0, width * args.scale, height * args.scale))
    big_array = np.asarray(big).astype(np.float64)
    near_grey = np.abs(big_array - GREY).max(axis=2) < 14
    # Any flat grey counts: Qwen also paints background into closed gaps, such as between the legs.
    background = ndimage.binary_opening(near_grey, iterations=1)
    coverage = 1.0 - background.reshape(height, args.scale, width, args.scale).mean(axis=(1, 3))
    colour = np.asarray(big.resize((width, height), Image.LANCZOS)).astype(np.float64)

    solid = coverage > 0.99
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    colour = colour[iy, ix]

    t = np.clip((np.arange(height) - args.cut) / args.feather, 0, 1)[:, None, None]
    result = doll.copy()
    result[..., :3] = doll[..., :3] * (1 - t) + colour * t
    result[doll[..., 3] < 1] = 0

    original = load(args.set + 'bod')
    x0, y0, x1, y1 = [int(v) for v in args.arm_box.split(',')]
    w = skin_weight(original[y0:y1, x0:x1]) * skin_weight(result[y0:y1, x0:x1])
    gain = ((result[y0:y1, x0:x1, :3] * w[..., None]).sum(axis=(0, 1))
            / (original[y0:y1, x0:x1, :3] * w[..., None]).sum(axis=(0, 1)))
    print('filled px', int(((doll[..., 3] > 0) & ~solid).sum()), 'arm gain', gain.round(3))

    os.makedirs(args.out, exist_ok=True)
    save(result, os.path.join(args.out, args.set + 'bod.png'))
    for arm in ARMS:
        save(recolour(load(args.set + arm), gain), os.path.join(args.out, args.set + arm + '.png'))


if __name__ == '__main__':
    main()
