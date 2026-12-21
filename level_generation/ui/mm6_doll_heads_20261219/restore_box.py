"""Bring a canvas box of a layer back from a commit (a redraw bent the outline there), in the new skin tone.

usage: python restore_box.py <character row> <layer dir> --key rhu --box x0,y0,x1,y1 [--commit 678e238950]
       [--feather 5]

Alpha and drawing come from the commit; its colours are shifted to the mean of the new layer in the box. The left and
bottom borders of the box are blended over --feather px. In place.
"""
import argparse
import io
import subprocess

import numpy as np
from PIL import Image

import poses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--key', required=True)
    parser.add_argument('--box', required=True)
    parser.add_argument('--commit', default='678e238950')
    parser.add_argument('--feather', type=int, default=5)
    args = parser.parse_args()
    name = poses.assets(args.row)[args.key]
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    path = f'{args.layer_dir}/{name}.png'
    new = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    blob = subprocess.run(['git', 'show', f'{args.commit}:assets_dev/engine/icons_x2/{name}.png'],
                          capture_output=True, check=True).stdout
    old = np.asarray(Image.open(io.BytesIO(blob)).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    x0, y0, x1, y1 = max(x0 - ox, 0), max(y0 - oy, 0), min(x1 - ox, new.shape[1]), min(y1 - oy, new.shape[0])
    a, b = new[y0:y1, x0:x1], old[y0:y1, x0:x1].copy()
    both = (a[..., 3] > 200) & (b[..., 3] > 200)
    b[..., :3] = np.clip(b[..., :3] + (a[both] - b[both]).mean(0)[:3], 0, 255)
    h, w = both.shape
    weight = np.minimum(np.clip((np.arange(w)[None] + 1) / args.feather, 0, 1),
                        np.clip((h - np.arange(h)[:, None]) / args.feather, 0, 1))[..., None]
    alpha = a[..., 3:] * (1 - weight) + b[..., 3:] * weight
    rgb = a[..., :3] * a[..., 3:] * (1 - weight) + b[..., :3] * b[..., 3:] * weight
    new[y0:y1, x0:x1] = np.concatenate([np.where(alpha > 0, rgb / np.maximum(alpha, 1), 0), alpha], 2)
    Image.fromarray(np.clip(np.round(new), 0, 255).astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
