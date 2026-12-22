"""Remove the seam where a forearm layer meets the body's upper arm (the dotted line and the tone step at the elbow).

usage: python elbow_seam.py <character row> <layer dir> [--band 3] [--sigma 1.5] [--body-point X,Y]

Works in place on <layer dir>, from the table geometry (no boxes): for each arm joint (check_doll.JOINTS: the
forearms lho, lhu, lhd at the elbow, rhd at the shoulder, rhu at the elbow) the top of its outline on the canvas
is found, and in a band of --band px above and below it the skin of the composed pose is
blurred along the arm (vertically, --sigma) and written back: the rows below the outline into the forearm layer, the
rows above it into the body (averaged over the poses, the body is shared). Near black pixels there (the dark row the MM6
upper arm ends in) take the nearest skin colour first. Only skin pixels change, alpha stays.
Dark specks within 15 px of the joint (check_doll's speck) take the median of the skin around them.
Check with check_doll.py (seam, speck, step).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import check_doll
import conform
import poses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--band', type=int, default=3)
    parser.add_argument('--sigma', type=float, default=1.5)
    parser.add_argument('--body-point')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = (tuple(int(v) for v in args.body_point.split(',')) if args.body_point
                        else conform.original_points(args.row))
    points = poses.geometry(args.row)
    layers = {key: np.asarray(poses.layer(names, key, args.layer_dir)).astype(float) for key in names}
    placed = {key: check_doll.place(Image.fromarray(layers[key].astype(np.uint8), 'RGBA'), points[key])
              for key in names}

    # A tone step across a joint first, then the composites again.
    for pose, key in check_doll.JOINTS:
        arm_alpha = placed[key][..., 3] > 128
        top = check_doll.arm_top(arm_alpha, body_alpha=placed['bod'][..., 3] > 128)
        tone_top(check_doll.compose(placed, pose).astype(float), layers[key], points[key], top, arm_alpha,
                 placed['bod'][..., 3] > 128)
        placed[key] = check_doll.place(Image.fromarray(np.clip(layers[key], 0, 255).astype(np.uint8), 'RGBA'),
                                       points[key])
    body_sum = np.zeros(check_doll.SIZE[::-1] + (3,))
    body_count = np.zeros(check_doll.SIZE[::-1])
    for pose, key in check_doll.JOINTS:
        picture = check_doll.compose(placed, pose).astype(float)
        arm_alpha = placed[key][..., 3] > 128
        top = check_doll.arm_top(arm_alpha, body_alpha=placed['bod'][..., 3] > 128)
        band = ndimage.binary_dilation(top, np.ones((2 * args.band + 1, 3)))
        # The body's upper arm ends in a near black row: take the nearest skin colour there first.
        rim = check_doll.dark_rim(picture.astype(int), band) & (placed['bod'][..., 3] > 128)
        if rim.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~check_doll.is_skin(picture.astype(int)), return_indices=True)
            picture[rim] = picture[iy[rim], ix[rim]]
        skin = check_doll.is_skin(picture.astype(int))
        # Blur along the arm with skin pixels only, so the background and the cuff do not bleed in.
        weight = ndimage.gaussian_filter1d(skin.astype(float), args.sigma, axis=0)
        blurred = np.stack([ndimage.gaussian_filter1d(picture[..., c] * skin, args.sigma, axis=0)
                            for c in range(3)], -1) / np.maximum(weight, 1e-6)[..., None]
        change = band & skin & (weight > 0.3)
        # Below the forearm's top: into the forearm layer.
        ax, ay = points[key][0] * 2, points[key][1] * 2
        arm = layers[key]
        for y, x in zip(*np.nonzero(change & arm_alpha)):
            if 0 <= y - ay < arm.shape[0] and 0 <= x - ax < arm.shape[1]:
                arm[y - ay, x - ax, :3] = blurred[y, x]
        # Above it, where the body shows: collected for the body.
        body_part = change & ~arm_alpha & (placed['bod'][..., 3] > 128)
        # Only where the body itself is skin or the dark rim: the body is shared by all poses, cloth next to one pose's
        # arm stays.
        body_part &= check_doll.is_skin(placed['bod'][..., :3]) | rim
        body_sum[body_part] += blurred[body_part]
        body_count[body_part] += 1
    bx, by = points['bod'][0] * 2, points['bod'][1] * 2
    body = layers['bod']
    for y, x in zip(*np.nonzero(body_count)):
        body[y - by, x - bx, :3] = body_sum[y, x] / body_count[y, x]
    # Dark specks left near the joint (check_doll's speck): the median of the skin around them, in the top layer.
    # Repeated: a fixed corner can uncover the next one.
    for _ in range(4):
        placed = {key: check_doll.place(Image.fromarray(np.clip(layers[key], 0, 255).astype(np.uint8), 'RGBA'),
                                        points[key]) for key in names}
        n = fix_specks(placed, layers, points)
        if not n:
            break
    for key in {key for _, key in check_doll.JOINTS} | {'bod'}:
        Image.fromarray(np.clip(layers[key], 0, 255).astype(np.uint8), 'RGBA').save(
            f'{args.layer_dir}/{names[key]}.png')


def tone_top(picture, arm, point, top, arm_alpha, body_alpha, rows=16):
    """A tone step across the joint (check_doll's step over 12): the arm's skin in its first `rows` rows below the
    joint is scaled per channel toward the body's skin just above it, fully at the joint, not at all `rows` below."""
    if check_doll.elbow_step(picture.astype(int), top, arm_alpha, body_alpha) <= 12:
        return
    above, below = [], []
    for y, x in zip(*np.nonzero(top)):
        for k in range(3, 9):
            if (y - k >= 0 and body_alpha[y - k, x] and not arm_alpha[y - k, x]
                    and check_doll.is_skin(picture[y - k, x])):
                above.append(picture[y - k, x])
        for k in range(1, 7):
            if y + k < picture.shape[0] and arm_alpha[y + k, x] and check_doll.is_skin(picture[y + k, x]):
                below.append(picture[y + k, x])
    if len(above) < 5 or len(below) < 5:
        return
    gain = np.mean(above, 0) / np.maximum(np.mean(below, 0), 1)
    ax, ay = point[0] * 2, point[1] * 2
    first = {x: y for y, x in zip(*np.nonzero(top))}
    for x, y0 in first.items():
        for k in range(rows):
            y = y0 + k
            px, py = x - ax, y - ay
            if not (0 <= py < arm.shape[0] and 0 <= px < arm.shape[1]) or arm[py, px, 3] <= 128:
                continue
            if not check_doll.is_skin(arm[py, px, :3].astype(int)):
                continue
            weight = 1 - k / rows
            arm[py, px, :3] = arm[py, px, :3] * (1 + (gain - 1) * weight)


def fix_specks(placed, layers, points):
    fixed = 0
    bx, by = points['bod'][0] * 2, points['bod'][1] * 2
    for pose, key in check_doll.JOINTS:
        picture = check_doll.compose(placed, pose)
        region = ndimage.binary_dilation(check_doll.arm_top(placed[key][..., 3] > 128,
                                                                      body_alpha=placed['bod'][..., 3] > 128),
                                               iterations=15)
        opaque = np.logical_or.reduce([placed[k][..., 3] >= 200 for k in ('bod', key)])
        specks = check_doll.skin_specks(picture, region, opaque)
        skin = check_doll.is_skin(picture) & ~specks
        ax, ay = points[key][0] * 2, points[key][1] * 2
        for y, x in zip(*np.nonzero(specks)):
            window = (slice(max(y - 3, 0), y + 4), slice(max(x - 3, 0), x + 4))
            around = picture[window][skin[window]]
            if not len(around):
                continue
            colour = np.median(around, 0)
            fixed += 1
            if placed[key][y, x, 3] > 128:
                layers[key][y - ay, x - ax, :3] = colour
            elif placed['bod'][y, x, 3] > 0:
                layers['bod'][y - by, x - bx, :3] = colour
    return fixed


if __name__ == '__main__':
    main()
