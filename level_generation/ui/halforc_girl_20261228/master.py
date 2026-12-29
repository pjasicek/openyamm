"""The chosen woman (2: girlb's face, fringe and braids, amber eyes) in the game's framing: source/portrait_master.png.

708 x 948, six times a frame; the eyes stand where girla's stand.
"""
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

EYES, AT, SCALE = (354.0, 415.0), (351.6, 438.0), 0.985
subprocess.run([sys.executable, 'green.py', 'work/face/f2.png', 'work/face/o2.png', 'middle', 'amber', '354,415'],
               check=True)
a = np.asarray(Image.open('work/face/o2.png').convert('RGB')).astype(float)
yy, xx = np.mgrid[:948, :708].astype(float)
at = [EYES[1] + (yy - AT[1]) / SCALE, EYES[0] + (xx - AT[0]) / SCALE]
out = np.dstack([ndimage.map_coordinates(a[..., c], at, order=3, mode='nearest') for c in range(3)])
out = out.clip(0, 255)


def crown(a):
    """The parting: no brown scalp, no notch in the outline, no white dots. (Qwen changed the fringe.)"""
    a = a.copy()
    x, y = xx - 351.5, yy
    fade = lambda q, width: np.clip(q / width, 0, 1)
    # the notch between the two halves of the hair: mirrored upwards from the hair below, under one flat arch
    arch = 52.5 + (x / 60) ** 2 * 3
    first = np.interp(np.arange(708) - 351.5, [-34, -22, -12, 0, 12, 22, 34], [54, 57, 63, 74, 63, 57, 54])
    low = np.maximum(first[None], arch)
    source = np.where(y < low, 2 * low - y, y)
    filled = np.dstack([ndimage.map_coordinates(a[..., c], [source, xx], order=1) for c in range(3)])
    share = (fade(36 - np.abs(x), 6) * fade(y - arch + 1, 1.6) * (y < low + 1))[..., None]
    a = a * (1 - share) + filled * share
    # the brown scalp becomes a dark olive line, the pale shine beside the notch dark hair; every strand stays
    light = a.mean(2)
    wide = ndimage.gaussian_filter(light, 7)
    shine = fade(52 - np.abs(x), 26) * fade(y - arch + 1, 2) * fade(98 - y, 26)
    want = light + (np.minimum(wide, 44 + (wide - 44) * 0.25) + (light - wide) * 0.9 - light) * shine
    scalp = fade(15 - np.abs(x), 9) * fade(y - 74, 10) * fade(130 - y, 12)
    want = want * (1 - 0.42 * scalp)
    # single light dots and torn ends in the dark part of the fringe
    calm = ndimage.median_filter(want, size=(27, 5))
    dots = (want - calm > 12) & (np.abs(x) < 62) & (y > 156) & (y < 192)
    dots = ndimage.gaussian_filter(ndimage.binary_dilation(dots, iterations=2).astype(float), 0.8)
    want = want + (np.minimum(want, calm) - want) * dots
    toned = want[..., None] * (np.array([1.04, 1.0, 0.95]) * (1 - scalp[..., None])
                               + np.array([1.02, 1.08, 0.72]) * scalp[..., None])
    share = np.maximum(scalp, shine)[..., None]
    kept = a * (want / np.maximum(light, 1))[..., None]
    return kept * (1 - share) + toned * share


out = crown(out)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save('source/portrait_master.png')
