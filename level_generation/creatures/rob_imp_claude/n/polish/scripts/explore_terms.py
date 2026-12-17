#!/usr/bin/env python3
"""Shading terms for the imp body atlas, written as greyscale images in polish/look/ for reading:
cavity from Meshy's normal map (divergence of its xy at two scales), the paint's fine luminance relief, and the AO bakes.
Usage: explore_terms.py"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE.parents[3] / 'tools'))
import normal_map_convention as NMC
LOOK = HERE / 'polish/look'
nrm = np.asarray(Image.open(HERE.parent / 'meshy/imp_retex_body_v1/texture_urls_0_normal.png').convert('RGB').resize((2048, 2048), Image.LANCZOS))
corr = NMC.measure(nrm)
n = nrm.astype(float) / 127.5 - 1
if corr < 0: n[..., 1] *= -1
print('CONVENTION', round(corr, 3))
fid = np.load(HERE / 'work/imp_fid.npy'); cov = fid > 0
def div(sig):
    nx = ndimage.gaussian_filter(n[..., 0], sig); ny = ndimage.gaussian_filter(n[..., 1], sig)
    # +x along +u (columns), +y up the image (rows run down)
    return np.gradient(nx, axis=1) - np.gradient(ny, axis=0)
for sig in (1.5, 4.0, 10.0):
    d = div(sig); d[~cov] = 0
    s = np.percentile(np.abs(d[cov]), 95)
    Image.fromarray((np.clip(0.5 + 0.5 * d / s, 0, 1) * 255).astype(np.uint8)).save(LOOK / f'cav_{sig}.png')
    print('CAV', sig, 'p95', s)
raw = np.asarray(Image.open(HERE / 'textures/imp_raw.png').convert('RGB')).astype(float) / 255
lin = np.where(raw <= 0.04045, raw / 12.92, ((raw + 0.055) / 1.055) ** 2.4)
L = np.log2(np.maximum(lin @ [0.2126, 0.7152, 0.0722], 1e-4))
hp = L - ndimage.gaussian_filter(L, 4.0)
Image.fromarray((np.clip(0.5 + hp / 2, 0, 1) * 255).astype(np.uint8)).save(LOOK / 'paint_hp4.png')
form = ndimage.gaussian_filter(L, 3.0) - ndimage.gaussian_filter(L, 16.0)
Image.fromarray((np.clip(0.5 + form / 2, 0, 1) * 255).astype(np.uint8)).save(LOOK / 'paint_form.png')
print('PAINT hp std', hp[cov].std(), 'form std', form[cov].std())
