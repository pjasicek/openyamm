"""Lay a photographic head (qwen_edit.py on head_in.py's picture) onto the doll's body layer.

usage: python head_on.py <girla|girlb|girlc> <painted 960x1320> <in.png> <out body.png>

The painting is moved back onto its input by edges and scaled down to the layer. It covers head, hair, neck and
earrings down to the collar line; the doll's outfit and shoulders stay. The doll's outline is never left, and where the
painted hair is narrower the outline follows it.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

ICONS = '../../../assets_dev/engine/icons_x2/'
LAYER = {'girla': 'grlabod', 'girlb': 'grlbbod', 'girlc': 'grlcbod'}
# collar line in the 960x1320 picture (x, y): the head ends softly here
COLLAR = {'girla': [(0, 1010), (230, 1000), (330, 1010), (420, 1080), (520, 1040), (660, 950), (800, 930), (960, 1000)],
          'girlb': [(0, 900), (200, 960), (330, 1010), (430, 1030), (560, 1010), (690, 930), (800, 910), (960, 960)],
          'girlc': [(0, 1000), (250, 1000), (380, 960), (440, 1000), (520, 1060), (620, 960), (700, 910), (960, 930)]}
STEP = 9


def edges(p):
    return ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(p.mean(2), 1.2), 1.5)


def warp(image, p, order=1):
    return ndimage.affine_transform(image, p[:2], p[2:], order=order, mode='nearest')


def fit(real, goal, seen):
    """Scale and shift of the painting (at a third of its size) that puts its edges on the input's."""
    small = [np.asarray(Image.fromarray(p.astype(np.uint8)).resize((320, 440), Image.LANCZOS)).astype(float)
             for p in (real, goal)]
    found, wanted = edges(small[0]), edges(small[1])
    best = None
    for dy in (-5, 0, 5):
        for dx in (-5, 0, 5):
            start = np.array([1, 1, dy, dx], float)
            simplex = [start] + [start + step for step in np.diag([0.03, 0.03, 4, 4])]
            now = optimize.minimize(lambda p: -np.corrcoef(warp(found, p)[seen], wanted[seen])[0, 1], start,
                                    method='Nelder-Mead', options=dict(initial_simplex=simplex, maxiter=160))
            best = now if best is None or now.fun < best.fun else best
    print('fit %.3f' % -best.fun, best.x.round(3))
    return np.concatenate([best.x[:2], best.x[2:] * 3])


def lay(name, painted, source, out):
    real = np.asarray(Image.open(painted).convert('RGB').resize((960, 1320), Image.LANCZOS)).astype(float)
    goal = np.asarray(Image.open(source).convert('RGB')).astype(float)
    body = np.asarray(Image.open(f'{ICONS}{LAYER[name]}.png').convert('RGBA')).astype(float)
    yy, xx = np.mgrid[0:440, 0:320]
    face = np.hypot((xx - 153) / 85, (yy - 175) / 120) < 1  # features and hairline decide, not the clothes
    p = fit(real, goal, face)
    grey = np.median(np.concatenate([real[:60].reshape(-1, 3), real[60:500, :60].reshape(-1, 3)]), 0)
    plain = (np.abs(real - grey).max(2) < 30) & (np.ptp(real, 2) < 20)
    plain = ndimage.binary_opening(plain, iterations=2)
    labels, _ = ndimage.label(plain)
    outside = np.isin(labels, np.setdiff1d(labels[0], [0]))
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(plain, iterations=13), return_distances=False,
                                          return_indices=True)
    real = np.dstack([warp(real[near[0], near[1]][..., c], p) for c in range(3)])
    # single stray hairs are thinner than a pixel of the layer: the outline is the closed hair
    shape = ndimage.binary_opening(~outside, iterations=6)
    shape = warp(shape.astype(float), p)
    # onto the layer: x 13.33 to 120, y 0 to 146.67; one third pixel offset is kept by sampling at nine per pixel
    rows, columns = 146, 106
    x0 = 6  # the picture starts at layer x 13.33: column 14 begins six picture pixels later
    block = lambda a: a[:rows * STEP, x0:x0 + columns * STEP].reshape(rows, STEP, columns, STEP, -1).mean((1, 3))
    small, cover = block(real), block(shape[..., None])[..., 0]
    line = np.interp(np.arange(960), *zip(*COLLAR[name]))
    height = np.arange(1320)[:, None]
    share = block(np.clip((line[None] - height) / 45, 0, 1)[..., None])[..., 0]
    part = body[:rows, 14:14 + columns]
    # the painted skin meets the doll's: half of the way at the face, all of it at the collar
    skin = lambda q: (q[..., 0] - q[..., 2] > 35) & (q[..., 0] > 130) & (q[..., 1] > 0.6 * q[..., 0])
    level = np.arange(rows)[:, None] / rows
    collar = np.abs(share - 0.5) < 0.45
    away = ndimage.distance_transform_edt(~collar)
    above, below = (share > 0.95) & (away < 9), (share < 0.05) & (away < 9) & (part[..., 3] > 250)
    middle = (np.arange(columns)[None] > 28) & (np.arange(columns)[None] < 66)
    gain = np.median(part[skin(part) & below & middle][:, :3], 0) / np.median(small[skin(small) & above & middle], 0)
    gain = np.clip(gain, 0.8, 1.25)
    print('skin gain', gain.round(2))
    amount = ndimage.gaussian_filter(skin(small).astype(float), 1) * np.clip(0.35 + (level - 0.45) * 2.2, 0.35, 0.9)
    small = small * (1 + (gain - 1) * amount[..., None])
    result = part.copy()
    result[..., :3] = part[..., :3] + (small - part[..., :3]) * share[..., None]
    trimmed = np.minimum(part[..., 3], np.where(cover < 0.1, 0, cover) * 255)
    result[..., 3] = np.where(share > 0.99, trimmed, part[..., 3])
    # grey backdrop left between the hairs at the outline takes the nearest hair
    solid = result[..., 3] > 0
    rim = solid & (ndimage.distance_transform_edt(solid) < 7) & (share > 0.9)
    colour = result[..., :3]
    grey = rim & (np.ptp(colour, 2) < 26) & (colour.mean(2) > (62 if name != 'girlb' else 95))
    grey = ndimage.binary_dilation(grey, iterations=1) & rim & (np.ptp(colour, 2) < 40)
    barred = grey | ~solid | (np.ptp(colour, 2) > 70) & (name == 'girlb')  # girlb: not from the circlet
    index = ndimage.distance_transform_edt(barred, return_distances=False, return_indices=True)
    colour[grey] = colour[index[0], index[1]][grey]
    if name == 'girlb':  # the shine of black hair at the outline would read as backdrop
        shine = rim & (np.ptp(colour, 2) < 30) & (colour.mean(2) > 55)
        colour[shine] = colour[shine] * (55 / colour[shine].mean(1, keepdims=True)) * [0.92, 0.98, 1.1]
    if name == 'girla':  # backlight in the photograph: a pale line down the hair, below the headband
        light = colour.mean(2)
        pale = rim & (light > 142) & (np.arange(rows)[:, None] > 42)
        dimmed = (138 + (light[pale] - 142) * 0.45)[:, None]  # the strands stay visible
        colour[pale] = colour[pale] * 0.4 * dimmed / light[pale][:, None] + dimmed * 0.6 * np.array([1.22, 1.0, 0.72])
    body[:rows, 14:14 + columns] = result
    Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out)


if __name__ == '__main__':
    lay(*sys.argv[1:5])
