"""Lay the painted elf head (960x1320) onto girla's body layer: python doll_front.py <painted.png> <out body.png>

As head_on.py for girla, but the painting is registered by the shoulders and straps, and the new head keeps its own
outline.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mm6_doll_heads_20261219'))
import head_on

STEP, ROWS, COLUMNS, X0 = 9, 146, 106, 6
painted, out = sys.argv[1:3]
real = np.asarray(Image.open(painted).convert('RGB').resize((960, 1320), Image.LANCZOS)).astype(float)
goal = np.asarray(Image.open(HERE / 'source/doll_in.png').convert('RGB')).astype(float)
body = np.asarray(Image.open(HERE / 'source/girla_layers/grlabod.png').convert('RGBA')).astype(float)
yy, xx = np.mgrid[0:440, 0:320]
seen = (yy > 300) & (yy < 425) & (xx > 20) & (xx < 300)
p = head_on.fit(real, goal, seen)
grey = np.median(np.concatenate([real[:60].reshape(-1, 3), real[60:500, :60].reshape(-1, 3)]), 0)
plain = (np.abs(real - grey).max(2) < 26) & (np.ptp(real, 2) < 20)
plain = ndimage.binary_opening(plain, iterations=2)
labels, _ = ndimage.label(plain)
outside = np.isin(labels, np.setdiff1d(np.unique(np.concatenate([labels[0], labels[:700, 0], labels[:700, -1]])), [0]))
near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside, iterations=9), return_distances=False,
                                      return_indices=True)
real = np.dstack([head_on.warp(real[near[0], near[1]][..., c], p) for c in range(3)])
shape = ndimage.binary_opening(~outside, iterations=4)
shape = head_on.warp(shape.astype(float), p)
block = lambda a: a[:ROWS * STEP, X0:X0 + COLUMNS * STEP].reshape(ROWS, STEP, COLUMNS, STEP, -1).mean((1, 3))
small, cover = block(real), block(shape[..., None])[..., 0]
line = np.interp(np.arange(960), *zip(*head_on.COLLAR['girla']))
share = block(np.clip((line[None] - np.arange(1320)[:, None]) / 45, 0, 1)[..., None])[..., 0]
part = body[:ROWS, 14:14 + COLUMNS]
skin = lambda q: (q[..., 0] - q[..., 2] > 35) & (q[..., 0] > 130) & (q[..., 1] > 0.6 * q[..., 0])
level = np.arange(ROWS)[:, None] / ROWS
away = ndimage.distance_transform_edt(~(np.abs(share - 0.5) < 0.45))
middle = (np.arange(COLUMNS)[None] > 28) & (np.arange(COLUMNS)[None] < 66)
above, below = (share > 0.95) & (away < 9) & middle, (share < 0.05) & (away < 9) & (part[..., 3] > 250) & middle
gain = np.median(part[skin(part) & below][:, :3], 0) / np.median(small[skin(small) & above], 0)
gain = np.clip(gain, 0.8, 1.25)
print('skin gain', gain.round(2))
amount = ndimage.gaussian_filter(skin(small).astype(float), 1) * np.clip((level - 0.52) * 4, 0, 1)
small = small * (1 + (gain - 1) * amount[..., None])
# ears no redder than the cheeks
rows, columns = np.arange(ROWS)[:, None], np.arange(COLUMNS)[None]
cheek = np.median(small[62:74, 40:52].reshape(-1, 3), 0)
red, yellow = small[..., 0] - small[..., 1], small[..., 1] - small[..., 2]
sides = (rows > 38) & (rows < 72) & ((columns < 31) | (columns > 64)) & (red > 34) & (red > 1.35 * yellow)
sides = ndimage.binary_opening(sides, iterations=1)
tone = small.mean(2, keepdims=True) * cheek / cheek.mean()
soft = ndimage.gaussian_filter(sides.astype(float), 0.8)[..., None]
small = small + (tone - small) * soft * 0.6
# the light on the temple beside the right eye: skin at this size, not a grey line
red, yellow = small[..., 0] - small[..., 1], small[..., 1] - small[..., 2]
sheen = (rows > 38) & (rows < 76) & (columns > 65) & (columns < 78) & (small.mean(2) > 122)
sheen &= (red > 6) & (yellow > 4) & (yellow < 28)
soft = np.where(sheen, np.clip((46 - red) / 14, 0, 1), 0)[..., None]
tone = small.mean(2, keepdims=True) * cheek / cheek.mean()
small = small + (tone * 0.94 - small) * soft
print('sheen', int(sheen.sum()))
# beside the left strap the long hair falls behind girla's shoulder, also where she had none
behind = np.where((rows < 117) & (columns < 40) & (cover >= 0.1), cover, 0)[..., None] * 255
front = part[..., 3:] / 255
total = part[..., 3:] + behind * (1 - front)
colour = (part[..., :3] * part[..., 3:] + small * behind * (1 - front)) / np.maximum(total, 1)
part = np.dstack([np.where(total > 0, colour, part[..., :3]), total])
result = part.copy()
result[..., :3] = part[..., :3] + (small - part[..., :3]) * share[..., None]
# outline: the painted head's own, girla's from the collar down; single stray hairs do not count
pink = ndimage.binary_dilation((small[..., 0] - small[..., 1] > 34) & (cover > 0.3), iterations=1)
ear = pink & (rows > 38) & (rows < 80)
alpha = np.where(cover < 0.1, 0, cover) * 255
result[..., 3] = np.where(share > 0.99, alpha, part[..., 3])
solid = result[..., 3] > 0
rim = solid & (ndimage.distance_transform_edt(solid) < 5) & ((share > 0.9) | (front[..., 0] < 0.9)) & ~ear
colour = result[..., :3]
bad = rim & (np.ptp(colour, 2) < 45) & (colour.mean(2) > 62)
index = ndimage.distance_transform_edt(bad | ~solid, return_distances=False, return_indices=True)
colour[bad] = colour[index[0], index[1]][bad]
body[:ROWS, 14:14 + COLUMNS] = result
Path(out).parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out)
