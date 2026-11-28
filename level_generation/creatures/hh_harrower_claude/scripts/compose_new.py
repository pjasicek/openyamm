"""New-look maps from a 4K Meshy paint on a locked texture-pass layout (hh_overseer: the hellworld repaint, H-3/H-4).
Unlike tp_compose.py (which pins the approved look), the paint IS the new look: nothing is toned to the old colours.

1. Paint (base colour) 4K -> S once (Lanczos), padded, gentle grade (grade_basecolor.py: fine 1.0, local 0.3, AO 0.5,
   contrast 1.06, saturation 1.15).
2. Classes per texel from the graded paint (HSV rules in classes.json of the set): flesh, chitin, leather, bone, ember.
   Region mask channels (texpass config 'regions': ordered class names, at most four) are those classes' soft
   weights, padded into the gutters; bone and ember stay out of every channel (they never change per tier).
3. Emission mask (half size): the ember class x brightness, plus optional 'emit_extra' rules.
4. Normal: Meshy normal (+y down -> glTF +y up), tilt scaled to p90 'normal_tilt' (0.35).
5. Metal/roughness (glTF ORM): R = AO, G = Meshy roughness clamped to 'rough' range per class, B = 0.
6. Burn map: the approved one carried by tp_resample.py (<approved>_burn_map.png), if any.

Usage: compose_new.py <approved prefix (tp_resample out)> <ao png> <out prefix> <job> [<job2>:<prim>...]
       a second job paints only the triangles of the given atlas primitive (gear: none; kept for weapons' grips).
Writes <out>_{basecolor,normal,metal_rough,region_mask,emission,burn_map,classes}.png and <out>_compose.json.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import tp_common as C
import texlib
from region_variants import write_mask

cfg = C.config()
approved, ao_path, out, job = sys.argv[1:5]
S = cfg.get('size', 2048)
M = C.PROJECT / 'meshy'
rules = cfg['classes']           # {name: {"h": [lo, hi] deg (wraps), "s": [lo, hi], "v": [lo, hi]}} in order


def load(path, size=S, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


r = np.load(f'{approved}_raster{S}.npz')
cov = r['tri_id'] >= 0
paint = texlib.pad(load(M / job / 'texture_urls_0_base_color.png'), cov)
raw = f'{out}_raw.png'
Image.fromarray(np.clip(paint + 0.5, 0, 255).astype(np.uint8)).save(raw)
subprocess.run([sys.executable, str(C.CREATURES / 'claude_shared' / 'grade_basecolor.py'), '--ao', ao_path,
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation',
                str(cfg.get('saturation', 1.15)), raw], check=True)
graded = np.asarray(Image.open(f'{out}_raw_graded.png').convert('RGB'), np.float32)
primitive_finishes = cfg.get('primitive_finishes', {})
if primitive_finishes:
    # The separate plate, sash and grip meshes identify their materials even on deep red paint.
    primitive = np.load(C.lod0_path(cfg))['prim'][np.maximum(r['tri_id'], 0)]
    luminance = graded @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    for index, finish in primitive_finishes.items():
        if 'tint' not in finish:      # class only: the new paint keeps its colour
            continue
        selected = (primitive == int(index)) & cov
        graded[selected] = luminance[selected, None] * np.asarray(finish['tint'], np.float32)
graded = texlib.pad(graded, cov)
Image.fromarray(np.clip(graded + 0.5, 0, 255).astype(np.uint8)).save(f'{out}_basecolor.png')

# ---- classes (soft): HSV of a lightly blurred copy so specks do not flip class
blur = np.stack([ndimage.gaussian_filter(graded[..., c], 1.2) for c in range(3)], -1) / 255
mx, mn = blur.max(-1), blur.min(-1)
v = mx
s = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
rr, gg, bb = blur[..., 0], blur[..., 1], blur[..., 2]
d = np.maximum(mx - mn, 1e-5)
h = np.where(mx == rr, ((gg - bb) / d) % 6, np.where(mx == gg, (bb - rr) / d + 2, (rr - gg) / d + 4)) * 60


def band(x, lo, hi, soft):
    return np.clip(np.minimum(x - lo, hi - x) / soft + 0.5, 0, 1)


def hue_band(lo, hi, soft=8.0):
    if lo <= hi:
        return band(h, lo, hi, soft)
    return np.maximum(band(h, lo, 360 + soft, soft), band(h, -soft, hi, soft))


weights = {}
left = np.ones((S, S), np.float32)
for name, rule in rules.items():           # first matching rule wins (soft): weight taken from what is left
    w = np.ones((S, S), np.float32)
    if 'h' in rule:
        w *= hue_band(*rule['h'])
    if 's' in rule:
        w *= band(s, rule['s'][0], rule['s'][1], 0.06)
    if 'v' in rule:
        w *= band(v, rule['v'][0], rule['v'][1], 0.04)
    w = np.minimum(w, left)
    left -= w
    weights[name] = w
weights[cfg.get('fallback', 'flesh')] = weights.get(cfg.get('fallback', 'flesh'), 0) + left
for index, finish in primitive_finishes.items():
    selected = (primitive == int(index)) & cov
    for name in weights:
        weights[name][selected] = float(name == finish['class'])
for name in weights:
    weights[name] = ndimage.gaussian_filter(weights[name], 0.8) * cov
palette = {'flesh': (170, 40, 50), 'chitin': (90, 50, 140), 'bone': (230, 215, 170), 'ember': (255, 140, 0),
           'leather': (120, 60, 30)}
vis = np.zeros((S, S, 3), np.float32)
for name, w in weights.items():
    vis += w[..., None] * np.array(palette.get(name, (0, 200, 200)), np.float32)
Image.fromarray(np.clip(vis, 0, 255).astype(np.uint8)).save(f'{out}_classes.png')
area = {k: round(float(w[cov].mean()), 4) for k, w in weights.items()}

regions = cfg.get('regions', [])
MS = cfg.get('mask_size', S // 2)
# The four channels are independent regions. Resizing them as translucent RGBA erases RGB where A is zero.
write_mask([texlib.pad(weights[name], cov) for name in regions], f'{out}_region_mask.png', MS)

# ---- emission: ember class x brightness (gamma narrows to the hot core)
lum = graded @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255
emit = weights.get('ember', np.zeros((S, S), np.float32)) * np.clip((lum - 0.25) / 0.5, 0, 1)
emit = texlib.pad(emit[..., None], cov)[..., 0]
ES = cfg.get('emission_size', S // 2)
Image.fromarray(np.clip(emit * 255 + 0.5, 0, 255).astype(np.uint8), 'L').resize(
    (ES, ES), Image.Resampling.BOX).save(f'{out}_emission.png')

# ---- normal
n = load(M / job / 'texture_urls_0_normal.png') / 127.5 - 1
n[..., 1] *= -1
tilt = np.linalg.norm(n[..., :2], axis=-1)
k = cfg.get('normal_tilt', 0.35) / max(float(np.percentile(tilt[cov], 90)), 1e-6)
k = float(np.clip(k, 0.15, 1.0))
n[..., :2] *= k
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n = texlib.pad(n, cov)
NS = cfg.get('normal_size', S // 2)
Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize(
    (NS, NS), Image.Resampling.LANCZOS).save(f'{out}_normal.png')

# ---- ORM: R AO, G roughness (per class range), B metallic 0
ao = np.asarray(Image.open(ao_path).convert('L').resize((S, S), Image.Resampling.BILINEAR), np.float32) / 255
rough_path = M / job / 'texture_urls_0_roughness.png'
rough = load(rough_path, mode='L') / 255 if rough_path.exists() else np.full((S, S), 0.7, np.float32)
lo_r = np.zeros((S, S), np.float32)
hi_r = np.zeros((S, S), np.float32)
ranges = cfg.get('rough', {'flesh': [0.45, 0.8], 'chitin': [0.35, 0.7], 'bone': [0.55, 0.9], 'ember': [0.4, 0.7],
                           'leather': [0.6, 0.95]})
for name, w in weights.items():
    a, b = ranges.get(name, [0.5, 0.9])
    lo_r += w * a
    hi_r += w * b
tot = np.maximum(sum(weights.values()), 1e-4)
rough = np.clip(rough, lo_r / tot, hi_r / tot)
orm = np.stack([ao, rough, np.zeros_like(ao)], -1)
orm = texlib.pad(orm, cov)
Image.fromarray(np.clip(orm * 255 + 0.5, 0, 255).astype(np.uint8)).resize(
    (NS, NS), Image.Resampling.BILINEAR).save(f'{out}_metal_rough.png')

if Path(f'{approved}_burn_map.png').exists():
    shutil.copyfile(f'{approved}_burn_map.png', f'{out}_burn_map.png')
report = {'class_share': area, 'normal_scale': round(k, 3), 'regions': regions,
          'emission_share': round(float((emit > 0.2)[cov].mean()), 4)}
json.dump(report, open(f'{out}_compose.json', 'w'), indent=1)
print('COMPOSED', out, json.dumps(report))
