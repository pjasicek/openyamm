"""girlb's photographic face (branch mm6-doll-heads-photo) set into the hair and ears of the painted women.

usage: python face_on.py            -> work/face/f<n>.png, the inputs that prompts/heal_*.txt make one photograph of

The face is laid pixel by pixel: when Qwen changed girlb's hair by words, it gave her another face as well.
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

GIRLB = '../mm6_doll_heads_20261219/work/photo/b1/master.png'
FACE = (343.0, 421.5)  # between girlb's eyes
# woman: middle between her eyes, scale of girlb's face (eyes to chin as hers)
DONORS = {1: ((348, 415), 1.04), 2: ((354, 415), 1.0), 3: ((356, 418), 1.0), 5: ((354, 418), 1.0), 6: ((354, 418), 1.0)}
yy, xx = np.mgrid[:948, :708].astype(float)
load = lambda p: np.asarray(Image.open(p).convert('RGB').resize((708, 948), Image.LANCZOS)).astype(float)
girlb = load(GIRLB)
u, v = xx - FACE[0], yy - FACE[1]
# from just above the brows to the chin, inside girlb's cheeks; her fringe, earrings and hair stay out
top = np.interp(np.abs(u), [0, 35, 60, 150, 200], [-62, -62, -74, -76, -40])
side = np.interp(v, [-80, 0, 100, 180, 240, 300, 345, 372], [205, 212, 212, 200, 178, 138, 88, 20])
mask = np.clip((v - top) / 12, 0, 1) * np.clip((side - np.abs(u)) / 26, 0, 1)
mask = ndimage.gaussian_filter(mask, 3)
cheek = lambda x, y: (np.abs(np.abs(x) - 95) < 35) & (np.abs(y - 115) < 35)
for n, ((cx, cy), size) in DONORS.items():
    path = f'work/face/w{n}.png'
    if not os.path.exists(path):
        continue
    donor = load(path)
    at = [FACE[1] + (yy - cy) / size, FACE[0] + (xx - cx) / size]
    read = lambda q: ndimage.map_coordinates(q, at, order=3 if q is not mask else 1, mode='nearest')
    face = np.dstack([read(girlb[..., c]) for c in range(3)])
    spot = cheek((xx - cx) / size, (yy - cy) / size)
    gain = np.median(donor[spot], 0) / np.median(face[spot], 0)
    face = face * (1 + (gain - 1) * 0.8)
    share = read(mask)[..., None]
    out = donor * (1 - share) + face * share
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(f'work/face/f{n}.png')
    print(n, 'gain', gain.round(2))
# 4: girlb's own bob, the pointed ears of woman 3 in front of it
donor = load('work/face/w3.png')
r, g, b = (ndimage.gaussian_filter(donor[..., c], 1.5) for c in range(3))
# the ear's inner edge leans inwards from the tip to the lobe
ears = (r - b > 26) & (np.abs(xx - 356) > np.interp(yy, [300, 560], [262, 196])) & (yy > 300) & (yy < 580)
ears = ndimage.binary_opening(ndimage.binary_closing(ears, iterations=5), iterations=2)
names, count = ndimage.label(ears)
big = [i for i in range(1, count + 1) if (names == i).sum() > 3000]
share = ndimage.gaussian_filter(ndimage.binary_erosion(np.isin(names, big), iterations=1).astype(float), 1)[..., None]
print('ears', len(big))
shift = lambda q: ndimage.shift(q, (4, -9, 0), order=1, mode='nearest')
Image.fromarray((girlb * (1 - shift(share)) + shift(donor) * shift(share)).round().clip(0, 255).astype(np.uint8)).save(
    'work/face/f4.png')
