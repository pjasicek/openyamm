"""Paint the left arm (right on the picture) the same way in every pose: even skin, a drawn studded cuff, a smooth glove
(the user, 2026-12-20: the glove looks different between the poses, the cuff is distorted; Qwen kept its wrinkles).

usage: python arm_dress.py <character row> <layer dir> --skin 268 --joint 296 --own 308
       --cuff-A x0,y0,x1,y1,height --old-A y0,y1 --wrist-A y --cuff-B ... --old-B ... --wrist-B ...

Run after arm_curve.py; alpha never changes. --cuff: the new cuff's top edge from its left to its right end (canvas)
and its height; its lines sag a little in the middle and its studs stand closer toward the sides, as round an arm.
--old: the rows the old cuff covers anywhere (its remains outside the new cuff become skin or glove). --wrist: down to
this row the glove's colours are averaged along the arm (wrinkles go, the round shading across the arm stays), easing
into the painted hand. The weapon poses' glove takes pose A's mean colour. lhd becomes lhu's picture (same outline).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses
from arm_curve import SIZE, run_at

U = np.linspace(0, 1, 65)  # across the arm
GOLD, GOLD_DARK, NAVY = np.array([196, 164, 104.]), np.array([92, 72, 44.]), np.array([24, 30, 66.])
STUD, STUD_DARK = np.array([236, 230, 216.]), np.array([70, 66, 72.])
FINE = 6  # supersampling of the cuff


def draw_cuff(image, inside, cuff, studs=4, sag=1.4):
    """The cuff over an RGB canvas where `inside`: gold lines at both edges, studs between, shaded round the arm."""
    cx0, cy0, cx1, cy1, height = cuff
    x_low, x_high = int(min(cx0, cx1)) - 8, int(max(cx0, cx1)) + 9
    y_low, y_high = int(min(cy0, cy1)) - 4, int(max(cy0, cy1) + height) + 8
    ys, xs = np.mgrid[y_low * FINE:y_high * FINE, x_low * FINE:x_high * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    axis = np.array([cx1 - cx0, cy1 - cy0])
    length = np.hypot(*axis)
    axis = axis / length
    t = ((xs - cx0) * axis[0] + (ys - cy0) * axis[1]) / length
    round_arm = np.clip(1 - (2 * t - 1) ** 2, 0, 1)
    down = -(xs - cx0) * axis[1] + (ys - cy0) * axis[0] - sag * round_arm
    shade = 0.62 + 0.5 * np.clip(1 - np.abs(t - 0.42) / 0.6, 0, 1)
    colour = NAVY * shade[..., None]
    cover = (down >= 0) & (down <= height)
    for start in (0.0, height - 2.0):
        line = (down >= start) & (down <= start + 1.3)
        colour[line] = (GOLD * np.maximum(shade, 0.95)[..., None])[line]
        under = (down > start + 1.3) & (down <= start + 1.8)
        colour[under] = (GOLD_DARK * shade[..., None])[under]
    for angle in np.linspace(-58, 58, studs):
        at, narrow = 0.5 + 0.5 * np.sin(np.radians(angle)), np.cos(np.radians(angle))
        dx = (t - at) * length / (0.45 + 0.55 * narrow)
        dy = down - height / 2
        colour[np.hypot(dx - 0.25, dy - 0.45) <= 1.75] = STUD_DARK * 0.6
        ball = np.hypot(dx, dy) <= 1.5
        light = np.clip(1.1 - np.hypot(dx + 0.45, dy + 0.45) / 2.6, 0.35, 1)
        colour[ball] = (STUD * light[..., None])[ball]
    shape = (y_high - y_low, FINE, x_high - x_low, FINE)
    part = cover.reshape(shape).mean((1, 3))
    total = (colour * cover[..., None]).reshape(shape + (3,)).sum((1, 3))
    mean = total / np.maximum(part * FINE * FINE, 1e-6)[..., None]
    box = np.s_[y_low:y_high, x_low:x_high]
    part = (part * inside[box])[..., None]
    image[box] = image[box] * (1 - part) + mean * part
    return part


def flat(image, runs):
    """The arm's rows laid out straight: (rows, len(U), 3), from 1.5 px inside its edges."""
    xs = np.arange(SIZE[0])
    return {y: np.stack([np.interp(a + 1.5 + U * (b - a - 3), xs, image[y, :, c]) for c in range(3)], 1)
            for y, (a, b) in runs.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    for name in ('skin', 'joint', 'own', 'wrist-A', 'wrist-B'):
        parser.add_argument('--' + name, type=int, required=True)
    for name in ('cuff-A', 'old-A', 'cuff-B', 'old-B'):
        parser.add_argument('--' + name, required=True, type=lambda s: tuple(float(v) for v in s.split(',')))
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    canvas = {key: np.asarray(poses.placed(poses.layer(names, key, args.layer_dir), points[key], SIZE)).astype(float)
              for key in ('bod', 'lho', 'lhu')}
    body = canvas['bod'].copy()
    shared = points['lhu'][0] * 2
    side, glove_mean = [], None
    for key, cuff, old, wrist in (('lho', args.cuff_A, args.old_A, args.wrist_A),
                                  ('lhu', args.cuff_B, args.old_B, args.wrist_B)):
        layer = canvas[key]
        # the arm of this pose as one picture
        arm = layer.copy()
        cover = arm[:args.own, :, 3:] / 255
        arm[:args.own, :, :3] = arm[:args.own, :, :3] * cover + body[:args.own, :, :3] * (1 - cover)
        arm[:args.own, :, 3] = np.maximum(layer[:args.own, :, 3], body[:args.own, :, 3])
        runs, seed = {}, 257
        for y in range(args.skin, SIZE[1]):
            run = run_at(arm[y, :, 3], seed)
            if run is None or y >= points[key][1] * 2 + 128:
                break
            runs[y], seed = run, (run[0] + run[1]) / 2
        rows = flat(arm[..., :3], runs)
        top, bottom = int(old[0]), int(old[1])
        skin = np.array([rows[y] for y in range(args.skin, top - 1)])
        glove = np.array([rows[y] for y in range(bottom + 2, wrist)])
        skin = ndimage.gaussian_filter(skin, (3, 1, 0), mode='nearest')
        # the elbow's light patch halfway back to the upper arm's shading
        even = skin[args.joint - 18 - args.skin:args.joint - 4 - args.skin].mean(0)
        ease = np.clip((np.arange(len(skin)) + args.skin - (args.joint - 10)) / 14, 0, 1)[:, None, None] * 0.6
        skin = skin * (1 - ease) + even * ease
        glove = ndimage.gaussian_filter(glove, (14, 2, 0), mode='nearest')
        factor = np.ones(3)
        if glove_mean is None:
            glove_mean = glove.mean((0, 1))
        else:
            factor = glove_mean / glove.mean((0, 1))
        new = arm.copy()
        xs = np.arange(SIZE[0])
        for y, (a, b) in runs.items():
            u = np.clip((xs - a - 1.5) / max(b - a - 3, 1), 0, 1)
            line = cuff[1] + (np.clip((xs - cuff[0]) / (cuff[2] - cuff[0]), 0, 1)) * (cuff[3] - cuff[1])
            on_skin = y < line + cuff[4] / 2
            def across(table, index):
                row = table[min(max(index, 0), len(table) - 1)]
                return np.stack([np.interp(u, U, row[:, c]) for c in range(3)], 1)
            painted = np.where(on_skin[:, None], across(skin, y - args.skin),
                               across(glove, y - bottom - 2) * factor)
            fade = np.clip((y - (wrist - 14)) / 14, 0, 1)  # into the hand
            own = arm[y, :, :3] * factor
            if y >= wrist:
                fade = 1
            start = np.clip((y - args.skin + 1) / 5, 0, 1)
            painted = painted * (1 - fade) + own * fade if not on_skin.all() else painted
            if y < args.joint:
                painted = arm[y, :, :3] * (1 - start) + painted * start
            within = (xs >= a - 1) & (xs <= b + 1)
            new[y, within, :3] = painted[within]
        inside = np.zeros(arm.shape[:2])
        for y, (a, b) in runs.items():
            inside[y, max(a - 1, 0):b + 2] = 1
        picture = new[..., :3].copy()
        draw_cuff(picture, inside, cuff)
        new[..., :3] = picture
        owns = layer[..., 3] > 0
        owns[:args.joint] = False
        layer[owns, :3] = np.clip(new[owns, :3], 0, 255)
        side.append((new[..., :3], inside))
    mean = (side[0][0] + side[1][0]) / 2
    region = (side[0][1] > 0) & (side[1][1] > 0) & (body[..., 3] > 0)
    region[args.own:] = False
    region[args.joint:, shared:] = False
    canvas['bod'][region, :3] = np.clip(mean[region], 0, 255)
    for key in canvas:
        x, y = points[key][0] * 2, points[key][1] * 2
        image = np.asarray(poses.layer(names, key, args.layer_dir)).copy()
        h, w = min(image.shape[0], SIZE[1] - y), min(image.shape[1], SIZE[0] - x)
        image[:h, :w, :3] = np.round(canvas[key][y:y + h, x:x + w, :3])
        image[image[..., 3] == 0] = 0
        for name in ((names[key], names['lhd']) if key == 'lhu' else (names[key],)):
            Image.fromarray(image, 'RGBA').save(f'{args.layer_dir}/{name}.png')


if __name__ == '__main__':
    main()
