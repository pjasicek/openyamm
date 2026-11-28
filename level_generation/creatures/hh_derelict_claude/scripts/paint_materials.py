"""Compose the grafted Ancient machine's paint, alloy and flesh response, and cold sensor light on its locked UVs."""

import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(PROJECT.parent / 'hh_overseer_claude/scripts'))
from texlib import raster, pad
from region_variants import fit_ramps

model, layout_name, job_name = sys.argv[1:4]
layout = PROJECT / 'work' / layout_name
job = PROJECT / 'meshy' / job_name
dst = PROJECT / 'textures' / model
dst.mkdir(exist_ok=True)
atlas = np.load(layout / 'layout.npz')
size = 2048
indices, _ = raster(atlas['uv'], size)
covered = indices >= 0
by_face = np.maximum(indices, 0)
graft = atlas['graft'][by_face]
materials = atlas['material']
sensor_faces = np.array(
    [any(part in name.lower() for part in ('glow', 'lens', 'energy')) for name in materials]
)
sensor = sensor_faces[by_face]
resin_faces = np.array(['resin' in name.lower() for name in materials])
resin = resin_faces[by_face]


def source(name, mode):
    with Image.open(job / ('texture_urls_0_' + name + '.png')) as im:
        return np.asarray(im.convert(mode).resize((size, size), Image.Resampling.LANCZOS), np.float32) / 255


def save(name, values, resolution=size):
    full = pad(np.clip(values, 0, 1), covered)
    img = Image.fromarray(np.rint(full * 255).astype(np.uint8))
    if resolution != size:
        img = img.resize((resolution, resolution), Image.Resampling.LANCZOS)
    img.save(dst / (name + '.png'))


paint = source('base_color', 'RGB')
save('base', paint)
subprocess.run(
    [
        sys.executable,
        SHARED / 'grade_basecolor.py',
        '--ao',
        layout / 'ao.png',
        '--fine',
        '1.0',
        '--local',
        '0.3',
        '--ao-strength',
        '0.5',
        '--contrast',
        '1.04',
        '--saturation',
        '1.03',
        dst / 'base.png',
    ],
    check=True,
)
colour = np.asarray(Image.open(dst / 'base_graded.png').convert('RGB'), np.float32) / 255
red, green, blue = colour.transpose(2, 0, 1)
# Graft facets are authoritative. The paint also colours the old cast-in resin and infections on the case.
flesh = (
    ((graft == 1) | ((red > green * 1.42) & (red > blue * 1.18) & (red > 0.15)))
    & ~sensor
    & (graft != 2)
    & (graft != 3)
)
chitin = (
    ((graft == 3) | (resin & ~flesh) | ((blue > green * 1.30) & (red > green * 1.28)))
    & ~sensor
    & (graft != 2)
    & ~flesh
)
bone = graft == 2
alloy = ~(flesh | chitin | bone | sensor)
# A little continuous variation from the Meshy roughness remains on every material.
roughness = source('roughness', 'L')
roughness = np.where(alloy, np.clip(roughness, 0.32, 0.81), np.clip(roughness, 0.42, 0.84))
metallic = np.where(alloy, np.clip(source('metallic', 'L'), 0.58, 0.92), 0.0)
with Image.open(layout / 'ao.png') as im:
    ao = np.asarray(im.convert('L').resize((size, size), Image.Resampling.BILINEAR), np.float32) / 255
save('orm', np.stack((ao, roughness, metallic), axis=-1), 1024)
normal = source('normal', 'RGB') * 2 - 1
normal[..., 1] *= -1
slope = np.linalg.norm(normal[..., :2], axis=-1) / np.maximum(normal[..., 2], 0.08)
normal[..., :2] *= min(1.0, 0.38 / max(np.quantile(slope[covered], 0.90), 0.001))
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 0.001)
save('normal', normal * 0.5 + 0.5, 1024)
blue_lit = (blue > green * 1.03) & (blue > red * 1.46) & (blue > 0.58) & ~(flesh | chitin | bone)
emissive = np.where(sensor, 0.7 + blue * 0.3, np.where(blue_lit, (blue - 0.55) * 1.5, 0))
save('emission', emissive, 1024)
regions = np.stack((alloy, flesh, chitin), axis=-1).astype(np.float32)
save('mask', regions, 1024)
save('base', colour)
variants = {'drone': ['hdr_a', 'hdr_b'], 'sentinel': ['sentinel_a', 'sentinel_b']}.get(model)
if variants:
    ramps = {key: [] for key in variants}
    # A second set of ramps darkens the Ancient alloy and deepens the flesh and chitin on the heavier machine.
    for channel, weights in enumerate(([0.81, 0.88, 0.98], [0.96, 0.70, 0.71], [0.77, 0.81, 1.04])):
        mask = regions[::4, ::4, channel] * covered[::4, ::4]
        base = colour[::4, ::4]
        fits, _ = fit_ramps(
            base, {variants[0]: base, variants[1]: np.clip(base * np.asarray(weights), 0, 1)}, mask
        )
        for key in variants:
            ramps[key].append(fits[key])
    (dst / 'variants.json').write_text(
        json.dumps(
            {
                'variants': variants,
                'materials': [
                    {'base': 'HH_Ancient', 'prefix': 'HH_Ancient', 'mask': 'mask.png', 'ramps': ramps}
                ],
            },
            indent=2,
        )
        + '\n'
    )
files = [dst / (x + '.png') for x in ['base', 'orm', 'normal', 'emission', 'mask']]
subprocess.run(
    [sys.executable, SHARED / 'gutter_fill.py', layout / 'layout.npz', *files, '--in-place'], check=True
)
(dst / 'regions.json').write_text(
    json.dumps(
        {
            k: round(float(v[covered].mean()), 4)
            for k, v in [
                ('alloy', alloy),
                ('flesh', flesh),
                ('chitin', chitin),
                ('bone', bone),
                ('sensor', sensor),
            ]
        },
        indent=2,
    )
    + '\n'
)
