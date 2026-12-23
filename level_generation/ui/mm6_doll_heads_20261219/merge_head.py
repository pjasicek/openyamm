"""Merge a Qwen-edited head into an MM6 doll and match the skin of the body and arm layers.

usage: python merge_head.py <set> <qwen.png> <out dir> [--cut ROW] [--feather PX] [--top-rows N]

<set> is the layer prefix (grla for girla). The Qwen image is the doll's top <top-rows> canvas rows (default 300)
scaled 4x on grey 128, as made by prepare_input.py. Rows above --cut come from Qwen, rows below it from the
original doll with the skin colour shifted to the new head's, and the --feather rows between blend the two.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ENGINE_ICONS = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets_dev', 'engine', 'icons_x2')
# DOLL_LAYERS: a folder with the doll layers to work on (pad_top.py's), instead of the installed ones.
ICONS = os.environ.get('DOLL_LAYERS') or ENGINE_ICONS
ARMS = ['lhd', 'lho', 'lhu', 'rhb', 'rhd', 'rhu']
SCALE = 4
GREY = 128.0


def load(name):
    return np.asarray(Image.open(os.path.join(ICONS, name + '.png')).convert('RGBA')).astype(np.float64)


def qwen_layer(path, width, rows):
    """Qwen output back at doll scale, with an alpha cut from its flat grey background."""
    big = np.asarray(Image.open(path).convert('RGB').resize((width * SCALE, rows * SCALE),
                                                            Image.LANCZOS)).astype(np.float64)
    near_grey = np.abs(big - GREY).max(axis=2) < 14
    labels, _ = ndimage.label(near_grey)
    border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    background = np.isin(labels, list(border))
    background = ndimage.binary_opening(background, iterations=2)
    coverage = 1.0 - background.astype(np.float64)
    small = np.asarray(Image.fromarray(big.clip(0, 255).astype(np.uint8)).resize((width, rows), Image.LANCZOS))
    small = small.astype(np.float64)
    alpha = coverage.reshape(rows, SCALE, width, SCALE).mean(axis=(1, 3))
    safe = np.maximum(alpha, 0.25)[..., None]
    colour = ((small - (1.0 - safe) * GREY) / safe).clip(0, 255)
    return np.dstack([colour, alpha * 255.0])


def skin_weight(rgba):
    r, g, b = rgba[..., 0], rgba[..., 1], rgba[..., 2]
    ratio = b / np.maximum(r, 1.0)
    weight = np.clip((ratio - 0.42) / 0.16, 0, 1) * np.clip((r - 60) / 30, 0, 1)
    weight *= np.clip((g / np.maximum(r, 1.0) - 0.55) / 0.1, 0, 1)
    return weight * (rgba[..., 3] / 255.0)


def skin_gain(old, new, box):
    x0, y0, x1, y1 = box
    a = old[y0:y1, x0:x1]
    b = new[y0:y1, x0:x1]
    w = skin_weight(a) * skin_weight(b)
    if w.sum() < 20:
        sys.exit('too little skin in the gain box')
    mean_a = (a[..., :3] * w[..., None]).sum(axis=(0, 1)) / w.sum()
    mean_b = (b[..., :3] * w[..., None]).sum(axis=(0, 1)) / w.sum()
    return mean_b / mean_a


def recolour(rgba, gain):
    out = rgba.copy()
    w = skin_weight(rgba)[..., None]
    out[..., :3] = (rgba[..., :3] * (1 - w) + (rgba[..., :3] * gain).clip(0, 255) * w)
    return out


def save(rgba, path):
    Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), 'RGBA').save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('set')
    parser.add_argument('qwen')
    parser.add_argument('out')
    parser.add_argument('--cut', type=int, default=160)
    parser.add_argument('--feather', type=int, default=12)
    parser.add_argument('--top-rows', type=int, default=300)
    parser.add_argument('--gain-box', default='95,122,125,150', help='x0,y0,x1,y1 skin in both images')
    args = parser.parse_args()

    body = load(args.set + 'bod')
    height, width = body.shape[:2]
    head = qwen_layer(args.qwen, width, args.top_rows)
    gain = skin_gain(body, head, [int(v) for v in args.gain_box.split(',')])
    print('skin gain', gain.round(3))

    lower = recolour(body, gain)
    t = np.clip((np.arange(height) - args.cut) / args.feather, 0, 1)[:, None, None]
    top = np.zeros_like(body)
    top[:args.top_rows] = head
    premul_top = np.dstack([top[..., :3] * top[..., 3:] / 255, top[..., 3:]])
    premul_low = np.dstack([lower[..., :3] * lower[..., 3:] / 255, lower[..., 3:]])
    mixed = premul_top * (1 - t) + premul_low * t
    a = mixed[..., 3:]
    merged = np.dstack([mixed[..., :3] * 255 / np.maximum(a, 1e-6), a])
    merged[a[..., 0] < 1] = 0

    os.makedirs(args.out, exist_ok=True)
    save(merged, os.path.join(args.out, args.set + 'bod.png'))
    for arm in ARMS:
        save(recolour(load(args.set + arm), gain), os.path.join(args.out, args.set + arm + '.png'))


if __name__ == '__main__':
    main()
