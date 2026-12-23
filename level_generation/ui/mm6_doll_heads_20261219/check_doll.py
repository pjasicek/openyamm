"""Check a doll's layers before anyone looks at them: the defects the reviews of girla, girlb and girlc kept finding.

usage: python check_doll.py <character row> <layer dir> [--sheet out.png [--only check]] [--body-point X,Y]
       [--grow x0,y0,x1,y1 ...]

Composes the poses A (open hands), B (fist + raised left hand) and C (fist + closed left hand) as the engine does and
measures, each with a limit:
  outside   pixels of the masked layers outside the original silhouette (conform.score)       limit 0
  seam      pixels on the arm layers' top outline (elbow) that are darker or lighter than the
            skin above and below them (the dotted line), and near black rows there (dark rim);
            up to 3 px: a group that small was invisible on girlc's 4x zoom                    limit 3
  speck     dark pixels (groups up to 4) in the skin within 15 px of an arm joint (JOINTS)      limit 0
  step      tone step across the elbow: mean colour 3-6 px above the arm's top against 2-5 px
            below it (RGB distance; girla/girlb's accepted elbows: 16-18)                     limit 20
  grey      opaque, colourless mid-grey pixels within 3 px of the outline (Qwen's backdrop)     limit 0
  pinhole   half transparent pixels inside a layer (alpha < 200 with opaque on all 4 sides)    limit 0
  ghost     skin-coloured body pixels that pose A's open hand covers and B/C show (the hand
            painted into the hip)                                                              limit 0
  stairs    outline pixels where the composite's alpha differs from a smoothed outline, whole
            figure (the user asked for soft edges on legs and boots too, 2026-12-20)          limit 100
  gap       pixels next to the body that the arm layers hide in every pose and the body leaves
            empty: the background shines through there as a thin line once the game scales
            the doll (underlap.py fills them; the user saw it in game, 2026-12-21)             limit 0
  corner    sharp bends in the body layer's own outline between the arms' tops and the hip
            hand's bottom, 3 px or more from any arm layer: the outline turns by more than 25
            degrees both over 3 rows and over 6 rows on each side (a corner, not a curve). The
            user found two on girld's bust (2026-12-23): one the template's, one where a
            correction curve ended; stairs did not see them                                   limit 0
--grow names a box on the 350x756 canvas where the user let the outline grow past the original (girld's left
bust in poses B and C, 2026-12-23: the original outline cut its lower half off). Pixels outside the original
silhouette in such a box are reported as grown, without a limit; outside counts the rest.
The sheet marks every flagged pixel in red on 3x zooms of the poses, next to the clean picture.
Exit code 1 when any check is over its limit.
"""
import argparse
import warnings
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import conform
import fill_holes
import poses
import underlap

SIZE = (350, 756)
warnings.filterwarnings('ignore', 'All-NaN slice')
LIMITS = {'outside': 0, 'seam': 3, 'speck': 0, 'step': 20, 'grey': 0, 'pinhole': 0, 'ghost': 0, 'stairs': 100,
          'gap': 0, 'corner': 0}
FOREARMS = {'A': 'lho', 'B': 'lhu', 'C': 'lhd'}
# Where an arm layer's top meets the body: the forearms at the elbow, the other arm at the shoulder (A) or elbow (B, C).
JOINTS = (('A', 'lho'), ('B', 'lhu'), ('C', 'lhd'), ('A', 'rhd'), ('B', 'rhu'), ('C', 'rhu'))


def load(layer_dir, names):
    return {key: poses.layer(names, key, layer_dir) for key in names}


def place(image, point):
    canvas = Image.new('RGBA', SIZE)
    canvas.alpha_composite(image, (point[0] * 2, point[1] * 2))
    return np.asarray(canvas).astype(int)


def compose(placed, pose):
    canvas = Image.new('RGBA', SIZE, (52, 48, 44, 255))
    for key in ('bod',) + poses.POSES[pose]:
        canvas.alpha_composite(Image.fromarray(placed[key].astype(np.uint8), 'RGBA'))
    return np.asarray(canvas.convert('RGB')).astype(int)


def composite(placed, pose):
    """The pose's alpha (the most opaque layer per pixel) and its picture."""
    alpha = np.zeros(SIZE[::-1], int)
    for key in ('bod',) + poses.POSES[pose]:
        alpha = np.maximum(alpha, placed[key][..., 3])
    return alpha, compose(placed, pose)


def composite_holes(alpha):
    """Pixels the pose leaves half transparent (alpha < 200) with opaque pixels on all 4 sides: the background shows
    through where two layers meet."""
    opaque = alpha >= 200
    around = np.roll(opaque, 1, 0) & np.roll(opaque, -1, 0) & np.roll(opaque, 1, 1) & np.roll(opaque, -1, 1)
    return (alpha < 200) & around


def is_skin(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # gold trim (blue about half of red) is not skin (girlc's cuff above the arm toned the arm yellow)
    return (r > 120) & (r - b > 35) & (r >= g) & (g > b) & (g > 0.55 * r) & (b >= 0.52 * r)


def arm_top(arm_alpha, depth=12, body_alpha=None):
    """The arm layer's top outline where it meets the body: each column's first pixel, within --depth rows of the
    layer's top row (lower first pixels are the sides of the arm or the hand) and, given body_alpha, within 3 px of the
    body (the sword arm's top edge away from the body is no joint)."""
    top = np.zeros(arm_alpha.shape, bool)
    rows = np.nonzero(arm_alpha.any(1))[0]
    if not len(rows):
        return top
    for x in np.nonzero(arm_alpha.any(0))[0]:
        y = np.nonzero(arm_alpha[:, x])[0][0]
        if y <= rows[0] + depth:
            top[y, x] = True
    if body_alpha is not None:
        top &= ndimage.binary_dilation(body_alpha, iterations=3)
    return top


def seam_pixels(picture, arm_alpha, body_alpha=None):
    """Pixels within 2 px of the forearm's top outline, inside skin, that stand out against the pixels above and
    below."""
    top = arm_top(arm_alpha, body_alpha=body_alpha)
    band = ndimage.binary_dilation(top, iterations=2)
    grey = picture.mean(2)
    up, down = np.roll(grey, 1, 0), np.roll(grey, -1, 0)
    odd = ((grey < up - 6) & (grey < down - 6)) | ((grey > up + 6) & (grey > down + 6))
    skin = is_skin(picture) & is_skin(np.roll(picture, 1, 0)) & is_skin(np.roll(picture, -1, 0))
    # Single pixels on the outline are antialiasing, not a seam.
    inside = ndimage.binary_erosion(picture.sum(2) != 52 + 48 + 44, iterations=2)
    return clusters(band & odd & skin & inside), top


def dark_rim(picture, band):
    """Near black pixels in the elbow band next to skin (the body's upper arm ends in a dark row in the MM6 cut)."""
    skin = is_skin(picture)
    if not (band & skin).any():
        return np.zeros(band.shape, bool)
    level = np.median(picture[band & skin].mean(1))
    near_skin = ndimage.binary_dilation(skin, iterations=1)
    # Dark cloth is not the rim: girla's red dress, girlc's navy blouse (blue well above red).
    colourless = (picture.max(2) - picture.min(2) < 40) & (picture[..., 2] - picture[..., 0] < 12)
    # Nor is the mixed pixel between skin and navy cloth (a soft edge): it touches the cloth.
    cloth = (picture[..., 2] - picture[..., 0] >= 12) & (picture.mean(2) < 60)
    colourless &= ~ndimage.binary_dilation(cloth)
    return band & near_skin & ~skin & colourless & (picture.mean(2) < 0.6 * level) & (picture.sum(2) != 52 + 48 + 44)


def elbow_step(picture, top, arm_alpha, body_alpha):
    above, below = [], []
    for y, x in zip(*np.nonzero(top)):
        for k in range(3, 7):
            if y - k >= 0 and body_alpha[y - k, x] and not arm_alpha[y - k, x] and is_skin(picture[y - k, x]):
                above.append(picture[y - k, x])
        for k in range(2, 6):
            if y + k < SIZE[1] and arm_alpha[y + k, x] and is_skin(picture[y + k, x]):
                below.append(picture[y + k, x])
    if len(above) < 5 or len(below) < 5:
        return 0.0
    return float(np.linalg.norm(np.mean(above, 0) - np.mean(below, 0)))


def clusters(pixels, least=3):
    """Only groups of at least `least` touching pixels (a line or a patch, not a stray pixel)."""
    labels, count = ndimage.label(pixels, np.ones((3, 3)))
    sizes = ndimage.sum(pixels, labels, range(1, count + 1))
    return np.isin(labels, 1 + np.nonzero(sizes >= least)[0])


def skin_specks(picture, region, opaque):
    """Dark single pixels or tiny groups inside skin within `region` (the elbow joints), opaque (a soft outline is not
    a speck): non-skin groups of at most 4 pixels that touch no other non-skin pixels (the cuff's rim is not a speck),
    and skin pixels with 6 of 8 skin neighbours that are clearly darker than the skin's 5x5 median."""
    level = picture.mean(2)
    skin = is_skin(picture)
    background = picture.sum(2) == 52 + 48 + 44
    other = ~skin & ~background
    labels, count = ndimage.label(other, np.ones((3, 3)))
    sizes = ndimage.sum(other, labels, range(1, count + 1))
    lone = np.isin(labels, 1 + np.nonzero(sizes <= 4)[0])
    lone &= ndimage.binary_erosion(~background, iterations=1)
    skin_around = ndimage.convolve(skin.astype(int), np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]]), mode='constant')
    median = ndimage.generic_filter(np.where(skin, level, np.nan), np.nanmedian, size=5, mode='constant',
                                    cval=np.nan)
    darker = skin & (skin_around >= 6) & (level < np.nan_to_num(median, nan=0) - 25)
    return region & opaque & (lone | darker)


def grey_pixels(rgba):
    rgb, alpha = rgba[..., :3], rgba[..., 3]
    spread = rgb.max(2) - rgb.min(2)
    level = rgb.mean(2)
    grey = (alpha > 128) & (spread < 10) & (level > 70) & (level < 180)
    # Qwen's backdrop shows at the outline and between fingers; inside the art grey is metal or a highlight.
    grey &= ndimage.binary_dilation(alpha <= 128, iterations=3)
    # Single pixels in highlights are fine: only clusters of three or more count.
    labels, count = ndimage.label(grey)
    sizes = ndimage.sum(grey, labels, range(1, count + 1))
    return np.isin(labels, 1 + np.nonzero(sizes >= 3)[0])


def pinholes(alpha, most=60):
    opaque = alpha >= 250
    around = (np.roll(opaque, 1, 0) & np.roll(opaque, -1, 0) & np.roll(opaque, 1, 1) & np.roll(opaque, -1, 1))
    return ((alpha < 200) & around) | fill_holes.holes(alpha, most)


def stair_pixels(alpha):
    solid = alpha > 128
    smooth = ndimage.gaussian_filter(solid.astype(float), 1.5) > 0.5
    edge = solid ^ ndimage.binary_erosion(solid)
    return (solid ^ smooth) & ndimage.binary_dilation(edge, iterations=1)


def run_end(row, x, step):
    """Where a run's coverage ends, to a fraction of a pixel: x is its outermost pixel with alpha >= 128, step -1 for
    a left end and +1 for a right one. From the outermost fully opaque pixel the soft pixels outside add their alpha."""
    solid = x
    while row[solid] < 250 and 0 <= solid - step < len(row) and row[solid - step] >= 128:
        solid -= step
    edge = solid + (1 if step > 0 else 0)
    k = solid + step
    while 0 <= k < len(row) and 0 < row[k] < 250:
        edge += step * row[k] / 255
        k += step
    return edge


def outline_chains(alpha):
    """The left and right ends of every run of opaque pixels, row by row to a fraction of a pixel, linked from row to
    row into chains (an end continues the nearest end of the same side within 2.5 px in the row above)."""
    solid = alpha >= 128
    finished, running = [], []
    for y in range(alpha.shape[0]):
        step = np.diff(solid[y].astype(int))
        ends = [('left', x + 1, run_end(alpha[y], x + 1, -1)) for x in np.nonzero(step == 1)[0]]
        ends += [('right', x, run_end(alpha[y], x, 1)) for x in np.nonzero(step == -1)[0]]
        continued, used = [], set()
        for side, pixel, x in ends:
            near = [i for i, chain in enumerate(running)
                    if i not in used and chain['side'] == side and abs(chain['x'][-1] - x) <= 2.5]
            if near:
                i = min(near, key=lambda i: abs(running[i]['x'][-1] - x))
                used.add(i)
                running[i]['x'].append(x)
                running[i]['pixel'].append(pixel)
                continued.append(running[i])
            else:
                continued.append({'side': side, 'top': y, 'x': [x], 'pixel': [pixel]})
        finished += [chain for i, chain in enumerate(running) if i not in used]
        running = continued
    return finished + running


def outline_corners(alpha, limit=25):
    """(row, column) of each sharp bend: the outline's direction changes by more than limit degrees between the 3
    rows above and the 3 below, and between the 6 above and the 6 below."""
    found = []
    for chain in outline_chains(alpha):
        x = np.array(chain['x'])
        for i in range(6, len(x) - 6):
            turns = [np.degrees(np.arctan2(x[i + k] - x[i], k) - np.arctan2(x[i] - x[i - k], k)) for k in (3, 6)]
            if min(abs(v) for v in turns) > limit and turns[0] * turns[1] > 0:
                found.append((chain['top'] + i, chain['pixel'][i]))
    return found


def body_corners(placed, pose):
    """Sharp bends of the body layer's visible outline in the pose, between the arm layers' highest row and the hip
    hand's lowest, 3 px or more from every arm layer (where arm meets body, or at fingers, a corner is meant)."""
    arms = np.logical_or.reduce([placed[key][..., 3] > 0 for key in poses.POSES[pose]])
    alpha, _ = composite(placed, pose)
    rows = np.nonzero(np.logical_or.reduce([placed[key][..., 3] > 0 for key in ('rhd', 'rhu', 'lhd', 'lhu')]).any(1))[0]
    bottom = np.nonzero((placed['lho'][..., 3] > 0).any(1))[0][-1]
    near_arm = ndimage.binary_dilation(arms, iterations=3)
    corners = np.zeros(alpha.shape, bool)
    for y, x in outline_corners(alpha):
        if rows[0] <= y <= bottom and not near_arm[y, x] and placed['bod'][y, x, 3] > 0:
            corners[y, x] = True
    return corners


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--sheet')
    parser.add_argument('--body-point')
    parser.add_argument('--only', help='sheet: only this check')
    parser.add_argument('--grow', action='append', default=[], help='x0,y0,x1,y1: canvas box allowed to grow')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = (tuple(int(v) for v in args.body_point.split(',')) if args.body_point
                        else conform.original_points(args.row))
    points = poses.geometry(args.row)
    layers = load(args.layer_dir, names)
    placed = {key: place(layers[key], points[key]) for key in names}

    marks = {}  # (check, pose) -> flagged pixels

    def mark(check, pose, pixels):
        marks[(check, pose)] = marks.get((check, pose), np.zeros(SIZE[::-1], bool)) | pixels

    results = {}
    target = conform.silhouette(args.row, conform.original, poses.BODY_POINT)
    for pose in target:  # the original's own pinholes (girlc's 2x2 between thumb and fingers) may be closed: enclosed,
        # nothing drawn over the doll can leave them showing
        enclosed = ndimage.binary_fill_holes(target[pose]) & ~target[pose]
        labels, count = ndimage.label(enclosed)
        sizes = ndimage.sum(enclosed, labels, range(1, count + 1))
        target[pose] = target[pose] | np.isin(labels, 1 + np.nonzero(np.asarray(sizes) <= 16)[0])
    actual = conform.silhouette(args.row, lambda a: Image.open(f'{args.layer_dir}/{a}.png').convert('RGBA')
                                if (__import__('pathlib').Path(args.layer_dir) / f'{a}.png').exists()
                                else conform.original(a), poses.BODY_POINT)
    allowed = np.zeros(SIZE[::-1], bool)
    for box in args.grow:
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        allowed[y0:y1, x0:x1] = True
    results['outside'] = sum(int((actual[m] & ~target[m] & ~allowed).sum()) for m in target)
    grown = {m: int((actual[m] & ~target[m] & allowed).sum()) for m in target}
    mark('outside', 'A', actual['empty_hand'] & ~target['empty_hand'] & ~allowed)
    mark('outside', 'B', actual['weapon'] & ~target['weapon'] & ~allowed)

    body_alpha = placed['bod'][..., 3] > 128
    seam_total, steps = 0, []
    pictures = {pose: compose(placed, pose) for pose in 'ABC'}
    for pose, key in JOINTS:
        arm_alpha = placed[key][..., 3] > 128
        seam, top = seam_pixels(pictures[pose], arm_alpha, body_alpha)
        seam |= clusters(dark_rim(pictures[pose], ndimage.binary_dilation(top, np.ones((7, 3)))) & body_alpha)
        seam_total += int(seam.sum())
        mark('seam', pose, seam)
        steps.append(elbow_step(pictures[pose], top, arm_alpha, body_alpha))
    results['seam'] = seam_total
    speck_total = 0
    for pose in 'ABC':
        region = np.logical_or.reduce([ndimage.binary_dilation(arm_top(placed[key][..., 3] > 128,
                                                                       body_alpha=body_alpha),
                                                               iterations=15)
                                       for p, key in JOINTS if p == pose])
        opaque = np.logical_or.reduce([placed[k][..., 3] >= 200 for k in ('bod',) + poses.POSES[pose]])
        specks = skin_specks(pictures[pose], region, opaque)
        speck_total = max(speck_total, int(specks.sum()))
        mark('speck', pose, specks)
    results['speck'] = speck_total
    results['step'] = round(max(steps), 1)

    grey_total, hole_total = 0, 0
    for key in set(names):
        grey, holes = grey_pixels(placed[key]), pinholes(placed[key][..., 3], 60 if key == 'bod' else 4)
        # Gaps the original piece has too (between fingers, between hair strands) are meant.
        original = conform.original(names[key])
        if original.size == layers[key].size:
            holes &= place(original, points[key])[..., 3] > 128
        grey_total += int(grey.sum())
        hole_total += int(holes.sum())
        for pose in 'ABC':
            if key == 'bod' or key in poses.POSES[pose]:
                mark('grey', pose, grey)
                mark('pinhole', pose, holes)
    for pose in 'ABC':
        holes = composite_holes(composite(placed, pose)[0])
        hole_total += int(holes.sum())
        mark('pinhole', pose, holes)
    results['grey'], results['pinhole'] = grey_total, hole_total

    hidden_by_hand = placed['lho'][..., 3] > 128
    ghost = 0
    for pose in 'BC':
        shown = hidden_by_hand & body_alpha
        for key in poses.POSES[pose]:
            shown &= placed[key][..., 3] <= 128
        skin = clusters(shown & is_skin(pictures[pose]), 6)
        ghost += int(skin.sum())
        mark('ghost', pose, skin)
    results['ghost'] = ghost

    gap = underlap.missing(args.row, args.layer_dir)[0]
    results['gap'] = int(gap.sum())
    mark('gap', 'C', gap)

    stairs = 0
    for pose in 'ABC':
        alpha = np.zeros(SIZE[::-1], int)
        for key in ('bod',) + poses.POSES[pose]:
            alpha = np.maximum(alpha, placed[key][..., 3])
        s = stair_pixels(alpha)
        stairs = max(stairs, int(s.sum()))
        mark('stairs', pose, s)
    results['stairs'] = stairs

    corner_total = 0
    for pose in 'ABC':
        corners = body_corners(placed, pose)
        corner_total += int(corners.sum())
        mark('corner', pose, ndimage.binary_dilation(corners, iterations=1))
    results['corner'] = corner_total

    failed = [k for k, v in results.items() if v > LIMITS[k]]
    for key, value in results.items():
        print(f'{key:8} {value:>7} (limit {LIMITS[key]}) {"FAIL" if key in failed else "ok"}')
    if args.grow:
        print('grown   ', ', '.join(f'{m} {n}' for m, n in grown.items()), '(--grow, no limit)')
    if args.sheet:
        crops = []
        for (check, pose), pixels in sorted(marks.items()):
            if args.only and check != args.only:
                continue
            labels, count = ndimage.label(ndimage.binary_dilation(pixels, iterations=6))
            sizes = ndimage.sum(pixels, labels, range(1, count + 1))
            centres = ndimage.center_of_mass(pixels, labels, range(1, count + 1))
            # The biggest places first.
            for size, centre in sorted(zip(sizes, centres), key=lambda item: -item[0]):
                if len([c for c in crops if c[0] == check]) >= 6:
                    break
                cy, cx = (int(v) for v in centre)
                box = (max(cx - 24, 0), max(cy - 24, 0), max(cx - 24, 0) + 48, max(cy - 24, 0) + 48)
                clean = Image.fromarray(pictures[pose].astype(np.uint8)).crop(box)
                flagged = pictures[pose].copy()
                flagged[pixels] = (255, 0, 0)
                crops.append((check, pose, cx, cy, clean, Image.fromarray(flagged.astype(np.uint8)).crop(box)))
        zoom, width = 5, 48 * 5
        sheet = Image.new('RGB', (4 * (2 * width + 24), max(1, (len(crops) + 3) // 4) * (width + 24)), (0, 0, 0))
        draw = ImageDraw.Draw(sheet)
        for i, (check, pose, cx, cy, clean, flagged) in enumerate(crops):
            x, y = (i % 4) * (2 * width + 24), (i // 4) * (width + 24)
            draw.text((x + 4, y + 4), f'{check} pose {pose} at {cx},{cy}', fill=(255, 255, 255))
            sheet.paste(clean.resize((width, width), Image.NEAREST), (x, y + 20))
            sheet.paste(flagged.resize((width, width), Image.NEAREST), (x + width + 4, y + 20))
        sheet.save(args.sheet)
        print(f'sheet: {len(crops)} flagged places')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
