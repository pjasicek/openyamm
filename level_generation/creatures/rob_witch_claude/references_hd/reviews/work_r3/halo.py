"""Halo measure: faint alpha far from the solid body. halo.py <png>... ; writes <work>/halo_<name> boosted view if -o dir."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

args = sys.argv[1:]
outdir = None
if args and args[0] == '-o':
    outdir = args[1]
    args = args[2:]
for p in args:
    im = np.array(Image.open(p).convert('RGBA'))
    a = im[:, :, 3].astype(int)
    solid = a > 128
    d = ndimage.distance_transform_edt(~solid)
    res = []
    for lo in (1, 4, 16, 32, 64):
        m = (a >= lo) & ~solid
        dd = d[m]
        res.append(f"a>={lo}: n={m.sum()} dmax={dd.max() if dd.size else 0:.0f} n>20px={(dd > 20).sum()}")
    print(p.split('creatures/')[-1], ' | '.join(res))
    if outdir:
        boost = np.clip(a * 8, 0, 255).astype(np.uint8)
        name = p.split('creatures/')[-1].replace('/', '_')
        Image.fromarray(boost).save(f"{outdir}/halo_{name}")
