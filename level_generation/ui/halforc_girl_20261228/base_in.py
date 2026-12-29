"""Photographic women of the elf's seeds in the master's framing (708 x 948): work/face/base<n>.png.

Only the photo, the pointed ears and the shape of the face are used; hair, features and colours are painted anew. The
crown, which the elf's seeds cut off, comes from the elf's finished master.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

FROM = '../mm6_doll_heads_20261219/work/elfa/portrait/v{}.png'
CROWN = '../mm6_elf_girl_20261228/work/master.png'
BASES = {1: 7, 2: 2, 3: 1, 4: 3, 5: 6, 6: 5}  # woman of women.py: the elf's seed
SCALE, EYES, AT = 0.985 * 708 / 704, (350.0, 379.0), (351.6, 438.0)
yy, xx = np.mgrid[:948, :708].astype(float)
at = [EYES[1] + (yy - AT[1]) / SCALE, EYES[0] + (xx - AT[0]) / SCALE]
crown = np.asarray(Image.open(CROWN).convert('RGB')).astype(float)
share = np.clip((150 - yy) / 50, 0, 1)[..., None]
for n, seed in BASES.items():
    a = np.asarray(Image.open(FROM.format(seed)).convert('RGB').resize((704, 944))).astype(float)
    out = np.dstack([ndimage.map_coordinates(a[..., c], at, order=1, mode='nearest') for c in range(3)])
    out = out * (1 - share) + crown * share
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(f'work/face/base{n}.png')
