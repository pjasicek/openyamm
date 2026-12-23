"""Last touches on girlc's body layer, the spots the user marked on 2026-12-21 (canvas pixels, body at 120,94).

usage: python touch_girlc.py <grlcbod.png>

- the collar band's end under the hair (right on the picture) faded into brown spots: the band's clean pattern from
  below runs on up to the hair, a little darker toward it, its edge on the skin a soft line instead of steps;
- the right earring's ball, loose gold beside the bands, the buckle's broken prong;
- the buckle's right side, dull pixels at the shoulder, belt studs, the thigh's edge behind the hanging hand, flecks on the boots;
- a grey stud remnant and brown pixels between the sleeve's cuff and the armpit: the sleeve's shadow;
- the cuff's lower edge smudged at its outer end: drawn as one curve, gold and dark line up to the outline.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

OX, OY = 120, 94
FINE = 8  # supersampling
# the collar's edge on the skin, right on the picture (row, column)
COLLAR = ((190, 209.6), (194, 207.4), (199, 204.4), (206, 200.0), (214, 195.2))
# the outer edges of the two gold bands from the bust to the buckle (row, column), and the buckle's prong (x, y)
BAND_LEFT = ((255, 150.5), (262, 154.5), (268, 157.8), (272, 159.8), (279, 161.4), (328, 161.4))
BAND_RIGHT = ((255, 182.5), (262, 180.5), (268, 178.6), (274, 177.2), (328, 176.6))
PRONG = ((160.5, 338.3), (177.3, 334.0))
# the middle of the gold line at the cuff's lower edge
EDGE = ((234, 264.6), (237, 262.3), (240, 259.6), (243, 256.9), (246, 254.6), (250, 252.2), (254, 250.6), (259, 249.5),
        (268, 248.9))


def main():
    path = sys.argv[1]
    image = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    canvas = np.zeros((760, 400, 4))
    canvas[OY:OY + image.shape[0], OX:OX + image.shape[1]] = image
    old = canvas.copy()

    # collar band: rows 197-206 take rows 9 further down, 5 px to the left (the band's slant)
    hair = (old[..., :3].max(2) < 26)
    hair[:, :206] = False
    for y in range(198, 207):
        shade = 0.72 + 0.28 * (y - 198) / 8
        middle = 201.2 + (213 - y) * 5 / 9
        for x in range(int(middle - 4), int(middle + 5)):
            if not hair[y, x] and old[y, x, 0] < 125:
                canvas[y, x, :3] = old[y + 9, x - 5, :3] * shade

    # the collar's inner edge there: a straight soft line between skin and cloth instead of steps
    before = canvas.copy()
    y0, y1, x0, x1 = 196, 214, 192, 212
    ys, xs = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    beside = (xs - np.interp(ys, *np.array(COLLAR).T)) * 0.855  # distance from the edge, the collar positive
    fine = np.repeat(np.repeat(before[y0:y1, x0:x1, :3], FINE, 0), FINE, 1)
    for y in range(y0, y1):
        rows = slice((y - y0) * FINE, (y - y0 + 1) * FINE)
        solid = int(np.interp(y, *np.array(COLLAR).T)) - 2  # the last column that is skin without any cloth in it
        for x in range(solid, x1):
            columns = slice((x - x0) * FINE, (x - x0 + 1) * FINE)
            on_skin = beside[rows, columns] < 0
            fine[rows, columns][on_skin] = before[y, solid, :3]
            cloth = (beside[rows, columns] >= 0) & (beside[rows, columns] < 1.7)
            fine[rows, columns][cloth] = np.array([15, 21, 50.]) * np.interp(y, [194, 204], [0.55, 1])
    canvas[y0:y1, x0:x1, :3] = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))

    # the right earring's ball was drawn twice as long as the left one's: the left ball
    canvas[182:188, 208:214, :3] = old[182:188, 166:172, :3]
    canvas[188:192, 208:214, :3] = (3, 1, 1)

    # loose gold beside the bands under the bust and above the buckle: cloth
    for y in range(255, 329):
        left, right = (float(np.interp(y, *np.array(side).T)) for side in (BAND_LEFT, BAND_RIGHT))
        for x, inner, step in [(x, left, -1) for x in range(int(left) - 9, int(left) + 1)] + \
                              [(x, right, 1) for x in range(int(right) + 1, int(right) + 6)]:
            if y > 322 and x > 157 and y > 329.3 - (x - 158) * 0.29 - 0.8:
                continue  # the buckle
            pixel = canvas[y, x, :3]
            if pixel[0] > 0.6 * pixel[2] and pixel[0] > 10:
                far = [canvas[y, x + step * k, :3] for k in range(1, 12)]
                cloth = [c for c in far if c[0] < 0.55 * c[2] or c.max() < 10]
                if cloth:
                    canvas[y, x, :3] = cloth[0]

    spot = canvas[337:343, 146:152, :3]  # two brown flecks on the belt
    spot[spot[..., 0] > 0.6 * spot[..., 2]] = np.median(spot.reshape(-1, 3), 0)

    # the buckle's prong: a stub at each side, now one bar from side to side, following the belt
    y0, y1, x0, x1 = 328, 345, 158, 182
    ys, xs = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    part = canvas[y0:y1, x0:x1, :3]
    for y in range(333, 338):  # the right stub becomes the belt inside the buckle
        for x in range(169, 176):
            if canvas[y, x, 0] > canvas[y, x, 2] - 8:
                canvas[y, x, :3] = canvas[y, 167, :3]
    fine = np.repeat(np.repeat(part, FINE, 0), FINE, 1)
    (ax, ay), (bx, by) = PRONG
    length = np.hypot(bx - ax, by - ay)
    along = ((xs - ax) * (bx - ax) + (ys - ay) * (by - ay)) / length
    across = (-(xs - ax) * (by - ay) + (ys - ay) * (bx - ax)) / length
    on = (along >= 0) & (along <= length)
    fine[on & (across > 1.0) & (across <= 2.0)] = (9, 12, 26)
    light = np.interp(across, [-1.1, -0.4, 1.1], [0.85, 1.15, 0.45]) * np.interp(along, [0, 5, length], [1.1, 1, 0.9])
    bar = on & (np.abs(across) <= 1.1)
    fine[bar] = (np.array([190, 160, 104.]) * light[..., None])[bar]
    canvas[y0:y1, x0:x1, :3] = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))

    # the buckle's right side bulged below the prong: one straight bar of the width it has above
    y0, y1, x0, x1 = 334, 342, 174, 183
    for y in range(y0, y1):
        for x in range(178, 182):
            canvas[y, x, :3] = canvas[y, 182, :3]
    ys, xs = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    across = xs - (177.0 + (ys - 333) * 0.16)
    fine = np.repeat(np.repeat(canvas[y0:y1, x0:x1, :3], FINE, 0), FINE, 1)
    light = np.interp(across, [-1.5, -0.4, 0.5, 1.5], [0.75, 1.02, 0.92, 0.6])[..., None]
    bar = np.abs(across) <= 1.5
    fine[bar] = (np.array([146, 121, 75.]) * light)[bar]
    canvas[y0:y1, x0:x1, :3] = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))

    # dull brown pixels at the shoulder's edge: filled in from the cloth round them
    part = canvas[224:242, 130:142]
    dull = (part[..., 3] > 0) & (part[..., 0] > 0.62 * part[..., 2])
    known = (part[..., 3] > 0) & ~ndimage.binary_dilation(dull)
    weight = ndimage.gaussian_filter(known.astype(float), 1.8)
    for c in range(3):
        smooth = ndimage.gaussian_filter(part[..., c] * known, 1.8) / np.maximum(weight, 1e-6)
        part[..., c] = np.where(known | (part[..., 3] == 0), part[..., c], smooth)

    # belt studs: the crumbs go, the deformed outer one becomes a round one like its neighbour
    for x0, x1, y0, y1 in ((209, 215, 317, 324), (153, 158, 336, 343), (213, 222, 312, 322)):
        part = canvas[y0:y1, x0:x1, :3]
        crumb = part[..., 0] > 0.62 * part[..., 2]
        belt = part[~crumb & (part.max(2) > 30)]
        part[crumb] = np.median(belt, 0)
    stud = old[319:329, 197:207, :3]
    round_stud = ndimage.binary_dilation(stud[..., 0] > 0.75 * stud[..., 2])
    canvas[312:322, 212:222, :3][round_stud] = stud[round_stud]

    # the thigh the hanging hand hides (seen in the weapon poses): the shading at its edge runs through
    lines = {}
    for y in range(376, 462):
        edge = np.nonzero(canvas[y, :262, 3] >= 200)[0][-1]
        lines[y] = canvas[y, edge - 21:edge + 1, :3][::-1].copy(), edge
    above = np.mean([lines[y][0] for y in range(378, 386)], 0)
    below = np.mean([lines[y][0] for y in range(450, 460)], 0)
    for y in range(386, 450):
        own, edge = lines[y]
        target = above + (below - above) * (y - 386) / 64
        ease = np.interp(np.arange(22), [8, 21], [1, 0])[:, None]
        ease = ease * np.interp(y, [386, 392, 444, 450], [0, 1, 1, 0])
        canvas[y, edge - 21:edge + 1, :3] = (own * (1 - ease) + target * ease)[::-1]

    # boots: a tan fleck on the toe, pale pixels where the boots touch
    for y in (681, 682):
        blend = (y - 680) / 3
        canvas[y, 207:213, :3] = canvas[680, 207:213, :3] * (1 - blend) + canvas[683, 207:213, :3] * blend
    part = canvas[562:604, 204:212]
    part[(part[..., 3] > 0) & (part[..., 2] > 62), :3] = (38, 21, 15)

    # armpit
    part = canvas[255:262, 229:235]
    dark = np.array([1, 2, 8.])
    spot = (part[..., 3] > 0) & (part[..., 0] >= part[..., 2] - 2) & (part[..., :3].max(2) < 175)
    spot &= ~((part[..., 0] > 95) & (part[..., 0] - part[..., 2] > 30))  # the arm's skin stays
    part[spot, :3] = dark

    # the cuff's lower edge as one curve: cloth, gold line, dark line, skin (from further down the arm)
    curve = PchipInterpolator(*np.array(EDGE).T)
    slope = curve.derivative()
    x0, x1, y0, y1 = 233, 268, 244, 270
    ys, xs = np.mgrid[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE]
    xs, ys = (xs + 0.5) / FINE - 0.5, (ys + 0.5) / FINE - 0.5
    below = (ys - curve(xs)) / np.sqrt(1 + slope(xs) ** 2)  # distance from the gold line's middle
    fine = np.repeat(np.repeat(canvas[y0:y1, x0:x1, :3], FINE, 0), FINE, 1)
    skin = np.stack([canvas[np.minimum((np.round(curve(np.arange(x0, x1))) + 7).astype(int), 275),
                            np.minimum(np.arange(x0, x1), 263), c] for c in range(3)], 1)
    skin = ndimage.gaussian_filter1d(skin, 1.5, axis=0)
    skin = np.repeat(skin, FINE, 0)[None]
    fine = np.where(((below > -2.4) & (below < 0))[..., None], (17, 24, 54), fine)
    fine = np.where(((below < 0) & (xs < 240) & (ys > 257))[..., None], (9, 13, 32), fine)  # up to the arm's edge
    bright = np.interp(xs, [235, 246, 256, 266], [0.45, 1.15, 0.75, 0.6])[..., None]
    fine = np.where((np.abs(below) <= 0.65)[..., None], np.array([196, 168, 112.]) * bright, fine)
    fine = np.where(((below > 0.65) & (below <= 2.0))[..., None], (18, 16, 32), fine)
    under = (below > 2.0) & (below <= 6)
    shade = np.interp(below, [2, 4.5], [0.82, 1])[..., None]
    ease = np.interp(below, [4, 6], [1, 0])[..., None]
    fine = np.where(under[..., None], skin * shade * ease + fine * (1 - ease), fine)
    new = fine.reshape(y1 - y0, FINE, x1 - x0, FINE, 3).mean((1, 3))
    start = np.clip((np.arange(x0, x1) - 232) / 2, 0, 1)[None, :, None]
    canvas[y0:y1, x0:x1, :3] = canvas[y0:y1, x0:x1, :3] * (1 - start) + new * start
    Image.fromarray(np.clip(np.round(canvas[OY:OY + image.shape[0], OX:OX + image.shape[1]]), 0, 255)
                    .astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
