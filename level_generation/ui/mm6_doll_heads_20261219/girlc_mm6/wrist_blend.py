"""Widen a wrist smoothly into a hand that came from another doll (hand_from.py), so the outline has no step.

usage: python girlc_mm6/wrist_blend.py <layer.png> <out.png> --rows r0,r1 [--side down|left] [--limit <layer.png>]
Between rows r0 and r1 every row is stretched sideways: its opaque span goes from the span of row r0 (the forearm)
to the span of row r1 (the hand) along a smoothstep, and the row's pixels are resampled into it (premultiplied).
--side left: the arm lies across (rhu, rhb); --rows then names columns, and the hand is left of them.
--limit: the original layer of a masked slot; between r0 and r1 the alpha never goes outside it.
"""
import argparse

import numpy as np
from PIL import Image


def span(alpha_row):
    cover = alpha_row / 255.0
    xs = np.nonzero(cover > 0.5)[0]
    if len(xs) == 0:
        return None
    left, right = xs[0], xs[-1]
    # fractional edges from the half transparent pixels just outside the span
    left_edge = left - (cover[left - 1] if left > 0 else 0)
    right_edge = right + 1 + (cover[right + 1] if right + 1 < len(cover) else 0)
    return left_edge, right_edge


def blend(image, r0, r1, side='down', limit=None):
    """image: float RGBA array; limit: float alpha array or None. Returns the new array."""
    if side == 'left':
        image = image.transpose(1, 0, 2)[::-1]
        width = image.shape[0]
        r0, r1 = width - 1 - r0, width - 1 - r1
    out = image.copy()
    top, bottom = span(image[r0, :, 3]), span(image[r1, :, 3])
    premul = image.copy()
    premul[..., :3] *= premul[..., 3:] / 255.0
    xs = np.arange(image.shape[1]) + 0.5
    for y in range(r0 + 1, r1):
        current = span(image[y, :, 3])
        if current is None:
            continue
        t = (y - r0) / (r1 - r0)
        s = t * t * (3 - 2 * t)
        target = [top[i] + (bottom[i] - top[i]) * s for i in range(2)]
        source_x = current[0] + (xs - target[0]) / (target[1] - target[0]) * (current[1] - current[0]) - 0.5
        row = np.stack([np.interp(source_x, np.arange(image.shape[1]), premul[y, :, c], left=0, right=0)
                        for c in range(4)], -1)
        inside = (xs > target[0]) & (xs < target[1])
        # opaque inside the target span, the fractional edge pixels keep their coverage
        alpha = np.clip(np.minimum(xs + 0.5 - target[0], target[1] - (xs - 0.5)), 0, 1) * 255
        colour = row[:, :3] / np.maximum(row[:, 3:], 1e-3) * 255
        nearest = np.clip(np.round(source_x).astype(int), int(np.ceil(current[0])), int(current[1]) - 1)
        colour[~inside | (row[:, 3] < 128)] = image[y, nearest][~inside | (row[:, 3] < 128), :3]
        out[y, :, :3] = colour
        out[y, :, 3] = alpha
    if limit is not None:
        if side == 'left':
            limit = limit.T[::-1]
        out[r0:r1, :, 3] = np.minimum(out[r0:r1, :, 3], limit[r0:r1])
    if side == 'left':
        out = out[::-1].transpose(1, 0, 2)
    return np.ascontiguousarray(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('out')
    parser.add_argument('--rows', required=True)
    parser.add_argument('--side', choices=('down', 'left'), default='down')
    parser.add_argument('--limit')
    args = parser.parse_args()
    image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    limit = np.asarray(Image.open(args.limit).convert('RGBA')).astype(float)[..., 3] if args.limit else None
    r0, r1 = (int(v) for v in args.rows.split(','))
    out = blend(image, r0, r1, args.side, limit)
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
