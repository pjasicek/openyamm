#!/usr/bin/env python3
"""Detail kept by a compose step: shipped base colour against Meshy's raw paint in the same UV layout, with the band
definitions of the 2026-12-11 audit (audit_detail_20261211/scripts/detail_audit.py): log2 linear luminance (eps 1e-3),
fine = G(1 s) - G(4 s), form = G(4 s) - G(16 s), s = size / 2048, inside the islands (eroded 1 px); ratio = std
shipped / std raw, robust = median |band| shipped / raw.
Usage: detail_ratio.py <raw png> <shipped png> <coverage png or npz with fid> [--mask png:label ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

W = np.array([0.2126, 0.7152, 0.0722])


def loglum(path, size):
    im = Image.open(path).convert('RGB')
    if im.size[0] != size:
        im = im.resize((size, size), Image.LANCZOS)
    s = np.asarray(im).astype(float) / 255
    lin = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
    return np.log2(lin @ W + 1e-3)


ship_path = Path(sys.argv[2])
size = Image.open(ship_path).size[0]
covp = Path(sys.argv[3])
if covp.suffix == '.npz':
    cov = np.load(covp)['fid'] > 0
else:
    cov = np.asarray(Image.open(covp).convert('L')) > 0
if cov.shape[0] != size:
    cov = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize((size, size), Image.NEAREST)) > 0
cov = ndimage.binary_erosion(cov, iterations=1)
s = size / 2048
out = {}
for name, p in (('raw', Path(sys.argv[1])), ('ship', ship_path)):
    x = loglum(p, size)
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    x = x[iy, ix]
    g1, g4, g16 = (ndimage.gaussian_filter(x, k * s) for k in (1, 4, 16))
    out[name] = dict(fine=g1 - g4, form=g4 - g16)
masks = {'all': cov}
for spec in sys.argv[4:]:
    if spec.startswith('--mask'):
        continue
    p, lab = spec.rsplit(':', 1)
    m = np.asarray(Image.open(p).convert('L').resize((size, size), Image.NEAREST))
    masks[f'{Path(p).stem}:{lab}'] = cov & (m == int(lab))
for mname, m in masks.items():
    row = []
    for band in ('fine', 'form'):
        r, sh = out['raw'][band][m], out['ship'][band][m]
        row.append(f"{band} {sh.std() / r.std():.2f} (robust {np.median(np.abs(sh)) / np.median(np.abs(r)):.2f})")
    print(f'{mname:<28} {int(m.sum()):>8} texels  ' + '  '.join(row))
