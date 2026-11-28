#!/usr/bin/env python3
"""Stage 3 (numpy): the Meshy 4K paint on our UVs -> the finished maps in work/<prop>/maps/.

- basecolor.png 2048, or the original 4096 for a large landmark: gentle grade (TEXTURE_QUALITY_PASS.md step 5:
  AO 0.5, fine 1.0, local 0.3, contrast 1.06, saturation 1.15), dark floor lifted softly towards sRGB 28;
- emissive.png 1024, or full size on the two giant landmarks (props with `glow`): the paint's own hot texels (hue band of the glow colour, bright and
  saturated) times the raw colour, so the glow costs no new paint;
- normal.png at the chosen colour resolution (1024 below 300 units): convert Meshy's +y-down map to glTF and renormalise;
- mr.png 1024: R occlusion, G roughness, B metallic (binary at 0.5);
- nearest-texel gutter re-fill last on every map (gutter_fill.py, the upload's UVs).
Usage: maps.py <prop> [retex job]"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from prop_emission import emission_from_paint

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PROJECT, '..', '..', '..', '..'))
SHARED = os.path.join(REPO, 'level_generation', 'creatures', 'claude_shared')
sys.path.insert(0, SHARED)
from gutter_fill import coverage, pad  # noqa: E402
from texture_quality import accessor, read_glb  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
name = sys.argv[1]
entry = json.load(open(os.path.join(PROJECT, 'props.json')))[name]
version = entry.get('layout_version', 'v1')
job = sys.argv[2] if len(sys.argv) > 2 else f'{name}_retex_{version}'
src = os.path.join(PROJECT, 'meshy', 'meshy', job)
work = os.path.join(PROJECT, 'work', name)
out = os.path.join(work, 'maps')
os.makedirs(out, exist_ok=True)


def load(kind):
    return Image.open(os.path.join(src, f'texture_urls_0_{kind}.png'))


def save(array, path):
    Image.fromarray(np.clip(array + 0.5, 0, 255).astype(np.uint8)).save(path, optimize=True)


surface_pixels = entry.get('surface_pixels', 2048)
master = load('base_color').convert('RGB')
assert min(master.size) >= surface_pixels, f'{name}: native paint is smaller than the requested surface'
raw = master.resize((surface_pixels, surface_pixels), Image.LANCZOS)
raw.save(os.path.join(out, 'base_raw.png'))
subprocess.run([sys.executable, os.path.join(SHARED, 'grade_basecolor.py'), '--ao', os.path.join(work, 'ao.png'),
                '--fine', '1.0', '--local', '0.3', '--local-sigma', str(16 * surface_pixels / 2048),
                '--ao-sigma', str(2 * surface_pixels / 2048), '--ao-strength', '0.5', '--contrast', '1.06', '--saturation',
                '1.15', os.path.join(out, 'base_raw.png')], check=True)
graded = np.asarray(Image.open(os.path.join(out, 'base_raw_graded.png')).convert('RGB'), np.float32)
lum = graded @ np.array([0.2126, 0.7152, 0.0722], np.float32)
floor = 28.0
lift = np.where(lum < floor * 1.5, (floor * 1.5 - lum) / (floor * 1.5) * floor * 0.6, 0.0)
base = graded + lift[..., None]
tint = entry.get('grade', {})
if tint:
    lum = base @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    base = (lum[..., None] + tint.get('saturation', 1.0) * (base - lum[..., None])) * tint.get('gain', 1.0)
    base = np.maximum(base, 22.0)
save(base, os.path.join(out, 'basecolor.png'))

glow = entry.get('glow')
if glow:
    if entry.get('detail_surface') == 'landmark':
        emission = emission_from_paint(raw, glow, surface_pixels)
    else:
        # Keep the original colour filtering and cutoffs of the smaller emitters.
        emission = emission_from_paint(master.resize((2048, 2048), Image.LANCZOS), glow, 1024)
        if glow.get('membrane'):
            # H-62: the whole membrane glows with the eggs behind it (the red_membrane transmission), at this weight.
            membrane = emission_from_paint(master.resize((2048, 2048), Image.LANCZOS),
                                           dict(glow, hue='red_membrane'), 1024)
            emission = np.maximum(emission, glow['membrane'] * membrane)
    save(emission, os.path.join(out, 'emissive.png'))
    if glow.get('cell_tint'):
        # V-C1: Meshy painted the sac's cells orange; recolour the glowing cells (the emission band) toward the
        # bile yellow-green of the masters (H-61), keeping the paint's own luminance.
        from scipy.ndimage import gaussian_filter
        band = np.asarray(Image.fromarray(np.uint8(np.clip(emission.max(-1), 0, 255))).resize(
            (base.shape[1], base.shape[0]), Image.BILINEAR), np.float32) / 255
        band = np.clip(gaussian_filter(band, 1.5) / max(float(np.percentile(band[band > 0.02], 90)) if (band > 0.02).any() else 1, 1e-3), 0, 1)
        tint = np.asarray(glow['cell_tint'], np.float32)
        tint = tint / (tint @ np.array([0.2126, 0.7152, 0.0722], np.float32))
        lum_b = base @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        recol = np.clip(lum_b[..., None] * tint * glow.get('cell_gain', 1.0), 0, 255)
        base = base * (1 - band[..., None]) + recol * band[..., None]
        save(base, os.path.join(out, 'basecolor.png'))
        print('CELL_TINT share', round(float((band > 0.5).mean()) * 100, 2), '%')

nsize = 1024 if entry['height'] < 300 else surface_pixels
normal = np.asarray(load('normal').convert('RGB').resize((nsize, nsize), Image.LANCZOS), np.float32) / 127.5 - 1
normal[..., 1] *= -1
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
save((normal + 1) * 127.5, os.path.join(out, 'normal.png'))

rough = np.asarray(load('roughness').convert('L').resize((1024, 1024), Image.LANCZOS), np.float32)
if 'roughness' in tint:
    rough = np.clip(rough * 0.25 + tint['roughness'] * 255 * 0.75, 0, 255)
metal = np.asarray(load('metallic').convert('L').resize((1024, 1024), Image.LANCZOS), np.float32)
metal = np.where(metal >= 128, 255.0, 0.0)
ao = np.asarray(Image.open(os.path.join(work, 'ao.png')).convert('L').resize((1024, 1024), Image.BILINEAR), np.float32)
save(np.stack([ao, rough, metal], -1), os.path.join(out, 'mr.png'))
print('METAL share', round(float((metal > 0).mean()) * 100, 1), '% ROUGH median', float(np.median(rough)))

document, binary = read_glb(os.path.join(PROJECT, 'meshy', name, f'upload_{version}.glb'))
tris = []
for mesh in document['meshes']:
    for prim in mesh['primitives']:
        uv = accessor(document, binary, prim['attributes']['TEXCOORD_0'])
        idx = accessor(document, binary, prim['indices']).astype(np.intp).reshape(-1, 3)
        tris.append(uv[idx])
tri_uv = np.concatenate(tris)
for file in os.listdir(out):
    if file in ('basecolor.png', 'emissive.png', 'normal.png', 'mr.png'):
        path = os.path.join(out, file)
        image = np.asarray(Image.open(path))
        covered = coverage(tri_uv, image.shape[0], image.shape[1])
        Image.fromarray(pad(image, covered)).save(path, optimize=True)
print('MAPS_DONE', name)
