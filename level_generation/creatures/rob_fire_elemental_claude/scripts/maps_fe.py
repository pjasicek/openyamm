"""Per-tier extras on the prepared maps (prepare_maps.py), before grading and the gutter re-fill:
- tier C: gentle de-specular (reviewer note: the master's baked white shine on chest, buttocks and shins must not
  survive): where a pixel is brighter than its neighbourhood (Gaussian, sigma 10 px) and greyer than it, the excess
  luminance is cut by DESPEC and the colour pulled toward the neighbourhood's; roughness raised to at least 190
  (the retexture came back glossy);
- emissive map (1K): the flame hair (hair_mask.png, its own paint colour) plus the thin bright cracks/veins (white
  top-hat of the luminance blurred 1.5 px, size 13 px, its brightest CRACK share of the body) in the tier's glow colour.
Usage: maps_fe.py <prefix> <tier> <hair mask png>   (reads/writes <prefix>_basecolor.png, _metal_rough.png,
writes <prefix>_emissive.png; the ungraded colour is kept as <prefix>_basecolor_prep.png)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

prefix, tier, hair_path = sys.argv[1:4]
DESPEC = 0.7
GLOW = {'a': (1.0, 0.42, 0.08), 'b': (1.0, 0.62, 0.15), 'c': (0.78, 0.62, 1.0)}
CRACK = {'a': (0.05, 1.5), 'b': (0.12, 1.2), 'c': (0.05, 1.4)}      # brightest top-hat share of the body, gain
col = np.asarray(Image.open(f'{prefix}_basecolor.png').convert('RGB')).astype(np.float32) / 255
Image.fromarray((col * 255 + 0.5).astype(np.uint8)).save(f'{prefix}_basecolor_prep.png')
Wl = np.array([0.2126, 0.7152, 0.0722], np.float32)
hair = np.asarray(Image.open(hair_path).convert('L').resize(col.shape[1::-1], Image.BILINEAR)).astype(np.float32) / 255
if tier == 'c':
    lum = col @ Wl
    blur = np.stack([ndimage.gaussian_filter(col[..., k], 10) for k in range(3)], -1)
    blum = blur @ Wl
    sat = (col.max(2) - col.min(2)) / np.maximum(col.max(2), 1e-6)
    bsat = (blur.max(2) - blur.min(2)) / np.maximum(blur.max(2), 1e-6)
    excess = np.clip(lum - blum, 0, None)
    grey = np.clip((bsat - sat) / 0.3, 0, 1)
    w = np.clip(excess / 0.15, 0, 1) * grey * (1 - hair) * DESPEC
    before = float((w > 0.2).mean())
    col = col * (1 - w[..., None]) + blur * w[..., None]
    Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{prefix}_basecolor.png')
    mr = np.asarray(Image.open(f'{prefix}_metal_rough.png').convert('RGB')).copy()
    mr[..., 1] = np.maximum(mr[..., 1], 190)
    Image.fromarray(mr).save(f'{prefix}_metal_rough.png')
    print('DESPEC tier c: share of texels pulled', round(before, 4))
lum = ndimage.gaussian_filter(col @ Wl, 1.5)          # the pores and grain out first
share, gain = CRACK[tier]
top = ndimage.white_tophat(lum, size=13)
body = hair < 0.1
th = float(np.percentile(top[body], 100 * (1 - share)))
crack = np.clip((top - th) / max(th, 1e-4), 0, 1) * (1 - hair)
crack = ndimage.gaussian_filter(crack, 0.8)
emis = hair[..., None] * col + np.clip(crack * gain, 0, 1)[..., None] * np.array(GLOW[tier], np.float32)
emis = np.clip(emis, 0, 1)
Image.fromarray((emis * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(f'{prefix}_emissive.png')
print('EMISSIVE', tier, 'hair share', round(float((hair > 0.5).mean()), 3), 'crack share', round(float((crack > 0.3).mean()), 4))
