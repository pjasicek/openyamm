"""The photographs in human colours become half-orcs; light, pores and hairs of the photograph stay.

usage: python green.py <in.png> <out.png> <tone> <eyes: amber|green> <middle between the eyes x,y> [--orc]
tone: npc0604 | npc7020 | middle. --orc: broader nose, stronger jaw, heavier brow.
The brows are only bent upwards at their outer ends: painted by Qwen they became drawn blades.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

# colour of the lit cheek, measured in MM7's pictures
TONES = {'npc0604': (128, 131, 75), 'npc7020': (150, 135, 92), 'middle': (138, 134, 82)}
IRIS = {'amber': (222, 140, 36), 'green': (120, 172, 74)}
WEIGHT = np.array([0.299, 0.587, 0.114])
EYE, MOUTH = 110, 236  # half the distance of the eyes, mouth below them

args = [v for v in sys.argv[1:] if v != '--orc']
orc = '--orc' in sys.argv
source, target, tone, eye_colour, middle = args
cx, cy = (float(v) for v in middle.split(','))
a = np.asarray(Image.open(source).convert('RGB').resize((708, 948), Image.LANCZOS)).astype(float)
yy, xx = np.mgrid[:948, :708].astype(float)
u, v = xx - cx, yy - cy
bump = lambda x, y, rx, ry: np.exp(-((u - x) / rx) ** 2 - ((v - y) / ry) ** 2)

# shape: outer half of the brows up, inner ends a little down
dx, dy = np.zeros_like(u), np.zeros_like(u)
for side in (-1, 1):
    dy += 15 * bump(side * 172, -48, 42, 26) - 5 * bump(side * 62, -38, 34, 20)
if orc:
    dx += u * (1 / 1.16 - 1) * bump(0, 122, 62, 48)
    dx += u * (1 / 1.05 - 1) * np.clip((v - 120) / 120, 0, 1) * np.clip((420 - v) / 90, 0, 1) * np.clip(
        (235 - np.abs(u)) / 60, 0, 1)
    dy -= 5 * bump(0, -44, 190, 22)
a = np.dstack([ndimage.map_coordinates(a[..., c], [yy + dy, xx + dx], order=3, mode='nearest') for c in range(3)])
a = a.clip(0, 255)

soft = np.dstack([ndimage.gaussian_filter(a[..., c], 1.0) for c in range(3)])
light = soft @ WEIGHT
ratio = (soft[..., 0] - soft[..., 2]) / np.maximum(soft[..., 0], 1)
step = lambda q, low, high: np.clip((q - low) / (high - low), 0, 1)
# where skin may be: face, neck and ears; there also its shadows count, elsewhere only light warm colours
oval = 1.0 - np.hypot(u / 215, (v - 92) / 300)
face = step(oval, -0.06, 0) * step(v, -290, -240)  # the shadows between the strands of the fringe as well
# the plain grey backdrop beside the jaw stays grey
backdrop = ndimage.binary_opening((np.ptp(soft, 2) < 24) & (light > 95) & (light < 165) & (np.abs(u) > 130),
                                  iterations=5)
parts, _ = ndimage.label(backdrop)  # only what hangs together with the picture's edge: a pale shine on skin does not
border = np.unique(np.concatenate([parts[:, 0], parts[:, -1], parts[0]]))
backdrop = np.isin(parts, border[border > 0])
backdrop = ndimage.gaussian_filter(ndimage.binary_dilation(backdrop, iterations=5).astype(float), 1.2)
face = np.where((oval < 0.10) & (v > -60), face * (1 - backdrop), face)
neck = step(190 - np.abs(u), 0, 14) * step(v, 290, 320) * step(ratio, 0.12, 0.2)
sides = step(np.abs(u), 182, 196) * step(v, -150, -130) * step(175 - v, 0, 20)
shine = np.maximum(step(ratio, 0.10, 0.18), step(light, 105, 135) * step(np.abs(u), 100, 130) * step(v, -170, -130))
share = np.maximum.reduce([
    face * np.where(v < -58, step(light, 5, 13) * shine, step(light, 8, 20)),
    step(np.abs(u), 140, 155) * step(234 - np.abs(u), 0, 8) * step(v, -175, -150) * step(150 - v, 0, 20) * step(
        light, 70, 100) * (1 - backdrop),
    # under the whole width of the fringe
    step(238 - np.abs(u), 0, 25) * step(v, -275, -235) * step(-40 - v, 0, 20) * step(ratio, 0.16, 0.26)
    * step(light, 5, 13),
    neck * step(light, 9, 22), sides * step(ratio, 0.16, 0.24) * step(light, 14, 30),
    step(ratio, 0.22, 0.32) * np.where(v > 400, step(light, 40, 62), step(light, 34, 78)) * step(v, -330, -280)])

# eyes: white and iris keep out of the green
eyes, iris = np.zeros_like(u), np.zeros_like(u)
for side, x0, y0 in ((-1, -109.0, 2.0), (1, 109.5, -1.0)):  # middle of each iris
    x, y = u - x0, v - y0
    lid = step(1.0 - np.hypot(x / 43, (y + 1) / 19.5), 0, 0.16)
    white = step(0.30 - ratio, 0, 0.08) * step(light, 60, 90)
    # below the upper lashes: lid and lashes above belong to the skin
    opening = step(y - (x / 40) ** 2 * 6, -12.5, -9.5)
    round_ = step(21.5 - np.hypot(x, y), 0, 2)
    eyes = np.maximum(eyes, lid * opening * np.maximum(white, round_))
    # only what was brown: pupil, dark rim and the light's reflection stay as photographed
    iris = np.maximum(iris, round_ * opening * step(ratio, 0.28, 0.42) * step(light, 22, 40))
share *= 1 - eyes

cheek = ((np.abs(np.abs(u) - 95) < 38) & (np.abs(v - 110) < 38)) & (share > 0.9)
skin = np.median(a[cheek], 0)
want = np.array(TONES[tone], float)
want *= 124 / (want @ WEIGHT)  # as bright as MM7's green women, a little brighter in the light
gain = want / skin
raw = a @ WEIGHT
out = a * gain
even = (raw / (skin @ WEIGHT))[..., None] ** 1.12 * want
out *= ((raw / (skin @ WEIGHT)) ** 0.12)[..., None]
rosy = (soft[..., 0] - soft[..., 1]) / np.maximum(soft[..., 0], 1)
lips = np.clip(1.3 - np.hypot(u / 92, (v - MOUTH) / 36), 0, 0.3) / 0.3 * step(rosy, 0.36, 0.46)
lips = ndimage.gaussian_filter(ndimage.grey_closing(lips, size=(13, 13)), 2)
out = out + (even - out) * (0.62 * (1 - lips))[..., None]
rose = raw[..., None] * np.array([1.24, 0.92, 0.78]) * 0.92  # muted brownish rose, as in npc0605
out = out + (rose - out) * (0.75 * lips)[..., None]
out = a * (1 - share[..., None]) + out * share[..., None]

colour = np.array(IRIS[eye_colour], float)
colour /= colour @ WEIGHT
new = (raw * 1.35 + 6)[..., None] * colour
iris = ndimage.gaussian_filter(iris, 0.7)[..., None]
out = out + (new - out) * iris
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(target)
