"""Take the fine cross stripes and tone steps out of the left arm's skin (right on the picture), left by arm_curve.py's
row by row resampling.

usage: python arm_even.py <character row> <layer dir> [--sigma 4]

Skin colours of upper arm (body) and forearm are blurred together along the arm (vertically) in each pose; the body
takes the mean of the poses and the forearms ease into it at the elbow. Armbands, hands and alpha stay. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

BOX = (238, 256, 294, 312)  # the upper arm down to under the forearm layers
END = {'lho': 402, 'lhu': 388, 'lhd': 388}  # where the hands begin
SIZE = (756, 350)


def blur(rgb, alpha, sigma):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (alpha > 128) & (r > 110) & (r > 1.18 * g) & (g > 1.05 * b) & (g > 0.5 * r)
    weight = ndimage.gaussian_filter(skin.astype(float), (sigma, 0.7))
    out = np.stack([ndimage.gaussian_filter(rgb[..., c] * skin, (sigma, 0.7)) for c in range(3)], 2)
    return np.where(skin[..., None], out / np.maximum(weight, 1e-3)[..., None], rgb)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--sigma', type=float, default=4)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    canvas, place = {}, {}
    for key in ('bod', *END):
        ox, oy = (2 * v for v in poses.geometry(args.row)[key])
        layer = np.asarray(Image.open(f'{args.layer_dir}/{names[key]}.png').convert('RGBA')).astype(float)
        canvas[key] = np.zeros(SIZE + (4,))
        place[key] = (slice(oy, oy + layer.shape[0]), slice(ox, ox + layer.shape[1]))
        canvas[key][place[key]] = layer
    body = canvas['bod']
    x0, y0, x1, y1 = BOX
    rows = np.arange(SIZE[0])[:, None, None]
    whole = {}
    for key in END:
        arm = canvas[key]
        share = arm[..., 3:] / 255
        picture = body[..., :3] * (1 - share) + arm[..., :3] * share
        whole[key] = blur(picture, np.maximum(arm[..., 3], body[..., 3]) * (np.arange(SIZE[1]) >= x0), args.sigma)
    mean = sum(whole.values()) / len(whole)
    for key, end in END.items():
        arm = canvas[key]
        # Towards the elbow each forearm goes over to the tone the body shares between the poses.
        near = np.clip(1 - (rows - 296) / 24, 0, 1)
        ease = np.clip((end - rows) / 8, 0, 1) * (arm[..., 3:] > 0)
        new = whole[key] * (1 - near) + mean * near
        arm[..., :3] = arm[..., :3] * (1 - ease) + new * ease
    ease = np.clip(np.minimum(rows - y0, y1 - rows) / 6, 0, 1)[:, :, 0]
    part = body[y0:y1, x0:x1]
    ease = ease[y0:y1, :, None] * (part[..., 3:] > 0)
    part[..., :3] = part[..., :3] * (1 - ease) + mean[y0:y1, x0:x1] * ease
    for key, layer in canvas.items():
        Image.fromarray(np.clip(np.round(layer[place[key]]), 0, 255).astype(np.uint8), 'RGBA').save(
            f'{args.layer_dir}/{names[key]}.png')


if __name__ == '__main__':
    main()
