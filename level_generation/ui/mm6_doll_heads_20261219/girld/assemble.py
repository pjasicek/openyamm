"""Body layer from the joined painting (join.py) with the sharpened blouse, inside girld/target.py's outline; the arm
layers are girlb's. Writes work/girld_orig/asm."""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import poses
from real_head import lay

w = Path('work/girld_orig')
target, out = w / 'target', w / 'asm'
out.mkdir(exist_ok=True)
names = poses.assets(45)
picture = np.asarray(Image.open(w / 'joined.png').convert('RGB')).astype(float)
bust = np.asarray(Image.open(w / 'bust_1.png').convert('RGB').resize((400, 480), Image.LANCZOS)).astype(float)
share = np.zeros(picture.shape[:2])
share[290:690, 200:560] = 1
share = ndimage.gaussian_filter(share, 7)[..., None]
full = np.zeros_like(picture) + 128
full[250:730, 180:580] = bust
picture = picture * (1 - share) + full * share

# backdrop grey and what is left of the magenta (bluer than green, unlike skin, hair, leather and linen; the beads are
# blue but not red) take the nearest clean colour
r, g, b = (picture[..., i] for i in range(3))
mask = np.asarray(Image.open(w / 'poses/mask_A.png').convert('L')) > 127
grey = ndimage.binary_opening(np.abs(picture - 128).max(2) < 14, iterations=2)
grey = ndimage.binary_propagation(grey & ~mask, mask=grey)  # only from outside: the linen's folds are grey too
rim = mask & ~ndimage.binary_erosion(mask, iterations=22)
spill = (np.minimum(r, b) > g + 3) & rim & (r > 60)
bad = ndimage.binary_dilation(grey, iterations=4) | ndimage.binary_dilation(spill, iterations=2)
bad |= ~ndimage.binary_erosion(mask, iterations=3)
near = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True)
picture = picture[near[0], near[1]]
Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).save(w / 'final3x_plain.png')
picture = lay(picture, w / 'head_seed8_gold.png')
Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).save(w / 'final3x.png')

height, width = picture.shape[0] // 3, picture.shape[1] // 3
small = Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).crop((0, 0, width * 3, height * 3))
small = np.asarray(small.resize((width, height), Image.LANCZOS)).astype(float)
canvas = np.zeros((756, 350, 3))
canvas[94:94 + min(height, 662), 50:50 + width] = small[:662]
body = np.asarray(Image.open(target / 'grldbod.png')).astype(float).copy()
body[..., :3] = canvas[94:94 + 594, 120:120 + 166]
Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / 'grldbod.png')
for key, asset in names.items():
    if key != 'bod':
        shutil.copy2(target / f'{asset}.png', out / f'{asset}.png')
