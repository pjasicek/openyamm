"""girlb's arm layers and girld's upper arm in one skin tone, the fists as dark as the forearms. In place.

usage: python girld/tone.py <layer dir>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import poses

GOAL = np.array([219.0, 160.0, 124.0])
folder = sys.argv[1]
names = poses.assets(45)


def read(key):
    return np.asarray(Image.open(f'{folder}/{names[key]}.png').convert('RGBA')).astype(float)


def write(key, layer):
    Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(f'{folder}/{names[key]}.png')


def skin(layer):
    r, g, b = (layer[..., i] for i in range(3))
    return (layer[..., 3] > 0) & (r > 50) & (r > g * 1.12) & (g > b * 1.08) & (b > 0.3 * r)


def median(layer, mask):
    return np.median(layer[mask][:, :3], 0)


body = read('bod')
yy, xx = np.mgrid[0:body.shape[0], 0:body.shape[1]]
X, Y = xx + 120, yy + 94  # canvas
arm = skin(body) & (X > 228) & (X < 290) & (Y > 252) & (Y < 312)
gain = GOAL / median(body, arm & (Y > 268) & (Y < 292))
share = ndimage.gaussian_filter(ndimage.binary_closing(arm, iterations=2).astype(float), 0.7)[..., None]
body[..., :3] = np.clip(body[..., :3] * (1 + (gain - 1) * share), 0, 250)
write('bod', body)
for key in ('lho', 'lhd', 'lhu', 'rhd', 'rhu', 'rhb'):
    layer = read(key)
    rows = np.arange(layer.shape[0])[:, None]
    base = median(layer, skin(layer) & (rows < 30)) if key[0] == 'l' else np.array([231.0, 161.0, 121.0])
    layer[..., :3] *= GOAL / base
    if key in ('lhd', 'lhu'):
        fist = np.clip((rows - 82) / 10, 0, 1)[..., None]
        layer[..., :3] *= 1 - fist * np.array([0.04, 0.075, 0.07])
    write(key, layer)
