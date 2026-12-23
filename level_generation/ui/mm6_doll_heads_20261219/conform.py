"""Bring new doll layers back to the original pieces' geometry: size, table offsets and the exact alpha.

    python conform.py fit <character row> <new layer dir> <out dir> [--pad 24]
    python conform.py smooth <character row> <layer dir> <out dir>
    python conform.py score <character row> <layer dir>

The fitting bench (tools/pc_art/build.py) checks the published masks against the installed layers at the table's
offsets, and all equipment art is fitted to them, so every piece keeps its original size, position and alpha
(nonzero exactly where the original was). fit takes the colours of <new layer dir> (whose body may carry --pad
extra rows on top), drops the padding, takes each original layer's alpha from git main (opaque where it meets
another layer), and fills pixels that the new art left bare with the nearest painted colour. score prints the
silhouette match the bench reports (visible pixels in common / visible in either) for the empty-hand and weapon
masks, against the original layers.
"""
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import poses

REPO = poses.REPO
# The original pieces: the last commit before this project's dolls were installed (main has them since PR #228).
BASE = '57ca766bf1'


def original(asset):
    data = subprocess.run(['git', 'show', f'{BASE}:assets_dev/engine/icons_x2/{asset}.png'], cwd=REPO,
                          capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(data)).convert('RGBA')


def original_points(row):
    table = subprocess.run(['git', 'show', f'{BASE}:assets_dev/engine/data_tables/character_data.txt'], cwd=REPO,
                           capture_output=True, check=True).stdout.decode('utf-8')
    for line in table.splitlines():
        cells = line.split('\t')
        if cells[0] == str(row):
            return int(cells[6]), -int(cells[7])
    raise KeyError(row)


def join_zones(row):
    """Per asset: its pixels within 3 of another layer of a pose it shows in, away from the pose's outline. The
    originals end in half-transparent rows there, which show the background as a line; the alpha goes to 255 (the
    support, which the masks measure, stays the same)."""
    names = poses.assets(row)
    poses.BODY_POINT = original_points(row)
    points = poses.geometry(row)
    placed = {key: np.asarray(poses.placed(original(names[key]), points[key], (350, 756)))[..., 3] > 0
              for key in names}
    zones = {asset: None for asset in names.values()}
    for keys in poses.POSES.values():
        keys = ('bod',) + keys
        for key in keys:
            others = np.logical_or.reduce([placed[k] for k in keys if names[k] != names[key]])
            near = ndimage.binary_dilation(others, iterations=3)
            # but not on the pose's outline: an edge facing the backdrop is smoothed even beside another layer (the
            # hand on the hip, the arm leaving the chest), or the mask's stairs stay there; a narrow slit of backdrop
            # (between the hanging forearm and the hip) is no outline, smoothing there opens holes
            backdrop = ndimage.binary_opening(~np.logical_or.reduce([placed[k] for k in keys]), iterations=3)
            near &= ~ndimage.binary_dilation(backdrop, iterations=2)
            x, y = points[key][0] * 2, points[key][1] * 2
            h, w = np.asarray(original(names[key])).shape[:2]
            zone = near[y:y + h, x:x + w]
            zones[names[key]] = zone if zones[names[key]] is None else zones[names[key]] | zone
    return zones


def fit(row, new_dir, out, pad):
    names = poses.assets(row)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    joints = join_zones(row)
    for asset in sorted(set(names.values())):
        old = np.asarray(original(asset)).astype(np.float64)
        new = np.asarray(Image.open(Path(new_dir) / f'{asset}.png').convert('RGBA')).astype(np.float64)
        if asset == names['bod'] and new.shape[0] == old.shape[0] + pad:
            new = new[pad:]
        assert new.shape == old.shape, (asset, new.shape, old.shape)
        painted = new[..., 3] >= 200
        _, (iy, ix) = ndimage.distance_transform_edt(~painted, return_indices=True)
        bare = (old[..., 3] > 0) & ~painted
        colour = new[..., :3].copy()
        colour[bare] = new[..., :3][iy[bare], ix[bare]]
        alpha = old[..., 3].copy()
        alpha[joints[asset] & (alpha > 0)] = 255
        result = np.dstack([colour, alpha])
        result[old[..., 3] == 0] = 0
        print(asset, 'bare px filled', int(bare.sum()))
        Image.fromarray(result.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / f'{asset}.png')


def smooth_alpha(alpha, sigma=1.5, factor=4, level=190):
    """The outline as a smooth curve: supersample, blur, threshold at `level`, box down to coverage (0-255)."""
    h, w = alpha.shape
    big = np.asarray(Image.fromarray(alpha).resize((w * factor, h * factor), Image.Resampling.BILINEAR), float)
    inside = ndimage.gaussian_filter(big, sigma * factor) >= level
    return (inside.reshape(h, factor, w, factor).mean(axis=(1, 3)) * 255).round().astype(np.uint8)


def unwave(alpha, sigma=4, level=136, depth=2.5):
    """Shave the outline's shallow bumps (the 1x original's wobbles, doubled at x2) down to a long smooth curve: a blur
    of `sigma` px thresholded at `level` cuts what sticks out, but nowhere deeper than `depth` px, so fingers, hair ends
    and corners (deep under the blur) keep their shape. Only cuts, nothing is added."""
    wide = smooth_alpha(alpha, sigma, level=level)
    cut = (alpha >= 128) & (wide < 128)
    kept = wide >= 128
    if not kept.any():
        return alpha
    distance = ndimage.distance_transform_edt(~kept)
    protect = ndimage.binary_dilation(cut & (distance > depth), iterations=3)
    return np.where(protect, alpha, np.minimum(alpha, wide)).astype(np.uint8)


def smooth(row, layer_dir, out):
    """Cut each layer's stair-stepped outline down to a smooth curve just inside it (nothing is added outside, so
    equipment still covers the doll); within 3 px of another layer of its poses the alpha stays, or the join opens."""
    names = poses.assets(row)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    joints = join_zones(row)
    for asset in sorted(set(names.values())):
        pixels = np.asarray(Image.open(Path(layer_dir) / f'{asset}.png').convert('RGBA')).copy()
        alpha = pixels[..., 3]
        smoothed = np.minimum(unwave(alpha), smooth_alpha(alpha))
        zone = np.zeros(alpha.shape, bool)  # a layer may have grown (girlc's fist): the joins stay where they were
        h, w = min(alpha.shape[0], joints[asset].shape[0]), min(alpha.shape[1], joints[asset].shape[1])
        zone[:h, :w] = joints[asset][:h, :w]
        keep = ndimage.binary_dilation(zone, iterations=1)
        result = np.where(keep, alpha, smoothed)
        print(asset, 'alpha lowered px', int((result < alpha).sum()))
        pixels[..., 3] = result
        pixels[result == 0] = 0
        Image.fromarray(pixels, 'RGBA').save(out / f'{asset}.png')


def soften_rim(image, width=4, sigma=1.2):
    """The outer `width` px are colours nearest-filled in blocks (the new art ended inside the outline), which read
    as stairs along the edge: there they become a blur of the painted pixels around them."""
    solid = image[..., 3] > 0
    rim = solid & (ndimage.distance_transform_edt(solid) <= width)
    weight = ndimage.gaussian_filter(solid.astype(float), sigma)
    for c in range(3):
        blurred = ndimage.gaussian_filter(image[..., c] * solid.astype(float), sigma) / np.maximum(weight, 1e-6)
        image[..., c][rim] = np.round(blurred[rim]).clip(0, 255).astype(np.uint8)


def smooth_poses(row, layer_dir, out):
    """Smooth the outline each pose shows (body and arms drawn together), so the elbow and the step where an arm
    leaves the body are smoothed too: every layer's alpha is cut to the smoothed outline of each pose it is in.
    Nothing is added outside the native outline."""
    names = poses.assets(row)
    poses.BODY_POINT = original_points(row)
    points = poses.geometry(row)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    images = {asset: np.asarray(Image.open(Path(layer_dir) / f'{asset}.png').convert('RGBA')).copy()
              for asset in set(names.values())}
    limit = {asset: image[..., 3].copy() for asset, image in images.items()}
    # Arms and hands are skin: grey there is Qwen's backdrop painted over the fingers; it takes the nearest skin
    # colour, a little darker (the shade between fingers)
    for asset, image in images.items():
        if asset != names['bod']:
            rgb = image[..., :3].astype(int)
            warm = rgb[..., 0] - rgb[..., 2]
            grey = (image[..., 3] > 0) & (warm < 35) & (rgb[..., 0] > 80)
            grey |= ndimage.binary_dilation(grey, iterations=1) & (warm < 45) & (image[..., 3] > 0)
            if grey.any():
                skin = (image[..., 3] > 0) & ~grey
                _, (iy, ix) = ndimage.distance_transform_edt(~skin, return_indices=True)
                image[..., :3][grey] = (image[..., :3][iy[grey], ix[grey]] * 0.85).astype(np.uint8)
            print(asset, 'grey px recoloured', int(grey.sum()))
    # Where a layer's edge faces the backdrop (or another opaque layer) in every pose it is in, not a seam, it is also
    # smoothed on its own: in a narrow gap (forearm and hip) the pose's blurred outline stays solid and cuts nothing.
    open_edge = {asset: None for asset in images}
    for keys in poses.POSES.values():
        keys = ('bod',) + keys
        canvas = Image.new('RGBA', (350, 756))
        for key in keys:
            canvas.alpha_composite(Image.fromarray(images[names[key]], 'RGBA'),
                                   (points[key][0] * 2, points[key][1] * 2))
        near = ndimage.binary_dilation(np.asarray(canvas)[..., 3] == 0, iterations=3)
        for key in keys:
            asset = names[key]
            x, y = points[key][0] * 2, points[key][1] * 2
            h, w = limit[asset].shape
            # an opaque layer of the same pose over or under the pixel hides a cut there
            others = Image.new('RGBA', (350, 756))
            for other in keys:
                if names[other] != asset:
                    others.alpha_composite(Image.fromarray(images[names[other]], 'RGBA'),
                                           (points[other][0] * 2, points[other][1] * 2))
            covered = np.asarray(others)[..., 3] == 255
            zone = (near | covered)[y:y + h, x:x + w]
            open_edge[asset] = zone if open_edge[asset] is None else open_edge[asset] & zone
    for asset, image in images.items():
        own = np.minimum(image[..., 3], smooth_alpha(image[..., 3].copy(), sigma=2.5, level=170))
        limit[asset] = np.where(open_edge[asset], own, limit[asset])
    for keys in poses.POSES.values():
        keys = ('bod',) + keys
        canvas = Image.new('RGBA', (350, 756))
        for key in keys:
            canvas.alpha_composite(Image.fromarray(images[names[key]], 'RGBA'),
                                   (points[key][0] * 2, points[key][1] * 2))
        smoothed = smooth_alpha(np.asarray(canvas)[..., 3].copy(), sigma=2.5, level=170)
        # Where a seam between two layers reaches the outline (the elbow), the two outlines meet with a kink:
        # within 10 px of that spot the outline is smoothed more widely.
        placed = {}
        for key in keys:
            mask = np.zeros((756, 350), bool)
            x, y = points[key][0] * 2, points[key][1] * 2
            h, w = limit[names[key]].shape
            mask[y:y + h, x:x + w] = images[names[key]][..., 3] > 0
            placed[names[key]] = placed.get(names[key], False) | mask
        grown = {asset: ndimage.binary_dilation(mask, iterations=1) for asset, mask in placed.items()}
        seam = np.zeros((756, 350), bool)
        for a in grown:
            for b in grown:
                if a < b:
                    seam |= grown[a] & grown[b]
        seam &= ndimage.binary_dilation(np.asarray(canvas)[..., 3] == 0, iterations=3)
        region = ndimage.binary_dilation(seam, iterations=10)
        wide = smooth_alpha(np.asarray(canvas)[..., 3].copy(), sigma=5.0, level=170)
        smoothed = np.where(region, np.minimum(smoothed, wide), smoothed)
        for key in keys:
            asset = names[key]
            x, y = points[key][0] * 2, points[key][1] * 2
            h, w = limit[asset].shape
            limit[asset] = np.minimum(limit[asset], smoothed[y:y + h, x:x + w])
    for asset, image in images.items():
        print(asset, 'alpha lowered px', int((limit[asset] < image[..., 3]).sum()))
        # the originals' near-opaque alpha (240-254, a dither pattern) shows as dots over a bright backdrop
        limit[asset][limit[asset] >= 240] = 255
        # pinholes the originals have inside a layer (girla's fist) show as black dots: filled
        holes = ndimage.binary_fill_holes(limit[asset] > 0) & (limit[asset] == 0)
        labels, count = ndimage.label(holes)
        sizes = ndimage.sum(holes, labels, range(1, count + 1))
        small = np.isin(labels, 1 + np.nonzero(sizes <= 8)[0])
        if small.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~(limit[asset] > 0), return_indices=True)
            image[..., :3][small] = image[..., :3][iy[small], ix[small]]
            limit[asset][small] = 255
            print(asset, 'pinhole px filled', int(small.sum()))
        image[..., 3] = limit[asset]
        soften_rim(image)
        image[limit[asset] == 0] = 0
        Image.fromarray(image, 'RGBA').save(out / f'{asset}.png')


def silhouette(row, layer_of, body_point):
    names = poses.assets(row)
    poses.BODY_POINT = body_point
    points = poses.geometry(row)
    masks = {}
    for pose, keys in (('empty_hand', ('bod', 'rhd', 'lho')), ('weapon', ('bod', 'rhu', 'lho', 'rhb'))):
        canvas = Image.new('RGBA', (350, 756))
        for key in keys:
            canvas.alpha_composite(layer_of(names[key]), (points[key][0] * 2, points[key][1] * 2))
        masks[pose] = np.asarray(canvas)[..., 3] > 0
    return masks


def score(row, layer_dir):
    point = original_points(row)
    target = silhouette(row, original, point)
    actual = silhouette(row, lambda a: Image.open(Path(layer_dir) / f'{a}.png').convert('RGBA'), point)
    for pose in target:
        want, have = target[pose], actual[pose]
        missing, extra = int((want & ~have).sum()), int((have & ~want).sum())
        print(f'{pose}: {100 * (want.sum() - missing) / (want.sum() + extra):.2f}% match, {missing} missing, '
              f'{extra} outside')


def main():
    args = sys.argv[1:]
    pad = 24
    if '--pad' in args:
        i = args.index('--pad'); pad = int(args[i + 1]); del args[i:i + 2]
    if args[0] == 'fit':
        fit(int(args[1]), args[2], args[3], pad)
    elif args[0] == 'smooth':
        smooth(int(args[1]), args[2], args[3])
    elif args[0] == 'smooth-poses':
        smooth_poses(int(args[1]), args[2], args[3])
    elif args[0] == 'score':
        score(int(args[1]), args[2])


if __name__ == '__main__':
    main()
