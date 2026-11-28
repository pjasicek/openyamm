#!/usr/bin/env python3
"""Gloamer texture set from the Meshy retexture (meshy/retexture_body_v1: 4K paint on the frozen uv_atlas layout from
the four hellworld HD masters). Run after scripts/post_uv.py (work/uv3d.npz, textures/gloamer_ao_2k.png); grade,
gutter fill and ramps follow in scripts/build_runtime.sh. One shared set for A/B/C (and the elder's sac).

Classes per texel (geometry first, then the paint's hue/saturation/value):
  sac    the throat-sac triangles                         -> region G (membrane ramp)
  pores  the pore-patch material, and yellow-green dots painted on the skin -> region B; emission mask
  bone   teeth, claws, knuckles, spine and brow ridge: warm, light, unsaturated -> no region (paint kept)
  mouth  red-maroon texels on the head                     -> no region (paint kept)
  skin   the rest: tar-black hide                          -> region R (hide ramp)
Writes into textures/: gloamer_basecolor.png (2K, 4K downsampled once), gloamer_normal_1k.png, gloamer_mr_1k.png
(ORM: R AO, G roughness, B 0), gloamer_region_mask.png (1K RGBA: R hide, G sac, B pores), gloamer_emission_mask.png
(1K), gloamer_material_classes.png (1K: 1 skin, 2 sac/membrane, 5 bone/teeth, 7 mouth, 8 pores) and
review/region_classes.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as C   # noqa: E402

# H-66: the retained Meshy paint carried to the repacked body layout (scripts/h66_resample.py); the v1 atlas
# (body + sac) read meshy/retexture_body_v1/texture_urls_0 directly.
SRC = ROOT / 'texturing/h66/texture_urls_0'
OUT = ROOT / 'textures'
N = 2048
data = np.load(ROOT / 'work/uv3d.npz')
mats = [str(m) for m in data['materials']]
bones = [str(b) for b in data['bones']]
mlab, xyz = C.rasterise(data, values=data['mpart'])
blab, _ = C.rasterise(data, values=data['bone'])
valid = mlab >= 0
pores_geo = valid & (mlab == mats.index('GloamerPores_A'))
sac = valid & (mlab >= 100)
head = np.isin(blab, [bones.index(b) for b in ('B_Head', 'B_Neck') if b in bones])

rgb = np.asarray(Image.open(f'{SRC}_base_color.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn
sat = np.where(mx > 1e-4, d / np.maximum(mx, 1e-4), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
h = np.zeros_like(mx); m = d > 1e-5
hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
h[hr] = ((g - b)[hr] / d[hr]) % 6; h[hg] = (b - r)[hg] / d[hg] + 2; h[hb] = (r - g)[hb] / d[hb] + 4
hue = h * 60


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# painted pore dots: yellow-green, saturated, fairly bright
dot_w = smooth(sat, 0.40, 0.60) * smooth(mx, 0.35, 0.55) * ((hue > 48) & (hue < 95))
dots = valid & ~sac & (dot_w > 0.35)
pores = pores_geo | dots
bone = valid & ~sac & ~pores & (hue >= 15) & (hue <= 60) & (mx > 0.55) & (sat < 0.45)
bone = ndimage.binary_opening(bone, iterations=1) & valid
lab, nlab = ndimage.label(bone)
size = ndimage.sum(bone, lab, range(1, nlab + 1))
bone = np.isin(lab, 1 + np.flatnonzero(size >= 60))   # light wrinkle highlights are specks; teeth/claws are patches
mouth = valid & head & ~sac & ~pores & ~bone & ((hue < 15) | (hue > 340)) & (sat > 0.40) & (mx > 0.25)
lab, nlab = ndimage.label(ndimage.binary_closing(mouth, iterations=1) & mouth)
size = ndimage.sum(mouth, lab, range(1, nlab + 1))
mouth = np.isin(lab, 1 + np.flatnonzero(size >= 30))   # the mouth interior is a patch; red specks stay hide
skin = valid & ~sac & ~pores & ~bone & ~mouth
print('CLASSES % of valid', {k: round(100 * float(v.sum()) / valid.sum(), 2) for k, v in
      (('skin', skin), ('sac', sac), ('pores_geo', pores_geo), ('dots', dots), ('bone', bone), ('mouth', mouth))})

Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / 'gloamer_basecolor.png', optimize=True)
_, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)


def pad(w):
    p = w[iy, ix].copy(); p[valid] = w[valid]; return p


def soft(mask):
    return ndimage.gaussian_filter(mask.astype(np.float32), 0.7)


mask = np.zeros((N, N, 4), np.float32)
mask[..., 0] = pad(soft(skin) * valid * ~(bone | mouth | pores | sac))
mask[..., 1] = pad(sac.astype(np.float32))
mask[..., 2] = pad(soft(pores) * valid * ~sac)
chans = [Image.fromarray((mask[..., c] * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for c in range(4)]
Image.merge('RGBA', chans).save(OUT / 'gloamer_region_mask.png')
# emission: pores (geometry and painted dots) by brightness; the sac's lower green glows faintly
sac_glow = sac * smooth(sat, 0.35, 0.6) * ((hue > 45) & (hue < 95)) * 0.5
em = pad(ndimage.gaussian_filter(np.maximum(pores * np.maximum(smooth(mx, 0.25, 0.6), pores_geo * 0.6), sac_glow)
                                 * valid, 0.6))
Image.fromarray((np.clip(em, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS) \
    .save(OUT / 'gloamer_emission_mask.png')
print('EMISSION share of valid texels (w>0.3) %.2f %%' % (100 * float(((em > 0.3) & valid).sum()) / valid.sum()))

Image.open(f'{SRC}_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT / 'gloamer_normal_1k.png')
rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((N, N), Image.LANCZOS)) / 255.0
# tar-slick hide: wet, low roughness with the paint's variation; bone drier; sac glossy membrane
rough = np.where(bone, np.clip(rough, 0.45, 0.7), np.where(sac, np.clip(rough * 0.6, 0.25, 0.45),
                 np.where(pores, 0.4, np.where(mouth, 0.35, np.clip(0.25 + 0.35 * rough, 0.28, 0.55)))))
ao = np.asarray(Image.open(OUT / 'gloamer_ao_2k.png').convert('L'), np.float32) / 255.0
ao = np.where(valid & (ao > 0.01), ao, 1.0)
orm = np.stack([ao, rough, np.zeros_like(ao)], -1)
Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT / 'gloamer_mr_1k.png')
Image.fromarray((np.clip(ao, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(OUT / 'gloamer_ao_2k_filled.png')

classes = np.zeros((N, N), np.uint8)
classes[valid] = 1; classes[sac] = 2; classes[bone] = 5; classes[mouth] = 7; classes[pores] = 8
Image.fromarray(classes, 'L').resize((1024, 1024), Image.NEAREST).save(OUT / 'gloamer_material_classes.png')
pv = np.zeros((N, N, 3), np.float32)
pv[skin] = (0.3, 0.2, 0.15); pv[sac] = (0.6, 0.1, 0.3); pv[bone] = (0.95, 0.9, 0.7); pv[mouth] = (0.9, 0.1, 0.1)
pv[pores] = (0.7, 1.0, 0.1)
(ROOT / 'review').mkdir(exist_ok=True)
Image.fromarray((pv * 255).astype(np.uint8)).resize((1024, 1024), Image.NEAREST).save(ROOT / 'review' / 'region_classes.png')
print('COMPOSED')
