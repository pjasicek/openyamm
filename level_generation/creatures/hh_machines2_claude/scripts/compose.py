"""Compose a machine's Meshy 4K paint (downsampled once to 2K) on its locked layout: graded colour, ORM, normal,
emission mask and the region mask (R chitin, G bone, B sinew) with one identity variant. -- <model> <layout> <job>"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(PROJECT.parent / 'hh_overseer_claude/scripts'))
from texlib import raster, pad
from region_variants import fit_ramps

VARIANT = {'siege': 'siege_a', 'bulwark': 'bulwark', 'cannon': 'great_cannon', 'column': 'capacitor',
           'conduit': 'conduit'}
model, layout_name, job_name = sys.argv[1:4]
layout = PROJECT / 'work' / layout_name
job = PROJECT / 'meshy' / job_name
dst = PROJECT / 'textures' / model
dst.mkdir(parents=True, exist_ok=True)
atlas = np.load(layout / 'layout.npz')
prim = atlas['primary']
uv = atlas['uv'][prim]
np.savez_compressed(layout / 'primary_uv.npz', uv=uv)
size = 2048
indices, _ = raster(uv, size)
covered = indices >= 0
by_face = np.maximum(indices, 0)
names = atlas['material'][prim]
glow_face = np.array([any(k in n for k in ('Energy', 'Glow', 'Lens')) for n in names])[by_face] & covered


def source(name, mode):
    with Image.open(job / ('texture_urls_0_' + name + '.png')) as im:
        return np.asarray(im.convert(mode).resize((size, size), Image.Resampling.LANCZOS), np.float32) / 255


def save(name, values, resolution=size):
    full = pad(np.clip(values, 0, 1), covered)
    img = Image.fromarray(np.rint(full * 255).astype(np.uint8))
    if resolution != size:
        img = img.resize((resolution, resolution), Image.Resampling.LANCZOS)
    img.save(dst / (name + '.png'))


save('base', source('base_color', 'RGB'))
subprocess.run([sys.executable, SHARED / 'grade_basecolor.py', '--ao', layout / 'ao.png', '--fine', '1.0', '--local',
                '0.35', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.06', dst / 'base.png'],
               check=True)
colour = np.asarray(Image.open(dst / 'base_graded.png').convert('RGB'), np.float32) / 255
r, g, b = colour.transpose(2, 0, 1)
lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
green = (g > b * 2.0) & (g > 0.5) & (g >= r * 0.92)  # Kreegan green reads yellow-green after the grade
violet = (b > g * 1.3) & (r > g * 1.1) & (lum > 0.33)
glow_colour = green | (violet if model == 'conduit' else False)
bone = (lum > 0.30) & (r >= b) & (r - b < 0.33) & (r - g < 0.22) & ~glow_colour & ~glow_face
flesh = (r > g * 1.6) & (r > b * 1.3) & (r > 0.10) & ~bone & ~glow_colour & ~glow_face
chitin = ~(bone | flesh | glow_colour | glow_face)
emission = np.where(glow_face, 0.75 + 0.25 * lum / max(float(lum[glow_face].max()) if glow_face.any() else 1, 1e-3),
                    np.where(glow_colour, np.clip((lum - 0.25) * 2.2, 0, 1), 0))
roughness = np.clip(source('roughness', 'L'), 0.38, 0.86)
metal = source('metallic', 'L')
metallic = np.where((metal > 0.5) & chitin & (lum < 0.25), 0.55, 0.0)
gold = (r > g * 1.12) & (g > b * 1.25) & (lum > 0.25) & ~glow_colour
if model == 'cannon':
    metallic = np.where(gold, 0.8, metallic)
with Image.open(layout / 'ao.png') as im:
    ao = np.asarray(im.convert('L').resize((size, size), Image.Resampling.BILINEAR), np.float32) / 255
save('orm', np.stack((ao, roughness, metallic), axis=-1), 1024)
normal = source('normal', 'RGB') * 2 - 1
normal[..., 1] *= -1
slope = np.linalg.norm(normal[..., :2], axis=-1) / np.maximum(normal[..., 2], 0.08)
normal[..., :2] *= min(1.0, 0.40 / max(np.quantile(slope[covered], 0.90), 0.001))
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 0.001)
save('normal', normal * 0.5 + 0.5, 1024)
save('emission', emission, 1024)
regions = np.stack((chitin, bone, flesh), axis=-1).astype(np.float32) * covered[..., None]
save('mask', regions, 1024)
save('base', colour)
variant = VARIANT[model]
ramps = []
for channel in range(3):
    m = regions[::4, ::4, channel]
    base = colour[::4, ::4]
    if (m > 0.9).sum() < 100:
        m = np.ones_like(m) * covered[::4, ::4]
    fits, _ = fit_ramps(base, {variant: base}, m)
    ramps.append(fits[variant])
body = f'HM_{model}_Body'
(dst / 'variants.json').write_text(json.dumps({'variants': [variant], 'materials': [
    {'base': body, 'prefix': body, 'mask': 'mask.png', 'ramps': {variant: ramps}}]}, indent=1) + '\n')
subprocess.run([sys.executable, SHARED / 'gutter_fill.py', layout / 'primary_uv.npz',
                *[dst / (x + '.png') for x in ['base', 'orm', 'normal', 'emission', 'mask']], '--in-place'], check=True)
stats = {k: round(float(v[covered].mean()), 4) for k, v in
         [('chitin', chitin), ('bone', bone), ('flesh', flesh), ('glow_colour', glow_colour), ('glow_face', glow_face),
          ('gold', gold)]}
(dst / 'regions.json').write_text(json.dumps(stats, indent=1) + '\n')
print('composed', model, stats)
