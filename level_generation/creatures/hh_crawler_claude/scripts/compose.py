#!/usr/bin/env python3
"""Acid crawler texture set from the Meshy retexture (meshy/retexture_body_v1: 4K paint on the frozen uv_atlas layout
from the four hellworld HD masters). Run after scripts/post_uv.py (work/uv3d.npz, textures/crawler_ao_2k.png); grade,
gutter fill, ramps and the attachments' own maps follow in scripts/build_runtime.sh. One shared set for A/B/C and the
pods/sacs (attachments keep their own UVs; scripts/attachment_maps.py resamples these maps).

Classes per texel (geometry first, then the paint's hue/saturation/value; palette H-3 + Creepmire acid):
  acid    glowing acid-green: the six side sacs, the mouth and throat (hue 55-150, saturated, bright) -> region A
  pods    B's egg pods (geometry)                          -> no region (paint kept)
  bone    legs, joint rings, claws, mandibles: warm ivory (hue 15-60, light, unsaturated) -> region B
  flesh   dark red-maroon (hue 335-20, saturated)          -> region G
  chitin  the rest: purple-black plates                    -> region R
Writes into textures/: crawler_basecolor.png (2K), crawler_normal_1k.png, crawler_mr_1k.png (ORM), crawler_region_mask.png
(1K RGBA: R chitin, G flesh, B bone, A acid), crawler_emission_mask.png (1K), crawler_material_classes.png and
review/region_classes.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as C   # noqa: E402

SRC = ROOT / 'meshy/retexture_body_v1/texture_urls_0'
OUT = ROOT / 'textures'
N = 2048
data = np.load(ROOT / 'work/uv3d.npz')
bones = [str(b) for b in data['bones']]
mlab, xyz = C.rasterise(data, values=data['mpart'])
blab, _ = C.rasterise(data, values=data['bone'])
valid = mlab >= 0
pods = valid & (mlab == 100)
sacs = valid & (mlab >= 101)
legs = np.isin(blab, [bones.index(b) for b in bones if b.startswith(('Femur', 'Tibia'))]) & valid & ~pods & ~sacs
head = np.isin(blab, [bones.index(b) for b in ('Head', 'Mandible_L', 'Mandible_R', 'Sac', 'Socket_Mouth')
                      if b in bones]) & valid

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


acid_w = smooth(sat, 0.35, 0.55) * smooth(mx, 0.25, 0.50) * ((hue > 50) & (hue < 150))
acid = valid & ~pods & ((acid_w > 0.35) | sacs)
bone = valid & ~pods & ~acid & (hue >= 15) & (hue <= 62) & (mx > 0.42) & (sat < 0.55)
bone = ndimage.binary_opening(bone, iterations=1) | (legs & ~acid & (mx > 0.30) & (hue >= 10) & (hue <= 65))
rest = valid & ~pods & ~acid & ~bone
hu = np.where(hue < 90, hue + 360, hue)       # purple 250-330, red 330-380
flesh_w = smooth(hu, 328, 345) * (1 - smooth(hu, 385, 400)) * smooth(sat, 0.25, 0.40)
flesh_w = ndimage.gaussian_filter(flesh_w * rest, 1.0) / np.maximum(ndimage.gaussian_filter(rest.astype(np.float32), 1.0), 1e-3)
flesh_w = np.clip(flesh_w, 0, 1) * rest
chitin_w = (1 - flesh_w) * rest
print('CLASSES % of valid', {k: round(100 * float(v.sum()) / valid.sum(), 2) for k, v in
      (('acid', acid), ('sacs', sacs), ('pods', pods), ('bone', bone), ('flesh>0.5', flesh_w > 0.5),
       ('chitin>0.5', chitin_w > 0.5))})

Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / 'crawler_basecolor.png', optimize=True)
_, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)


def pad(w):
    p = w[iy, ix].copy(); p[valid] = w[valid]; return p


def soft(x):
    return ndimage.gaussian_filter(np.asarray(x, np.float32), 0.7)


mask = np.zeros((N, N, 4), np.float32)
mask[..., 0] = pad(soft(chitin_w) * ~(acid | bone | pods))
mask[..., 1] = pad(soft(flesh_w) * ~(acid | bone | pods))
mask[..., 2] = pad(soft(bone) * valid * ~(acid | pods))
mask[..., 3] = pad(soft(acid) * valid * ~pods)
chans = [Image.fromarray((mask[..., c] * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for c in range(4)]
Image.merge('RGBA', chans).save(OUT / 'crawler_region_mask.png')
em = pad(ndimage.gaussian_filter((acid * np.maximum(smooth(mx, 0.25, 0.7), 0.35 * sacs)
                                  + pods * 0.25 * smooth(mx, 0.3, 0.8)) * valid, 0.6))
Image.fromarray((np.clip(em, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS) \
    .save(OUT / 'crawler_emission_mask.png')
print('EMISSION share of valid texels (w>0.3) %.2f %%' % (100 * float(((em > 0.3) & valid).sum()) / valid.sum()))

Image.open(f'{SRC}_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT / 'crawler_normal_1k.png')
rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((N, N), Image.LANCZOS)) / 255.0
rough = np.where(bone, np.clip(rough, 0.45, 0.7), np.where(acid | pods, np.clip(rough, 0.25, 0.45),
                 np.where(flesh_w > 0.5, np.clip(rough, 0.45, 0.75), np.clip(rough, 0.35, 0.65))))
ao = np.asarray(Image.open(OUT / 'crawler_ao_2k.png').convert('L'), np.float32) / 255.0
ao = np.where(valid & (ao > 0.01), ao, 1.0)
orm = np.stack([ao, rough, np.zeros_like(ao)], -1)
Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT / 'crawler_mr_1k.png')
Image.fromarray((np.clip(ao, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').save(OUT / 'crawler_ao_2k_filled.png')

classes = np.zeros((N, N), np.uint8)
classes[valid] = 4; classes[rest & (flesh_w > 0.5)] = 1; classes[bone] = 5; classes[acid] = 7; classes[pods] = 2
Image.fromarray(classes, 'L').resize((1024, 1024), Image.NEAREST).save(OUT / 'crawler_material_classes.png')
pv = np.zeros((N, N, 3), np.float32)
pv[rest] = (np.array([0.45, 0.2, 0.75]) * chitin_w[rest, None] + np.array([0.8, 0.1, 0.1]) * flesh_w[rest, None])
pv[bone] = (0.95, 0.9, 0.7); pv[acid] = (0.5, 1.0, 0.1); pv[pods] = (1.0, 0.7, 0.2)
(ROOT / 'review').mkdir(exist_ok=True)
Image.fromarray((pv * 255).astype(np.uint8)).resize((1024, 1024), Image.NEAREST).save(ROOT / 'review' / 'region_classes.png')
print('COMPOSED')
