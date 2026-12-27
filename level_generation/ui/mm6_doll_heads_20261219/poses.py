"""Whole-doll passes: the body with its arm layers in the three arm poses, and the layers cut back out.

    python poses.py compose <character row> <layer dir> <work dir>   # in_pose{A,B,C}.png + poses.json
    python poses.py cut <character row> <layer dir> <work dir> <out dir> [--head-rows N] [--suffix S] [--beside-arm N]
        [--skin-seams]   # repair grey seams only where skin surrounds them (the men's leather and mail)
        [--taper x0,x1,row0,row1,row2]   # fade hair ending in a straight line inside that body box
    --body-point x,y (both commands): the body origin of <layer dir>'s body, when character_data.txt already has
    the origin of a later, taller body (extend_top.py); girla's 594-row layers are 60,47

compose places the layers of <layer dir> (falling back to the installed ones) as the engine does (body at the
character row's body point, arms at the doll type's hand points; x2 pixels, points x2), on grey 128, cropped to
the figure and scaled 3x. Run Qwen on each in_pose<P>.png into qwen_pose<P><suffix>.png with --denoise below 1.
An RGBA qwen_pose file brings its own silhouette in its alpha; an RGB one is cut where it is grey 128.
cut takes every layer's colours from the pose it shows in, inside that layer's own alpha (so equipment pictures
and the joins still fit). The body comes from pose A, where an arm hides it from B, then C; its top --head-rows
rows stay those of <layer dir> (the head pass), blended over 10 rows.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'tools' / 'mm9_import_discovery'))
import render_paperdoll_equipment_preview as rp  # noqa: E402

TABLES = REPO / 'assets_dev' / 'engine' / 'data_tables'
ICONS = REPO / 'assets_dev' / 'engine' / 'icons_x2'
POSES = {'A': ('rhd', 'lho'), 'B': ('rhu', 'rhb', 'lhu'), 'C': ('rhu', 'rhb', 'lhd')}
SCALE = 3
GREY = 128


BODY_POINT = None  # --body-point x,y: the body origin of the layers worked on, when the table already has a new one


def assets(row):
    """Layer key -> asset name of the character row (one asset can serve two keys, e.g. a male lho and lhu)."""
    doll = rp.read_character_dolls(TABLES / 'character_data.txt')[row]
    return {'bod': doll.body_asset, 'rhd': doll.right_hand_open_asset, 'rhu': doll.right_hand_hold_asset,
            'rhb': doll.right_hand_fingers_asset, 'lho': doll.left_hand_open_asset,
            'lhd': doll.left_hand_closed_asset, 'lhu': doll.left_hand_hold_asset}


def geometry(row):
    doll = rp.read_character_dolls(TABLES / 'character_data.txt')[row]
    dt = rp.read_doll_types(TABLES / 'doll_types.txt')[doll.doll_type]
    return {'bod': BODY_POINT or (doll.body_x, doll.body_y), 'rhd': dt.right_hand_open, 'rhu': dt.right_hand_closed,
            'rhb': dt.right_hand_fingers, 'lho': dt.left_hand_fingers, 'lhd': dt.left_hand_closed,
            'lhu': dt.left_hand_open}


def layer(names, name, layer_dir):
    for folder in (Path(layer_dir), ICONS):
        path = folder / f'{names[name]}.png'
        if path.exists():
            return Image.open(path).convert('RGBA')
    raise FileNotFoundError(f'{names[name]}.png')


def placed(image, point, size):
    canvas = Image.new('RGBA', size)
    canvas.alpha_composite(image, (point[0] * 2, point[1] * 2))
    return canvas


def compose(row, layer_dir, work):
    set_id = assets(row)
    points = geometry(row)
    size = (350, 756)
    boxes = {}
    for pose, names in POSES.items():
        canvas = placed(layer(set_id, 'bod', layer_dir), points['bod'], size)
        for name in names:
            canvas.alpha_composite(placed(layer(set_id, name, layer_dir), points[name], size))
        box = canvas.getbbox()
        width, height = (box[2] - box[0]) * SCALE, (box[3] - box[1]) * SCALE
        grey = Image.new('RGBA', canvas.size, (GREY, GREY, GREY, 255))
        grey.alpha_composite(canvas)
        big = grey.crop(box).convert('RGB').resize((width, height), Image.LANCZOS)
        padded = Image.new('RGB', ((width + 15) // 16 * 16, (height + 15) // 16 * 16), (GREY, GREY, GREY))
        padded.paste(big, (0, 0))
        padded.save(os.path.join(work, f'in_pose{pose}.png'))
        boxes[pose] = box
    with open(os.path.join(work, 'poses.json'), 'w') as stream:
        json.dump(boxes, stream)


def taper_hair(rgba, box):
    """Let hair that ends in a straight line (the head pass's cut) run out in tips of uneven length.

    box is x0,x1,row0,row1,row2 in body pixels: the tips end around row1 (+-6 rows per column), fading over 22 rows,
    and nothing of the hair is left below row2. Hair is what is neither skin nor red cloth.
    """
    x0, x1, row0, row1, row2 = box
    out = rgba.copy()
    part = out[row0:row2, x0:x1]
    r, g, b = (part[..., i] for i in range(3))
    gr, br = g / np.maximum(r, 1), b / np.maximum(r, 1)
    skin = (r > 110) & (gr > 0.6) & (gr < 0.85) & (br > 0.45)
    hair = ~skin & (gr >= 0.45) & (part[..., 3] > 0)
    hair = ndimage.binary_opening(ndimage.binary_closing(hair, iterations=1), iterations=1)
    hair = ndimage.gaussian_filter(hair.astype(np.float64), 0.8)
    noise = ndimage.gaussian_filter1d(np.random.default_rng(7).normal(size=x1 - x0), 1.5)
    ends = row1 + 6 * noise / max(np.abs(noise).max(), 1e-6)
    rows = np.arange(row0, row2)[:, None]
    ramp = np.clip((ends[None, :] - rows) / 22.0, 0, 1)
    part[..., 3] = part[..., 3] * (1 - hair * (1 - ramp))
    return out


def defringe(rgba):
    """The outermost pixel ring takes the colour from one pixel further in (Qwen paints a light rim on grey)."""
    out = rgba.copy()
    inner = ndimage.binary_erosion(out[..., 3] > 200, iterations=1)
    if not inner.any():
        return out
    ring = (out[..., 3] > 0) & ~inner
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    out[..., :3][ring] = out[..., :3][iy[ring], ix[ring]]
    return out


def cut(row, layer_dir, work, out, head_rows, suffix, taper=None, beside_arm=0, skin_seams=False):
    set_id = assets(row)
    points = geometry(row)
    with open(os.path.join(work, 'poses.json')) as stream:
        boxes = json.load(stream)
    paintings = {}
    coverages = {}
    for pose, box in boxes.items():
        width, height = box[2] - box[0], box[3] - box[1]
        qwen = Image.open(os.path.join(work, f'qwen_pose{pose}{suffix}.png'))
        if qwen.mode == 'RGBA':
            # The painting brings its own silhouette (the men's grey chain mail and silver shoes are no backdrop).
            alpha = np.asarray(qwen.crop((0, 0, width * SCALE, height * SCALE)))[..., 3] / 255
            # Its transparent pixels still hold Qwen's backdrop; the downscale would mix that grey into the edges
            # and finger gaps, so they take the nearest painted colour first.
            colours = np.asarray(qwen.convert('RGB').crop((0, 0, width * SCALE, height * SCALE)))
            _, (iy, ix) = ndimage.distance_transform_edt(alpha < 0.5, return_indices=True)
            big = Image.fromarray(colours[iy, ix])
            coverage = alpha.reshape(height, SCALE, width, SCALE).mean(axis=(1, 3))
        else:
            big = qwen.convert('RGB').crop((0, 0, width * SCALE, height * SCALE))
            grey = np.abs(np.asarray(big).astype(np.float64) - GREY).max(axis=2) < 14
            # Qwen keeps the old seams between layers as thin greyish lines; inside the figure they are no background.
            figure = ndimage.binary_closing(~grey, iterations=3) | ~grey
            coverage = figure.reshape(height, SCALE, width, SCALE).mean(axis=(1, 3))
        small = np.asarray(big.resize((width, height), Image.LANCZOS)).astype(np.float64)
        # Where the original's stepped edge sticks out past Qwen's figure, take the nearest painted colour.
        _, (iy, ix) = ndimage.distance_transform_edt(coverage < 0.99, return_indices=True)
        canvas = np.zeros((756, 350, 3))
        canvas[box[1]:box[3], box[0]:box[2]] = small[iy, ix]
        paintings[pose] = canvas
        cover = np.zeros((756, 350))
        cover[box[1]:box[3], box[0]:box[2]] = coverage
        coverages[pose] = cover

    def visible(pose, name):
        """Where layer <name> shows in <pose>: its alpha minus what later layers cover."""
        names = ['bod'] + list(POSES[pose])
        mask = np.asarray(placed(layer(set_id, name, layer_dir), points[name], (350, 756)))[..., 3] > 0
        for later in names[names.index(name) + 1:]:
            mask &= np.asarray(placed(layer(set_id, later, layer_dir), points[later], (350, 756)))[..., 3] == 0
        return mask

    os.makedirs(out, exist_ok=True)
    written = set()
    for name in ['bod', 'rhd', 'lho', 'rhu', 'rhb', 'lhu', 'lhd']:
        if set_id[name] in written:
            continue
        written.add(set_id[name])
        source = layer(set_id, name, layer_dir)
        result = np.asarray(source).astype(np.float64).copy()
        x0, y0 = points[name][0] * 2, points[name][1] * 2
        h, w = result.shape[:2]
        filled = np.zeros((h, w), bool)
        # The body takes pose A's colours everywhere, also under the arms (there pose A shows the arm's skin, which
        # suits the arm layer's soft edge); only where it shows in pose A does its alpha follow Qwen's figure.
        for pose in ['A'] if name == 'bod' else [p for p in 'ABC' if name in POSES[p]]:
            mask = visible(pose, name)[y0:y0 + h, x0:x0 + w] & ~filled
            if name == 'bod':
                result[..., :3] = paintings['A'][y0:y0 + h, x0:x0 + w]
                # Where pose A's arm hides the body (the hand on the hip) but pose B or C shows it, pose A painted
                # the arm there: take B's or C's colours, eased in over a few px so no seam shows.
                shown_a = visible('A', 'bod')[y0:y0 + h, x0:x0 + w]
                for other in 'BC':
                    if other not in boxes:
                        continue
                    only = visible(other, 'bod')[y0:y0 + h, x0:x0 + w] & ~shown_a
                    # eased in from the body pose A shows only: a narrow strip along the outline (maleb's vest edge
                    # beside the raised arm) would otherwise keep pose A's arm colours
                    weight = (np.clip(ndimage.distance_transform_edt(~shown_a) / 3, 0, 1) * only)[..., None]
                    result[..., :3] = result[..., :3] * (1 - weight) + paintings[other][y0:y0 + h, x0:x0 + w] * weight
                    shown_a = shown_a | only
                if beside_arm and 'C' in boxes:
                    # Qwen paints the arms a little off MMerge's: pose A's hanging arm wider than the rhd layer
                    # (the excess lies on the body), pose C's upper arm along the side where MMerge has the vest
                    # edge; once B and C raise the arm both stay as a thin skin strip. Within beside_arm px of the
                    # hanging arm the body keeps MMerge's own colours there (maleb's dark vest edge): they fit A,
                    # where the arm keeps MMerge's width, and C.
                    arm = np.asarray(placed(layer(set_id, 'rhd', layer_dir), points['rhd'], (350, 756)))[..., 3] > 0
                    arm = arm[y0:y0 + h, x0:x0 + w]
                    seen_a = visible('A', 'bod')[y0:y0 + h, x0:x0 + w]
                    seen_c = visible('C', 'bod')[y0:y0 + h, x0:x0 + w]
                    near = np.clip(1 - ndimage.distance_transform_edt(~arm) / beside_arm, 0, 1) * seen_a * seen_c
                    under = arm & seen_c & ~seen_a
                    near_under = np.clip((beside_arm - ndimage.distance_transform_edt(~seen_a)) / 2, 0, 1) * under
                    weight = np.maximum(near * ~arm, near_under)
                    weight = weight[..., None]
                    original = np.asarray(source).astype(np.float64)[..., :3]
                    result[..., :3] = result[..., :3] * (1 - weight) + original * weight
            else:
                result[..., :3][mask] = paintings[pose][y0:y0 + h, x0:x0 + w][mask]
            # Where Qwen drew the figure narrower, the layer follows its soft edge; it never grows past the
            # original alpha, so equipment pictures still cover it.
            others = np.zeros((756, 350), bool)
            for other in ['bod'] + list(POSES[pose]):
                if other != name:
                    others |= np.asarray(placed(layer(set_id, other, layer_dir), points[other], (350, 756)))[..., 3] > 0
            joint = ndimage.binary_dilation(others, iterations=3)[y0:y0 + h, x0:x0 + w]
            cover = coverages[pose][y0:y0 + h, x0:x0 + w]
            result[..., 3][mask] *= cover[mask]
            # The original layers end in a half-transparent row where they meet (the background shows as a line).
            closing = joint & mask & (result[..., 3] > 0) & (cover > 0.5)
            result[..., 3][closing] = 255
            spread = result[..., :3].max(axis=2) - result[..., :3].min(axis=2)
            seam = joint & mask & (spread < 30)
            if skin_seams:
                # Only a grey line in skin is a seam: dark leather and grey mail are colourless too, and took the
                # nearest coloured pixel in flat patches (maleb's bracers and vest edge).
                r, g, b = (result[..., k] for k in range(3))
                skin = (r > 110) & (r - b > 35) & (r > g) & (g > b) & (result[..., 3] > 0)
                seam &= ndimage.uniform_filter(skin * 1.0, 7) > 0.5
            if seam.any():
                _, (iy, ix) = ndimage.distance_transform_edt(seam | (result[..., 3] < 200), return_indices=True)
                result[..., :3][seam] = result[..., :3][iy[seam], ix[seam]]
            filled |= mask
        if name == 'bod':
            original = np.asarray(source).astype(np.float64)
            t = np.clip((np.arange(h) - head_rows) / 10, 0, 1)[:, None, None]
            result = original * (1 - t) + result * t
            if taper:
                result = taper_hair(result, taper)
        result = defringe(result)
        print(name, 'painted', int(filled.sum()), 'of', int((result[..., 3] > 0).sum()))
        Image.fromarray(result.round().clip(0, 255).astype(np.uint8), 'RGBA').save(
            os.path.join(out, f'{set_id[name]}.png'))


def main():
    args = sys.argv[1:]
    global BODY_POINT
    head_rows, suffix, taper = 130, '', None
    if '--body-point' in args:
        i = args.index('--body-point'); BODY_POINT = tuple(int(v) for v in args[i + 1].split(',')); del args[i:i + 2]
    if '--taper' in args:
        i = args.index('--taper'); taper = [int(v) for v in args[i + 1].split(',')]; del args[i:i + 2]
    if '--head-rows' in args:
        i = args.index('--head-rows'); head_rows = int(args[i + 1]); del args[i:i + 2]
    if '--suffix' in args:
        i = args.index('--suffix'); suffix = args[i + 1]; del args[i:i + 2]
    beside_arm = 0
    if '--beside-arm' in args:
        i = args.index('--beside-arm'); beside_arm = int(args[i + 1]); del args[i:i + 2]
    skin_seams = '--skin-seams' in args
    if skin_seams:
        args.remove('--skin-seams')
    if args[0] == 'compose':
        compose(int(args[1]), args[2], args[3])
    elif args[0] == 'cut':
        cut(int(args[1]), args[2], args[3], args[4], head_rows, suffix, taper, beside_arm, skin_seams)


if __name__ == '__main__':
    main()
