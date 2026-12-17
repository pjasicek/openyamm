"""Emission mask for the Magma Elemental tier: the base's crack network only, not the stone's small pits. Texels of
region channel 0 that are dark against their local mean (Gaussian radius R) by more than --lo (scaled to 1 at --hi),
kept only in connected crack pieces of at least --min-px texels (the pits are small dots), then grown by --grow
texels and softened, so the veins read wider like Maestro's. Writes a grey PNG at the base atlas size for
claude_shared/emission.py.

    magma_mask.py <glb> <out.png> [--radius 8] [--lo 0.10] [--hi 0.30] [--min-px 120] [--grow 1] [--blur 1.2]"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
from xeen_tiers import read  # noqa: E402
from add_region import image_bytes  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb'); ap.add_argument('out')
ap.add_argument('--radius', type=float, default=8); ap.add_argument('--lo', type=float, default=0.10)
ap.add_argument('--hi', type=float, default=0.30); ap.add_argument('--min-px', type=int, default=120)
ap.add_argument('--grow', type=int, default=1); ap.add_argument('--blur', type=float, default=1.2)
a = ap.parse_args()
doc, binary = read(a.glb)
mat = next(m for m in doc['materials'] if 'openyamm_region_mask' in m.get('extras', {}))
base = Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][
    mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']))).convert('L')
mask = Image.open(io.BytesIO(image_bytes(doc, binary, doc['textures'][
    mat['extras']['openyamm_region_mask']['index']]['source']))).convert('RGBA')
region = np.asarray(mask.resize(base.size, Image.BILINEAR), np.float64)[..., 0] / 255
lum = np.asarray(base, np.float64) / 255
local = np.asarray(base.filter(ImageFilter.GaussianBlur(a.radius)), np.float64) / 255
crack = np.clip(((local - lum) / np.maximum(local, 0.05) - a.lo) / (a.hi - a.lo), 0, 1) * region
core = crack > 0.4
labels, n = ndimage.label(core, structure=np.ones((3, 3)))
sizes = ndimage.sum(core, labels, np.arange(1, n + 1))
keep = np.isin(labels, np.nonzero(sizes >= a.min_px)[0] + 1)
if a.grow:
    keep = ndimage.binary_dilation(keep, iterations=a.grow)
out = np.maximum(keep * 1.0, 0) * np.maximum(crack, 0.6 * keep)
img = Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'L')
if a.blur:
    img = img.filter(ImageFilter.GaussianBlur(a.blur))
img.save(a.out)
print('WROTE', a.out, f'{(np.asarray(img) > 127).mean() * 100:.1f} % of the atlas above half, {n} pieces, '
      f'{(sizes >= a.min_px).sum()} kept')
