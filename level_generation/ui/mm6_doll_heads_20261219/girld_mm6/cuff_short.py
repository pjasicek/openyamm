"""Move a cuff up an arm layer that hangs down, a little shorter, and let bare skin run on to the hand.

usage: python girld_mm6/cuff_short.py <layer.png> <out.png> --band b0,b1 --to t0,t1 --skin s0,s1 --hand H
       [--ease 6]

girld's cuffs on her left arm (lho, lhu, lhd: on the right of the picture) reached down to the wrist; on her right
arm the cuff sits in the middle of the forearm. The user liked the cuff as Qwen painted it, only higher ("passt von
der Höhe nicht zum anderen"). The cuff's rows b0..b1 (upper rim to lower rim) are resampled into rows t0..t1. From
t1 to row H (where the hand starts) each row is skin: the forearm's skin across the arm in rows s0..s1 (above the
cuff), eased over --ease rows into the hand's first rows. Every row is sampled across the arm's own width at that
row, so slant and taper carry over. The alpha stays. This is the input for a Qwen repaint of the arm
(pose_repaint.py).
"""
import argparse

import numpy as np
from PIL import Image

BINS = 96


def span(alpha_row):
    xs = np.nonzero(alpha_row > 128)[0]
    return (xs[0], xs[-1]) if len(xs) else None


def profile(rgb, alpha, row):
    """The row's colours at BINS evenly spaced points across the arm (row may be fractional)."""
    r0 = int(np.floor(row))
    r1 = min(r0 + 1, rgb.shape[0] - 1)
    f = row - r0
    return profile_at(rgb, alpha, r0) * (1 - f) + profile_at(rgb, alpha, r1) * f


def profile_at(rgb, alpha, row):
    left, right = span(alpha[row])
    xs = np.linspace(left, right, BINS)
    x0 = np.floor(xs).astype(int)
    x1 = np.minimum(x0 + 1, rgb.shape[1] - 1)
    t = (xs - x0)[:, None]
    return rgb[row, x0] * (1 - t) + rgb[row, x1] * t


def put(out, alpha, row, prof):
    left, right = span(alpha[row])
    us = (np.arange(left, right + 1) - left) / max(right - left, 1)
    bins = us * (BINS - 1)
    b0 = np.floor(bins).astype(int)
    b1 = np.minimum(b0 + 1, BINS - 1)
    t = (bins - b0)[:, None]
    out[row, left:right + 1] = prof[b0] * (1 - t) + prof[b1] * t


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('out')
    parser.add_argument('--band', required=True)
    parser.add_argument('--to', required=True)
    parser.add_argument('--skin', required=True)
    parser.add_argument('--hand', type=int, required=True)
    parser.add_argument('--ease', type=int, default=6)
    args = parser.parse_args()
    image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    rgb, alpha = image[..., :3], image[..., 3]
    out = rgb.copy()
    b0, b1 = (int(v) for v in args.band.split(','))
    t0, t1 = (int(v) for v in args.to.split(','))
    s0, s1 = (int(v) for v in args.skin.split(','))
    for row in range(t0, t1 + 1):
        put(out, alpha, row, profile(rgb, alpha, b0 + (row - t0) * (b1 - b0) / (t1 - t0)))
    skin = np.mean([profile_at(rgb, alpha, r) for r in range(s0, s1 + 1)], axis=0)
    hand = np.mean([profile_at(rgb, alpha, r) for r in range(args.hand, args.hand + 3)], axis=0)
    for row in range(t1 + 1, args.hand):
        t = np.clip((row - (args.hand - args.ease)) / args.ease, 0, 1)
        put(out, alpha, row, skin * (1 - t) + hand * t)
    print(f'cuff {b0}-{b1} -> {t0}-{t1}; skin {t1 + 1}-{args.hand - 1}')
    image[..., :3] = out
    Image.fromarray(image.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
