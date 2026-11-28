#!/usr/bin/env python3
"""Hound texture set from the Meshy retexture (meshy/retexture_body_v1: 4K paint on our uv_atlas layout from the four
hellworld HD masters). Run after scripts/dump_uv3d.py and scripts/bake_ao.py; grade, ramps and gutter fill follow in
scripts/build_runtime.sh. One shared set for the hound tiers, Ashjaw, the Cerberus and Three-Jaws (the extra heads
reuse the head's texels).

Classes per texel from the paint's hue, saturation and value (palette H-3):
  chitin  purple-black plates (hue 250-335)            -> region R (soft)
  flesh   dark red-maroon flesh (hue 335-360, 0-14)     -> region G (soft)
  bone    horns, claws, teeth, spine ridges: warm ivory (hue 18-60, value > 0.38, saturation < 0.62) -> no region
  ember   glowing cracks, eyes, mouth: orange, saturated and bright -> no region; emission mask
Writes into textures/:
  hound_basecolor.png        2K colour (4K downsampled once, Lanczos)
  hound_normal_1k.png        Meshy normal (+y down; tools/prepare_actor_glb.py converts it)
  hound_mr_1k.png            ORM: R baked AO, G roughness (Meshy, clamped per class), B 0
  hound_region_mask.png      1K RGBA: R chitin, G flesh (B, A unused); padded into the gutters
  hound_emission_mask.png    1K grey: ember texels (cracks, eyes, mouth)
  hound_material_classes.png 1K labels: 1 skin (flesh), 4 claw/horn/chitin, 5 bone/teeth, 6 eye, 7 mouth
and review/region_classes.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as C   # noqa: E402  (rasterise: 2048 label/xyz maps)

SRC = ROOT / 'meshy/retexture_body_v1/texture_urls_0'
OUT = ROOT / 'textures'
N = 2048
data = np.load(ROOT / 'work/uv3d.npz')
bones = [str(b) for b in data['bones']]
label, xyz = C.rasterise(data, values=data['bone'])
valid = label >= 0
bidx = {b: i for i, b in enumerate(bones)}


def on(*names):
    return np.isin(label, [bidx[n] for n in names if n in bidx])


rgb = np.asarray(Image.open(f'{SRC}_base_color.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn
sat = np.where(mx > 1e-4, d / np.maximum(mx, 1e-4), 0)
h = np.zeros_like(mx)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
m = d > 1e-5
hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
h[hr] = ((g - b)[hr] / d[hr]) % 6; h[hg] = (b - r)[hg] / d[hg] + 2; h[hb] = (r - g)[hb] / d[hb] + 4
hue = h * 60
lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
head = on('Head', 'Jaw', 'MawGlow')


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ember: orange-yellow, saturated, bright
ember_w = (smooth(sat, 0.55, 0.75) * smooth(mx, 0.55, 0.80) * ((hue > 8) & (hue < 52)))
ember = valid & (ember_w > 0.35)
# bone: warm, light, not very saturated
bone = valid & ~ember & (hue >= 18) & (hue <= 62) & (mx > 0.38) & (sat < 0.62)
bone = ndimage.binary_opening(bone, iterations=1) | (bone & on('FrontPaw_L', 'FrontPaw_R', 'HindPaw_L', 'HindPaw_R', 'Head'))
skin = valid & ~ember & ~bone
# chitin vs flesh: purple hues are chitin, red hues are flesh; soft across 322-345 and by saturation (grey-violet = chitin)
hu = np.where(hue < 90, hue + 360, hue)                 # 250..450: purple 250-330, red 330-374
flesh_w = smooth(hu, 326, 346) * (1 - smooth(hu, 380, 400)) * smooth(sat, 0.18, 0.32)
flesh_w = ndimage.gaussian_filter(flesh_w * skin, 1.0) / np.maximum(ndimage.gaussian_filter(skin.astype(np.float32), 1.0), 1e-3)
flesh_w = np.clip(flesh_w, 0, 1) * skin
chitin_w = (1 - flesh_w) * skin
eye = ember & head & (xyz[..., 2] > 0.80)
mouth = ember & head & ~eye
print('CLASSES % of valid', {k: round(100 * float(v.sum()) / valid.sum(), 2) for k, v in
      (('ember', ember), ('bone', bone), ('flesh>0.5', flesh_w > 0.5), ('chitin>0.5', chitin_w > 0.5),
       ('eye', eye), ('mouth', mouth))})

Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / 'hound_basecolor.png', optimize=True)

_, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)


def pad(w):
    p = w[iy, ix].copy(); p[valid] = w[valid]; return p


mask = np.zeros((N, N, 4), np.float32)
for c, w in enumerate((chitin_w, flesh_w)):
    mask[..., c] = pad(ndimage.gaussian_filter(np.asarray(w, np.float32), 0.7) * valid * ~(ember | bone))
chans = [Image.fromarray((mask[..., c] * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for c in range(4)]
Image.merge('RGBA', chans).save(OUT / 'hound_region_mask.png')
em = pad(ndimage.gaussian_filter(ember_w * valid, 0.6))
Image.fromarray((np.clip(em, 0, 1) * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS) \
    .save(OUT / 'hound_emission_mask.png')
print('EMISSION share of valid texels (w>0.3) %.2f %%' % (100 * float(((em > 0.3) & valid).sum()) / valid.sum()))

Image.open(f'{SRC}_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT / 'hound_normal_1k.png')
rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((N, N), Image.LANCZOS)) / 255.0
rough = np.where(bone, np.clip(rough, 0.35, 0.6), np.where(ember, 0.5, np.where(flesh_w > 0.5, np.clip(rough, 0.55, 0.85),
                 np.clip(rough, 0.4, 0.8))))
ao = np.asarray(Image.open(OUT / 'hound_ao_2k.png').convert('L'), np.float32) / 255.0
orm = np.stack([ao, rough, np.zeros_like(ao)], -1)
Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT / 'hound_mr_1k.png')

classes = np.zeros((N, N), np.uint8)
classes[valid] = 4
classes[skin & (flesh_w > 0.5)] = 1
classes[bone] = 5
classes[eye] = 6
classes[mouth] = 7
classes[ember & ~head] = 1
Image.fromarray(classes, 'L').resize((1024, 1024), Image.NEAREST).save(OUT / 'hound_material_classes.png')
pv = np.zeros((N, N, 3), np.float32)
pv[skin] = (np.array([0.45, 0.2, 0.75]) * chitin_w[skin, None] + np.array([0.8, 0.1, 0.1]) * flesh_w[skin, None])
pv[bone] = (0.95, 0.9, 0.7); pv[ember] = (1, 0.55, 0); pv[eye] = (1, 1, 0)
Image.fromarray((pv * 255).astype(np.uint8)).resize((1024, 1024), Image.NEAREST).save(ROOT / 'review' / 'region_classes.png')
print('COMPOSED')
