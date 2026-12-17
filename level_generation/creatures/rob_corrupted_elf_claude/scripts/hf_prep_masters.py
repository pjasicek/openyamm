"""Head-fix lane: the Meshy request images from the selected paint-over masters. Each master takes its base render's
alpha (the mesh silhouette exactly: Codex's own alpha fringe and anything painted outside the mesh go), texels inside
the silhouette that the master left transparent take the nearest painted colour, and RGB is 0 where alpha < 16.
Also writes <out>/check_overlay.png: every view with the base's feature lines (dark creases of the base render) drawn
over the master, to check the eyes, nose and mouth sit on the mesh.
Usage: hf_prep_masters.py <master dir> <base dir> <out dir> [views 01_front,02_back,03_left,04_right,00_three_quarter]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

md, bd, od = (Path(p) for p in sys.argv[1:4])
views = (sys.argv[4] if len(sys.argv) > 4 else '01_front,02_back,03_left,04_right,00_three_quarter').split(',')
od.mkdir(parents=True, exist_ok=True)
tiles = []
for v in views:
    base = np.asarray(Image.open(bd / f'{v}.png').convert('RGBA'))
    m = Image.open(md / f'{v}.png').convert('RGBA')
    if m.size != (base.shape[1], base.shape[0]):
        m = m.resize((base.shape[1], base.shape[0]), Image.LANCZOS)
    m = np.asarray(m).copy()
    inside = base[..., 3] >= 16
    painted = m[..., 3] >= 200
    hole = inside & ~painted
    _, (iy, ix) = ndimage.distance_transform_edt(~painted, return_indices=True)
    rgb = m[..., :3].copy()
    rgb[hole] = rgb[iy[hole], ix[hole]]
    out = np.dstack([rgb, base[..., 3]])
    out[~inside] = 0
    Image.fromarray(out, 'RGBA').save(od / f'{v}.png')
    lum = base[..., :3].astype(float) @ [0.3, 0.59, 0.11]
    crease = (lum - ndimage.gaussian_filter(lum, 3)) < -9
    crease &= ndimage.binary_erosion(inside, iterations=4)
    edge = inside ^ ndimage.binary_erosion(inside, iterations=2)
    ov = out[..., :3].copy()
    ov[crease] = (0, 255, 255)
    ov[edge] = (255, 0, 255)
    tiles.append(ov)
    print(f'{v}: holes filled {int(hole.sum())}, painted outside the mesh dropped {int((painted & ~inside).sum())}')
Image.fromarray(np.concatenate(tiles, 1)).save(od / 'check_overlay.png')
print('WROTE', od)
