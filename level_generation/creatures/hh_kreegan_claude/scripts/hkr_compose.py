"""Kreegan body maps from the 4K Meshy hellworld paint on the shared layout (NEW look, no tone match to the old ivory
paint; DECISIONS.md H-3/H-4).

1. Paint 4K -> 2K once (Lanczos), padded into the gutters; gentle grade (grade_basecolor.py fine 1.0, local 0.3,
   AO 0.5, contrast 1.06, saturation 1.15).
2. Normal: Meshy's (+y down -> glTF +y up) at 1K, tilt x NORMAL_K.
3. Metal/roughness 1K: R baked AO, G Meshy roughness, B 0.
4. Region mask 1K RGBA from the graded paint (hue/saturation/value per texel, smoothed, 2-texel feather):
   R flesh (red-maroon skin), G harness (the approved harness channel carried onto the layout by tp_resample.py),
   B chitin (dark, low-saturation purple-black plates); bone, claws, teeth, eyes and ember seams in no channel.
5. Emission mask 1K (grey): bright saturated orange-yellow texels (ember seams, eyes), narrowed.
6. Material classes 1K (CLAUDE_CREATURE_TEXTURES.md): skin 1, claw/horn 4, tooth/bone 5, eye 6, cloth/leather 8.
Gutters re-filled with the nearest island texel on every map (claude_shared/gutter_fill.py idea, done here with the
raster's coverage) as the last step.
Usage: hkr_compose.py <approved prefix> <ao png> <out prefix> <meshy job dir> [normal_k 0.7]
"""
import colorsys
import json
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import tp_common as C
import texlib

approved, ao_path, out, job = sys.argv[1:5]
NORMAL_K = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7
S = 2048
r = np.load(f'{approved}_raster{S}.npz')
cov = r['tri_id'] >= 0
r1 = np.load(f'{approved}_raster1024.npz')
cov1 = r1['tri_id'] >= 0


def load(name, size, mode='RGB'):
    img = Image.open(f'{job}/{name}').convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


def fill(arr, c):
    """Nearest covered texel into every uncovered one (gutter re-fill)."""
    _, idx = ndimage.distance_transform_edt(~c, return_indices=True)
    return arr[idx[0], idx[1]]


def save(arr, path, c, mode=None):
    arr = fill(arr, c)
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), mode).save(path)


# ---- 1. paint and grade
paint = load('texture_urls_0_base_color.png', S)
paint = texlib.pad(paint, cov)
raw = f'{out}_raw.png'
Image.fromarray(np.clip(paint + 0.5, 0, 255).astype(np.uint8)).save(raw)
subprocess.run([sys.executable, str(C.CREATURES / 'claude_shared' / 'grade_basecolor.py'), '--ao', ao_path,
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                raw], check=True)
graded = np.asarray(Image.open(f'{out}_raw_graded.png').convert('RGB'), np.float32)
save(graded, f'{out}_basecolor.png', cov)

# ---- 2. normal
n = load('texture_urls_0_normal.png', 1024) / 127.5 - 1
n[..., 1] *= -1
n[..., :2] *= NORMAL_K
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
save((n + 1) * 127.5, f'{out}_normal.png', cov1)

# ---- 3. metal/roughness + AO
ao = np.asarray(Image.open(ao_path).convert('L').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32)
try:
    rough = load('texture_urls_0_roughness.png', 1024, 'L')
except FileNotFoundError:
    rough = np.full((1024, 1024), 190, np.float32)
mr = np.stack([ao, rough, np.zeros_like(ao)], -1)
save(mr, f'{out}_metal_rough.png', cov1)

# ---- 4. region mask from the graded paint at 1K
g1 = np.asarray(Image.fromarray(graded.astype(np.uint8)).resize((1024, 1024), Image.Resampling.LANCZOS),
                np.float32) / 255
mx, mn = g1.max(-1), g1.min(-1)
val, sat = mx, (mx - mn) / np.maximum(mx, 1e-4)
rr, gg, bb = g1[..., 0], g1[..., 1], g1[..., 2]
hue = (np.degrees(np.arctan2(np.sqrt(3) * (gg - bb), 2 * rr - gg - bb)) + 360) % 360
ember = (hue > 12) & (hue < 55) & (sat > 0.55) & (val > 0.62)
bone = (hue > 20) & (hue < 70) & (sat < 0.55) & (val > 0.42) & ~ember
chitin = (val < 0.30) & ((hue > 230) | (hue < 15) | (sat < 0.35)) & ~bone & ~ember
flesh = ~ember & ~bone & ~chitin
appr_mask = np.asarray(Image.open(f'{approved}_region_mask.png').convert('RGBA').resize((1024, 1024),
                       Image.BILINEAR), np.float32) / 255
harness = appr_mask[..., 1] > 0.5


def soft(m):
    m = ndimage.binary_opening(m, iterations=1)
    return ndimage.gaussian_filter(m.astype(np.float32), 1.0)


R = soft(flesh & ~harness)
G = soft(harness & ~bone & ~ember)
B = soft(chitin & ~harness)
mask = np.stack([R, G, B, np.zeros_like(R)], -1) * cov1[..., None]
save(mask * 255, f'{out}_region_mask.png', cov1, 'RGBA')

# ---- 5. emission mask
e = ndimage.gaussian_filter((ember & cov1).astype(np.float32), 0.7)
save(np.clip(e * 1.6, 0, 1) * 255, f'{out}_emission_mask.png', cov1, 'L')

# ---- 6. material classes
cls = np.zeros((1024, 1024), np.uint8)
cls[cov1] = 1
cls[cov1 & bone] = 4
cls[cov1 & harness] = 8
cls[cov1 & ember] = 6
Image.fromarray(cls, 'L').save(f'{out}_material_classes.png')

share = lambda m: round(float((m & cov1).sum() / cov1.sum()), 4)   # noqa: E731
report = {'flesh': share(flesh & ~harness), 'harness': share(harness), 'chitin': share(chitin & ~harness),
          'bone': share(bone), 'ember': share(ember), 'normal_k': NORMAL_K}
json.dump(report, open(f'{out}_compose.json', 'w'), indent=1)
print('HKR_COMPOSE', json.dumps(report))
