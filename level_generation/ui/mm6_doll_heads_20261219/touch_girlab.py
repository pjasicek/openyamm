"""girla's and girlb's last touches from the user's marks (2026-12-21).

usage: python touch_girlab.py <39|41> <layer dir>

Both: the belt's lines reach the hip's edge at their own slant, the hanging arm goes up to the breast without a notch,
the raised forearm's upper edge is even. girlb: the trim under the left cup (left on the picture) runs out as one thin
line instead of olive specks, none of it on the waist; the shoulder on the right without its dent. girla: the gold
trim runs out to the breast's edge, the armpit on the right is shaded without a step. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage, spatial
from scipy.interpolate import PchipInterpolator

import conform
import poses

# The hanging arm's left edge, row -> x, per character row
ARM_LEFT = {
    39: PchipInterpolator([264, 268, 272, 276, 280, 284, 288, 292, 295, 298, 300, 302],
                          [132.0, 131.7, 131.1, 130.3, 129.6, 128.9, 128.4, 128.05, 127.7, 126.95, 126.0, 124.1]),
    41: PchipInterpolator([264, 268, 272, 276, 280, 284, 288, 292, 296, 298, 300, 302],
                          [132.0, 131.7, 131.1, 130.2, 128.9, 127.8, 127.1, 126.7, 126.4, 126.3, 125.7, 122.7])}
# The left cup's lower edge down to the waist and on along the trim to the cup's tip, row -> x
CUP = PchipInterpolator([256, 260, 262, 264, 266, 268, 270, 272, 274, 276, 278, 281],
                        [129.0, 129.3, 129.9, 130.9, 132.4, 134.2, 136.1, 138.1, 140.02, 141.4, 142.7, 144.3])
# girlb's shoulder on the right of the picture
SHOULDER = PchipInterpolator([202, 204, 206, 208, 210, 212, 214, 216, 218, 220],
                             [225.3, 229.2, 232.4, 235.2, 237.7, 239.9, 241.8, 243.4, 244.8, 246.1])


def load(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(float)


def save(layer, path):
    Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8), 'RGBA').save(path)


def fill_colour(layer, good):
    nearest = ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True)
    return layer[nearest[0], nearest[1], :3]


def close_armpit(arm, body, arm_at, body_at, curve):
    """Rows 264-280 of the arm from one left curve to the breast's edge; the arm lies over the body."""
    ax, ay = arm_at
    bx, by = body_at
    skin = fill_colour(arm, (arm[..., 3] > 250) & (np.arange(arm.shape[0])[:, None] + ay >= 277))
    for y in range(264, 281):
        left = float(curve(y))
        breast = body[y - by, :, 3]
        edge = bx + int(np.nonzero(breast > 128)[0][0])
        for x in range(124, max(edge + 1, 134)):
            cover = np.clip(x + 1 - left, 0, 1) * 255
            behind = body[y - by, x - bx, 3] if x >= bx else 0
            if x < edge + 1:
                old = arm[y - ay, x - ax, 3]
                new = min(cover, 255 - behind) if behind > 0 else cover
                if new > old:
                    arm[y - ay, x - ax, :3] = skin[y - ay, x - ax]
                arm[y - ay, x - ax, 3] = new if x < 134 or new > old else old
    for y in range(281, 302):
        left = float(curve(y))
        for x in range(int(left) - 3, int(left) + 4):
            if arm[y - ay, x - ax, 3] < 250:
                arm[y - ay, x - ax, :3] = skin[y - ay, x - ax]
            arm[y - ay, x - ax, 3] = np.clip(x + 1 - left, 0, 1) * 255


def round_shoulder(body, body_at):
    bx, by = body_at
    skin = fill_colour(body, body[..., 3] > 250)
    fine = (np.arange(8) + 0.5) / 8
    for y in range(203, 220):
        right = SHOULDER(y + fine - 0.5)[:, None]
        for x in range(222, 252):
            cover = (x + fine[None] < right).mean() * 255
            if body[y - by, x - bx, 3] < 250:
                body[y - by, x - bx, :3] = skin[y - by, x - bx]
            body[y - by, x - bx, 3] = cover


def extend_trim(body, body_at, column=142):
    """girla's gold trim: column's picture of skin, trim and red runs on along the trim to the breast's left edge."""
    bx, by = body_at
    trim = PchipInterpolator([128, 133, 137, 142], [243.5, 239.4, 236.3, 232.9])
    source = body.copy()
    for x in range(128, column):
        for y in range(230, 254):
            if body[y - by, x - bx, 3] == 0:
                continue
            down = y - float(trim(x))
            at = float(trim(column)) + down
            low = int(np.floor(at))
            pixel = (source[low - by, column - bx, :3] * (low + 1 - at)
                     + source[low + 1 - by, column - bx, :3] * (at - low))
            if abs(down) < 2.5:
                pixel = pixel * (1 - 0.35 * (column - x) / (column - 128))
            share = np.clip((down + 5) / 2, 0, 1) * np.clip((13 - down) / 7, 0, 1) * np.clip((column - x) / 3, 0, 1)
            body[y - by, x - bx, :3] = source[y - by, x - bx, :3] * (1 - share) + pixel * share


def shade_armpit(body, body_at):
    """girla's armpit on the right: the arm's edge keeps its line up to the breast, its shadow fades out downwards."""
    bx, by = body_at
    for y in range(263, 276):
        left = 236.1 + (y - 263) * 0.505
        for x in range(int(left), 250):
            cover = np.clip(x + 1 - left, 0, 1) * 255
            if x < left + 1:
                body[y - by, x - bx, :3] = body[y - by, x + 2 - bx, :3]
                body[y - by, x - bx, 3] = cover
        for x in range(int(left), 250):
            depth = max(x + 0.5 - left, 0)
            body[y - by, x - bx, :3] *= 1 - 0.36 * (1 - (y - 263) / 13) * np.exp(-depth / 2.6)


def even_arm_top(arm, arm_at):
    """girlb: the arm right below the cup without a light row."""
    ax, ay = arm_at
    for y in range(264, 272):
        arm[y - ay, 129 - ax:147 - ax, :3] = arm[272 - ay, 129 - ax:147 - ax, :3] * (1 - 0.02 * (272 - y))


def cup_edge(body, body_at, gold):
    """The left cup's lower edge as one line, free beside the sword's hilt: no steps, and no upright stump at the waist.

    gold: girlb's trim, one thin line along the edge that runs on into the trim at the cup's tip.
    """
    bx, by = body_at
    fine = 8
    ys, xs = (np.mgrid[256 * fine:284 * fine, 126 * fine:150 * fine] + 0.5) / fine
    path = np.arange(256, 281, 0.02)
    line = np.stack([CUP(path), path], -1)
    tree = spatial.cKDTree(line)
    depth, _ = tree.query(np.stack([xs, ys], -1).reshape(-1, 2))
    depth = depth.reshape(xs.shape) * np.where(xs >= CUP(np.clip(ys, 256, 281)), 1, -1)

    def shrink(image):
        return image.reshape(28, fine, 24, fine).mean((1, 3))

    inside = shrink((depth > 0).astype(float))
    trim = shrink(((depth > 0) & (depth < 1.25)).astype(float))
    middle = shrink(depth)
    rows, columns = np.mgrid[256:284, 126:150]
    part = body[256 - by:284 - by, 126 - bx:150 - bx]
    # the leather without the old trim: rim pixels take the colour further inside
    clean = (part[..., 3] > 250) & (middle > 3)
    nearest = ndimage.distance_transform_edt(~clean, return_distances=False, return_indices=True)
    leather = part[nearest[0], nearest[1], :3]
    skin = body[286 - by, 142 - bx, :3] * 0.8
    rim = (middle < 3) & (rows >= 260) & (rows < 278)
    along = np.clip((rows - 260) / 16, 0, 1)[..., None]
    metal = np.array([52, 32, 12.0]) * (1 - along) + np.array([112, 82, 32.0]) * along
    share = trim[..., None] * (0.9 if gold else 0)
    colour = leather * (1 - share) + metal * share
    waist = (columns >= 140) & (rows >= 274)
    below = colour * inside[..., None] + skin * (1 - inside[..., None])
    if gold:
        part[..., :3] = np.where((rim & waist)[..., None], below, part[..., :3])
    rim &= ~waist
    part[..., :3] = np.where(rim[..., None], colour, part[..., :3])
    part[..., 3] = np.where(rim, inside * 255, part[..., 3])
    if not gold:  # girla's cup higher up: the edge between the gold trim and the widest point
        curve = PchipInterpolator([238, 240, 242, 244, 246, 248, 250, 252, 254, 256],
                                  [133.3, 132.9, 132.6, 132.3, 131.9, 131.2, 130.6, 130.0, 129.4, 128.95])
        for y in range(239, 256):  # as far left as the bench mask allows
            for x in range(128, 135):
                pixel = body[y - by, x - bx]
                if pixel[3] < 250:
                    pixel[:3] = body[y - by, 134 - bx, :3]
                pixel[3] = np.clip(x + 1 - float(curve(y)), 0, 1) * 255


def clean_waist(body, body_at):
    """Olive pixels at the waist's edge under the cup take the skin below them."""
    bx, by = body_at
    for y in range(277, 292):
        body[y - by, 140 - bx:142 - bx, :3] = body[292 - by:296 - by, 140 - bx:142 - bx, :3].mean(0)


def slant_hip(body, body_at, column, last, slope=1.05):
    """The belt's lines run on to the hip's edge at their own slant (the outline's widening had smeared them level)."""
    bx, by = body_at
    source = body.copy()
    for y in range(315, last):
        for x in range(143, column):
            step = column - x
            at = y + step * slope
            low = int(at)
            part = at - low
            a, b = source[low - by, column - bx, :3], source[low + 1 - by, column - bx, :3]
            ease = np.clip((y - 314) / 10, 0, 1)
            new = a * (1 - part) + b * part
            body[y - by, x - bx, :3] = source[y - by, x - bx, :3] * (1 - ease) + new * ease
    # The outline without the corner under the belt.
    edge = PchipInterpolator([336, 344, 352, 360, 368, 375, 381, 387],
                             [146.4, 146.9, 147.5, 148.2, 149, 149.3, 148.8, 147.4])
    for y in range(336, 387):
        cover = np.clip(np.arange(143, column) + 1 - float(edge(y)), 0, 1) * 255
        row = body[y - by, 143 - bx:column - bx]
        first = int(np.nonzero(row[:, 3] > 250)[0][0])
        row[:first, :3] = row[first, :3]
        row[:, 3] = cover


def smooth_top(arm, arm_at, first=104, last=150):
    """The raised forearm's upper edge between canvas columns first and last as one even line."""
    ax, ay = arm_at
    part = arm[:14, first - ax:last - ax]
    top = 14 - part[..., 3].sum(0) / 255
    even = ndimage.gaussian_filter1d(top, 3, mode='nearest')
    ease = np.clip(np.arange(last - first) / 6, 0, 1)
    even = top * (1 - ease) + even * ease
    skin = fill_colour(arm, (arm[..., 3] > 250) & (np.arange(arm.shape[0])[:, None] >= 4))
    skin = skin[:14, first - ax:last - ax]
    new = np.clip(np.arange(1, 15)[:, None] - even[None], 0, 1) * 255
    grown = new > part[..., 3]
    part[grown, :3] = skin[grown]
    part[..., 3] = new


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    at = {key: tuple(2 * v for v in poses.geometry(args.row)[key]) for key in ('bod', 'rhd', 'rhu', 'rhb')}
    path = {key: f'{args.layer_dir}/{names[key]}.png' for key in at}
    body, arm = load(path['bod']), load(path['rhd'])
    slant_hip(body, at['bod'], *((156, 366) if args.row == 41 else (152, 350)))
    if args.row == 41:
        clean_waist(body, at['bod'])
        round_shoulder(body, at['bod'])
    else:
        extend_trim(body, at['bod'])
        shade_armpit(body, at['bod'])
    cup_edge(body, at['bod'], gold=args.row == 41)
    close_armpit(arm, body, at['rhd'], at['bod'], ARM_LEFT[args.row])
    if args.row == 41:
        even_arm_top(arm, at['rhd'])
    for key in ('rhu', 'rhb'):
        raised = load(path[key])
        smooth_top(raised, at[key], last=min(150, at[key][0] + raised.shape[1]))
        save(raised, path[key])
    save(body, path['bod'])
    save(arm, path['rhd'])


if __name__ == '__main__':
    main()
