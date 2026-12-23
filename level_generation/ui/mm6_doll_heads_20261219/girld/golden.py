"""Give the doll's hair and skin the colours of the portrait (work/girld_face/master.png): hair light by light.

usage: python girld/golden.py <picture 960x1320 of head and plaits> <out>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

BRIGHT = np.array([0.3, 0.59, 0.11])


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(float)


def soft(p, s):
    return np.dstack([ndimage.gaussian_filter(p[..., c], s) for c in range(3)])


def hair_like(p):
    """Yellowish pixels: green well above the middle of red and blue compared with skin; no beads, linen, leather."""
    q = soft(p, 2)
    r, g, b = (q[..., c] for c in range(3))
    chroma = (r - b) / np.maximum(r, 1)
    return (r > 55) & (chroma > 0.17) & ((r - g) < 0.55 * (r - b) - 2) & (r > b)


def main():
    portrait = load('work/girld_face/master.png')
    portrait = np.asarray(Image.fromarray(portrait.astype(np.uint8)).resize((708, 948))).astype(float)
    yy, xx = np.mgrid[0:948, 0:708]
    own = (np.abs(portrait - 128).max(2) > 14) & (np.hypot((xx - 372) / 225, (yy - 560) / 290) > 1) & (yy < 780)
    own &= portrait[..., 2] < portrait[..., 0]
    gold = own & (portrait[..., 2] < 0.68 * portrait[..., 0])  # golden strands without the white glints
    cheeks = np.hypot((xx - 372) / 170, (yy - 540) / 110) < 1
    skin = np.median(portrait[cheeks], 0)
    picture = load(sys.argv[1])
    yy, xx = np.mgrid[0:picture.shape[0], 0:picture.shape[1]]
    face = np.hypot((xx - 445) / 190, (yy - 545) / 265) < 1
    chest = (yy > 760) & (np.abs(xx - 500 - (yy - 1000) * -0.45) > 110) & (xx > 340)
    hair = ndimage.binary_opening(hair_like(picture) & ~face & ~chest, iterations=2)
    hair = ndimage.binary_closing(hair, iterations=4)
    share = ndimage.gaussian_filter(hair.astype(float), 2.5)[..., None]
    a, b = picture[hair] @ BRIGHT, portrait[own]
    steps = np.linspace(2, 98, 25)
    level = np.percentile(a, steps)
    light = b @ BRIGHT
    goal = np.percentile(light, steps)
    pure = portrait[gold]
    pure_light = pure @ BRIGHT
    levels = np.linspace(35, 235, 21)
    tint = np.array([np.median(pure[np.abs(pure_light - v) < 14], 0) / v if v < 170 else [0, 0, 0] for v in levels])
    last = np.flatnonzero(levels < 170)[-1]
    for n in range(last + 1, len(levels)):  # the lights fade from gold to cream
        tint[n] = tint[last] + (np.array([1.06, 1.0, 0.82]) - tint[last]) * (n - last) / (len(levels) - 1 - last)
    own_light = picture @ BRIGHT
    new_light = 0.3 * own_light + 0.7 * np.interp(own_light, level, goal)
    result = np.dstack([new_light * np.interp(new_light, levels, tint[:, c]) for c in range(3)])
    # skin: face, neck and chest move toward the portrait's peach, linen and leather stay
    q = soft(picture, 3)
    warm = (q[..., 0] > 95) & (q[..., 0] - q[..., 2] > 26) & ~hair
    inside = warm & (np.hypot((xx - 445) / 150, (yy - 560) / 90) < 1)
    gain = 1 + (skin / np.median(picture[inside], 0) - 1) * 0.8
    flesh = ndimage.gaussian_filter(ndimage.binary_opening(warm & (q[..., 0] > 1.25 * q[..., 2]), iterations=3)
                                    .astype(float), 5)[..., None]
    picture = picture * (1 + (gain - 1) * flesh)
    result = picture * (1 - share) + result * share
    Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(sys.argv[2])
    print('hair %d px, median %s -> %s' % (hair.sum(), np.median(picture[hair], 0), np.median(result[hair], 0)),
          'portrait', np.median(b, 0))


main()
