"""Texture edit on a tier's 4K Meshy paint before the single downsample (the R pilot's rule: edit, then compose):
1. helmet dome: Meshy painted a mail-like weave on the smooth steel dome; texels above the brim (bind-pose y >= Y0,
   ramped in over RAMP metres) and metallic take a masked Gaussian low-pass of the paint plus GRAIN x its fine detail;
2. coif: the mail reads as hard black-and-white; texels of the coif band (COIF_Y, metallic) keep their local mean and
   COIF_K x their deviation from it.
Writes <out dir>/texture_urls_0_base_color.png and copies the job's other maps.

Usage (project folder): helmet_fix.py <tier> <meshy job dir> <out dir> [Y0 1.535] [COIF_K 0.7]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import texlib  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
CFG = json.load(open(HERE / 'rob.json'))
tier, job, out = sys.argv[1], HERE / sys.argv[2], HERE / sys.argv[3]
Y0 = float(sys.argv[4]) if len(sys.argv) > 4 else 1.535
COIF_K = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7
RAMP, GRAIN, SIGMA = 0.012, 0.25, 14.0
COIF_Y = (1.40, Y0)
S = 4096
path = HERE / 'work' / f'raster{S}.npz'
layout = np.load(HERE / CFG['layout'])
if not path.exists():
    tri_id, bary = texlib.raster(layout['uv'], S)
    np.savez_compressed(path, tri_id=tri_id, bary=bary)
r = np.load(path)
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
y = np.zeros((S, S))
y[cov] = (layout['xyz'][tid[cov]][..., 1] * bary[cov]).sum(1)
col = np.asarray(Image.open(job / 'texture_urls_0_base_color.png').convert('RGB'), np.float64)
met = np.asarray(Image.open(job / 'texture_urls_0_metallic.png').convert('L').resize((S, S), Image.Resampling.BILINEAR),
                 np.float64) / 255
metal = ndimage.gaussian_filter((met > 0.5).astype(float), 2) > 0.5


def masked_blur(img, mask, sigma):
    w = ndimage.gaussian_filter(mask.astype(float), sigma)
    outp = np.stack([ndimage.gaussian_filter(img[..., c] * mask, sigma) for c in range(3)], -1)
    return outp / np.maximum(w, 1e-6)[..., None]


dome = cov & metal & (y >= Y0 - RAMP)
wd = np.clip((y - (Y0 - RAMP)) / RAMP, 0, 1) * dome
low = masked_blur(col, dome, SIGMA)
fine = col - masked_blur(col, dome, 2.0)
new = col * (1 - wd[..., None]) + (low + GRAIN * fine) * wd[..., None]

coif = cov & metal & (y >= COIF_Y[0]) & (y < Y0 - RAMP)
mean = masked_blur(new, coif, 6.0)
new = np.where(coif[..., None], mean + COIF_K * (new - mean), new)

out.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.clip(new + 0.5, 0, 255).astype(np.uint8)).save(out / 'texture_urls_0_base_color.png')
for name in ('texture_urls_0_metallic.png', 'texture_urls_0_normal.png', 'texture_urls_0_roughness.png'):
    shutil.copyfile(job / name, out / name)
print('HELMET_FIX', tier, 'dome texels', int(dome.sum()), 'coif texels', int(coif.sum()), 'out', out)
