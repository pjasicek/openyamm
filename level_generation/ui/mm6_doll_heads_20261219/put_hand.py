"""Set a hand painted by Qwen on a flat dark backdrop into an arm layer, below the wrist, with its own outline.

usage: python put_hand.py <layer.png> <qwen.png> --box x0,y0,x1,y1 --line x,y,dx,dy [--ease 6] [--scale F]
       [--about x,y] [--shift dx,dy] [--contrast F] [--close N]

<qwen.png> shows --box of the layer (layer pixels, may reach past it), scaled up. Pixels past the wrist line (point x,y
and the direction dx,dy towards the fingers) come from the painting, colour and alpha, eased in over --ease px; the
painting is scaled about --about and shifted first, and takes the skin tone and the light range of the hand it
replaces (--contrast times that range). --close N: gaps between the fingers up to 2N painting pixels wide become dark
joints. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage


def numbers(text):
    return [float(v) for v in text.split(',')]


def cut_out(path, close=0):
    """The painting as premultiplied colour and coverage; the backdrop is what is dark, dull and joined to the border."""
    big = np.asarray(Image.open(path).convert('RGB')).astype(float)
    level = np.median(np.concatenate([big[-8:].reshape(-1, 3), big[:, :8].reshape(-1, 3)]), axis=0)
    away = np.linalg.norm(big - level, axis=-1)
    solid = away > 34
    labels, _ = ndimage.label(~solid)
    border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    cover = ~np.isin(labels, list(border))
    parts, _ = ndimage.label(cover)
    cover = parts == np.bincount(parts.ravel())[1:].argmax() + 1
    cover = ndimage.binary_erosion(cover, iterations=3)  # the painted rim mixes with the backdrop
    nearest = ndimage.distance_transform_edt(~cover, return_distances=False, return_indices=True)
    colour = big[nearest[0], nearest[1]]
    cover = ndimage.binary_dilation(cover, iterations=2)
    if close:  # a fist: no weapon grip shining through between the fingers, but a dark joint
        reach = int(close * 2 + 2)
        wide = np.pad(cover, reach)
        disc = np.hypot(*np.mgrid[-close:close + 1, -close:close + 1]) <= close
        wide = ndimage.binary_closing(wide, disc)[reach:-reach, reach:-reach] | ndimage.binary_fill_holes(cover)
        shade = ndimage.gaussian_filter((wide & ~cover).astype(float), 3)[..., None]
        colour = colour * (1 - 0.45 * shade)
        cover = wide
    return colour, cover.astype(float)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('qwen')
    parser.add_argument('--box', required=True, type=numbers)
    parser.add_argument('--line', required=True, type=numbers)
    parser.add_argument('--ease', type=float, default=6)
    parser.add_argument('--scale', type=float, default=1)
    parser.add_argument('--about', type=numbers, default=[0, 0])
    parser.add_argument('--shift', type=numbers, default=[0, 0])
    parser.add_argument('--close', type=int, default=0)
    parser.add_argument('--contrast', type=float, default=1)
    args = parser.parse_args()

    layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    colour, cover = cut_out(args.qwen, args.close)
    h, w = layer.shape[:2]
    x0, y0, x1, y1 = args.box
    fine = 8
    ys, xs = (np.mgrid[0:h * fine, 0:w * fine] + 0.5) / fine
    u = (xs - args.about[0] - args.shift[0]) / args.scale + args.about[0]
    v = (ys - args.about[1] - args.shift[1]) / args.scale + args.about[1]
    at = [(v - y0) / (y1 - y0) * cover.shape[0] - 0.5, (u - x0) / (x1 - x0) * cover.shape[1] - 0.5]

    def shrink(image):
        return image.reshape(h, fine, w, fine).mean((1, 3))

    part = ndimage.map_coordinates(cover, at, order=1, mode='constant')
    alpha = shrink(part)
    rgb = np.stack([shrink(ndimage.map_coordinates(colour[..., c], at, order=1, mode='nearest') * part)
                    for c in range(3)], -1) / np.maximum(alpha, 1e-6)[..., None]

    ys, xs = np.mgrid[0:h, 0:w]
    lx, ly, dx, dy = args.line
    along = ((xs + 0.5 - lx) * dx + (ys + 0.5 - ly) * dy) / np.hypot(dx, dy)
    old = layer[(along > 0) & (layer[..., 3] > 250)][:, :3]
    new = rgb[(along > 0) & (alpha > 0.99)]
    spread = args.contrast * old.std(0).mean() / new.std(0).mean()
    # one spread for all channels, then the old hand's hue: shadows neither grey nor red
    light = (rgb.mean(-1) - new.mean()) * spread + old.mean()
    tint = np.array([np.polyfit(old.mean(-1), old[:, c], 1) for c in range(3)])
    detail = (rgb - rgb.mean(-1, keepdims=True)) - (new.mean(0) - new.mean())
    rgb = np.clip(light[..., None] * tint[:, 0] + tint[:, 1] + detail * 0.25, 0, 255)
    print('old hand', old.mean(0).round(), 'spread', spread.round(2))

    share = np.clip(along / args.ease + 0.5, 0, 1)
    share = share * share * (3 - 2 * share)
    a = layer[..., 3] / 255
    out = a * (1 - share) + alpha * share
    mixed = layer[..., :3] * (a * (1 - share))[..., None] + rgb * (alpha * share)[..., None]
    layer[..., :3] = np.where(out[..., None] > 0, mixed / np.maximum(out, 1e-6)[..., None], 0)
    layer[..., 3] = np.where(out * 255 < 6, 0, out * 255)
    Image.fromarray(np.round(np.clip(layer, 0, 255)).astype(np.uint8), 'RGBA').save(args.layer)


if __name__ == '__main__':
    main()
