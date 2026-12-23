"""After the clean open arm is laid in: the other forearms take its shading, stray pixels go. In place.

usage: python girld/finish.py <layer dir>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import poses

poses.BODY_POINT = (60, 47)
folder = sys.argv[1]
names, points = poses.assets(45), poses.geometry(45)


def read(key):
    return np.asarray(Image.open(f'{folder}/{names[key]}.png').convert('RGBA')).astype(float)


def write(key, layer):
    Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(f'{folder}/{names[key]}.png')


def span(row):
    xs = np.nonzero(row > 128)[0]
    return xs.min(), xs.max()


# the hanging forearms (lhu, lhd): every row takes the open arm's (lho) colours across its width, from the elbow
# down, easing into their own wrist
source = read('lho')
for key in ('lhu', 'lhd'):
    layer = read(key)
    for y in range(84):
        if not (layer[y, :, 3] > 128).any() or not (source[y, :, 3] > 128).any():
            continue
        (a, b), (c, d) = span(layer[y, :, 3]), span(source[y, :, 3])
        dx = (points[key][0] - points['lho'][0]) * 2
        weight = np.clip((84 - y) / 26, 0, 1)
        for x in np.nonzero(layer[y, :, 3])[0]:
            u = min(max((x - a) / max(b - a, 1), 0), 1)
            at = c + u * (d - c)
            i = int(at)
            colour = source[y, i, :3] * (1 - at + i) + source[y, min(i + 1, d), :3] * (at - i)
            layer[y, x, :3] += (colour - layer[y, x, :3]) * weight
    rows = layer[..., :3].copy()  # no streaks between rows
    soft = ndimage.gaussian_filter1d(rows * (layer[..., 3:] > 0), 1.2, axis=0)
    norm = ndimage.gaussian_filter1d((layer[..., 3:] > 0).astype(float), 1.2, axis=0)
    layer[:80, :, :3] = np.where(layer[:80, :, 3:] > 0, (soft / np.maximum(norm, 1e-6))[:80], rows[:80])
    write(key, layer)

b = read('bod')
yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]]
X, Y = xx + 120, yy + 94  # canvas
solid = b[..., 3] > 0


def heal(bad, ok):
    near = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True)
    b[..., :3][bad] = b[near[0], near[1], :3][bad]


# skin left on the trousers' edge where the open hand lay
hip = (X > 226) & (X < 252) & (Y > 338) & (Y < 480) & solid
warm = b[..., 0] > b[..., 1] + 2
heal(hip & ndimage.binary_dilation(warm, iterations=1), hip & ~ndimage.binary_dilation(warm, iterations=2))

r, g, blue = (b[..., i] for i in range(3))
light, spread = b[..., :3].mean(2), b[..., :3].max(2) - b[..., :3].min(2)
# colourless or greenish bits of the head picture's backdrop between the loose hairs at the outline
inner = ndimage.distance_transform_edt(b[..., 3] > 128)
golden = r - blue > 0.24 * r
locks = solid & (Y < 200) & (inner < 14) & ((X < 164) | (X > 196)) & ~((blue > r + 4) & (light > 40))
off = locks & (light > 45) & ((~golden) | (g > r - 14))
off = ndimage.binary_dilation(off, iterations=1) & locks
heal(off, locks & golden & ~off & (g < r - 16))
sleeve = solid & (Y > 190) & (Y < 262) & (blue > r - 3) & (light > 120)
b[..., 0] += 3.0 * sleeve
b[..., 2] -= 5.0 * sleeve
# blouse and bodice where the open arm hides them in one pose and not in the others: the blouse's edge runs from
# (133, 266) to (149, 278), below it plain leather, darker toward the outline, up to the eyelets
below = np.clip(Y - (267 + (X - 133) * 0.72), 0, 1)
left = np.array([np.argmax(line) + 120 if line.any() else 999 for line in b[..., 3] > 128])[:, None]
share = below * np.clip((150 - X) / 3, 0, 1) * np.clip((339 - Y) / 6, 0, 1) * (X > 137) * solid
shade = np.clip(0.62 + (X - left) / 16, 0.62, 1.0) * np.clip(0.75 + (Y - 278) / 60, 0.75, 1.0)
for i, tint in enumerate((70.0, 40.0, 30.0)):
    b[..., i] += (shade * tint - b[..., i]) * share
cup = (X > 126) & (X < 149) & (Y > 256) & (Y < 280) & solid & ((below < 0.2) | (X < 138))
heal(cup & (r - blue > 14), cup & (r - blue < 14) & (light > 110))
dot = (X > 144) & (X < 151) & (Y > 277) & (Y < 282) & (b[..., :3].min(2) > 80)
heal(dot, (X > 144) & (X < 151) & (Y > 278) & (Y < 284) & (b[..., :3].max(2) < 80))
# linen in the shade is warm, not backdrop grey
light, spread = b[..., :3].mean(2), b[..., :3].max(2) - b[..., :3].min(2)
linen = solid & (Y > 190) & (Y < 292) & (spread < 16) & (light > 62)
warm = ndimage.gaussian_filter(linen.astype(float), 0.8) * np.clip((235 - light) / 60, 0, 1) * linen
b[..., 0] += 5 * warm
b[..., 2] -= 8 * warm
write('bod', b)


def melt(key, box):
    """Small spots girlb's sword arm layers came with: the box takes the colours around it."""
    layer = read(key)
    ox, oy = points[key][0] * 2, points[key][1] * 2
    hole = np.zeros(layer.shape[:2], bool)
    hole[box[1] - oy:box[3] - oy, box[0] - ox:box[2] - ox] = True
    cover = (layer[..., 3] > 0).astype(float)
    hole &= cover > 0
    rgb = layer[..., :3] * cover[..., None]
    for _ in range(300):
        weight = ndimage.uniform_filter(cover, 3)
        mean = np.stack([ndimage.uniform_filter(rgb[..., i], 3) for i in range(3)], -1)
        rgb[hole] = (mean / np.maximum(weight, 1e-6)[..., None])[hole]
    layer[..., :3][hole] = rgb[hole]
    write(key, layer)


# the light patch behind the sword fist lies across two layers: melt it in the composed picture, write it into both
x0, y0, x1, y1 = 112, 290, 128, 304
layers = {key: read(key) for key in ('rhu', 'rhb')}
picture, cover = np.zeros((y1 - y0, x1 - x0, 3)), np.zeros((y1 - y0, x1 - x0))
for key, layer in layers.items():
    ox, oy = points[key][0] * 2, points[key][1] * 2
    for y in range(y0, y1):
        for x in range(x0, x1):
            if y - oy < layer.shape[0] and x - ox < layer.shape[1] and layer[y - oy, x - ox, 3] > 0:
                a = layer[y - oy, x - ox, 3] / 255
                picture[y - y0, x - x0] += (layer[y - oy, x - ox, :3] - picture[y - y0, x - x0]) * a
                cover[y - y0, x - x0] = max(cover[y - y0, x - x0], a)
hole = np.zeros(cover.shape, bool)
hole[1:-1, 1:-1] = True
for _ in range(400):
    weight = ndimage.uniform_filter(cover, 3)
    mean = np.stack([ndimage.uniform_filter(picture[..., i] * cover, 3) for i in range(3)], -1)
    picture[hole] = (mean / np.maximum(weight, 1e-6)[..., None])[hole]
for key, layer in layers.items():
    ox, oy = points[key][0] * 2, points[key][1] * 2
    for y in range(y0, y1):
        for x in range(x0, x1):
            if y - oy < layer.shape[0] and x - ox < layer.shape[1] and cover[y - y0, x - x0] > 0:
                layer[y - oy, x - ox, :3] = picture[y - y0, x - x0]
    write(key, layer)
melt('rhd', (129, 270, 135, 276))
melt('rhd', (125, 283, 130, 294))
melt('rhd', (124, 301, 129, 307))
