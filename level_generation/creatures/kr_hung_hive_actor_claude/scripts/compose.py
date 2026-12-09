#!/usr/bin/env python3
"""C-03 Hung Hive: compose the Meshy 4K paint on its locked layout (as kr_pruner_claude/scripts/compose.py).
`scripts/compose.py <layout> <job>` writes textures/: base.png (graded, 2K), orm.png (1K), normal.png (1K), mask.png
(R comb, G housing; 1K), emission.png (the comb's glow: its brighter cells; 1K), variants.json (palette.yml `hung`:
kr_hung_hive; its kr_hung_seed_pod skin waits for C-42's own body) and regions.json; gutter fill last.

Regions: the comb is the amber honeycomb on the two halves (hue 18-60 degrees, saturated); the housing is the bone
ceramic of the ribs, cap and finial (the rest of the halves); the Stalk bone's verdigris stem and ring stay outside
every channel (unchanged).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
sys.path.insert(0, str(SHARED))
import palette  # noqa: E402
from texels import pad, raster  # noqa: E402

SKINS = ['kr_hung_hive']


def main():
    layout_name, job_name = sys.argv[1:3]
    layout = PROJECT / 'work' / layout_name
    job = PROJECT / 'meshy' / job_name
    dst = PROJECT / 'textures'
    dst.mkdir(exist_ok=True)
    atlas = np.load(layout / 'layout.npz')
    primary = atlas['primary']
    uv = atlas['uv'][primary]
    np.savez_compressed(layout / 'primary_uv.npz', uv=uv)
    groups = json.loads((layout / 'groups.json').read_text())
    bone = np.array([groups[int(b)] for b in atlas['bone'][primary]])
    size = 2048
    face, _ = raster(uv, size)
    covered = face >= 0
    on_halves = np.isin(bone, ('Half_L', 'Half_R'))[np.maximum(face, 0)] & covered

    def source(name, mode):
        with Image.open(job / f'texture_urls_0_{name}.png') as image:
            return np.asarray(image.convert(mode).resize((size, size), Image.Resampling.LANCZOS), np.float32) / 255

    def save(name, values, resolution=size):
        full = pad(np.clip(values, 0, 1), covered)
        image = Image.fromarray(np.rint(full * 255).astype(np.uint8))
        if resolution != size:
            image = image.resize((resolution, resolution), Image.Resampling.LANCZOS)
        image.save(dst / f'{name}.png')

    save('base', source('base_color', 'RGB'))
    subprocess.run([sys.executable, str(SHARED / 'grade_basecolor.py'), '--ao', str(layout / 'ao.png'), '--fine', '1.0',
                    '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.10',
                    str(dst / 'base.png')], check=True)
    colour = np.asarray(Image.open(dst / 'base_graded.png').convert('RGB'), np.float32) / 255
    hsv = np.asarray(Image.fromarray(np.rint(colour * 255).astype(np.uint8)).convert('HSV'), np.float32) / 255
    hue, sat, val = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    comb = on_halves & (hue >= 18) & (hue <= 60) & (sat >= 0.45) & (val >= 0.18)
    housing = on_halves & ~comb
    regions = np.stack((comb, housing, np.zeros_like(comb)), axis=-1).astype(np.float32)
    regions = pad(regions, covered)
    regions = np.asarray(Image.fromarray(np.rint(regions * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),
                         np.float32) / 255
    lum = (np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)
           @ np.array([0.2126, 0.7152, 0.0722]))
    glow = np.where(comb, np.clip((lum - np.quantile(lum[comb], 0.35)) * 3.0, 0, 1), 0)
    roughness = np.clip(source('roughness', 'L'), 0.3, 0.9)
    with Image.open(layout / 'ao.png') as image:
        ao = np.asarray(image.convert('L').resize((size, size), Image.Resampling.BILINEAR), np.float32) / 255
    save('orm', np.stack((ao, roughness, np.zeros_like(ao)), axis=-1), 1024)
    normal = source('normal', 'RGB') * 2 - 1
    normal[..., 1] *= -1
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-3)
    save('normal', normal * 0.5 + 0.5, 1024)
    save('mask', regions, 1024)
    save('emission', np.repeat(glow[..., None], 3, axis=-1), 1024)
    save('base', colour)
    ranges = [palette.region_range(lum, regions[..., c] * covered) for c in range(2)]
    pal = palette.load()
    ramps = {skin: palette.skin_ramps('hung', skin, ranges, pal) for skin in SKINS}
    (dst / 'variants.json').write_text(json.dumps({'variants': SKINS, 'materials': [
        {'base': 'Hive_Body', 'prefix': 'Hive_Body', 'mask': 'mask.png', 'ramps': ramps}]}, indent=1) + '\n')
    subprocess.run([sys.executable, str(SHARED / 'gutter_fill.py'), str(layout / 'primary_uv.npz'),
                    *[str(dst / f'{name}.png') for name in ('base', 'orm', 'normal', 'mask', 'emission')],
                    '--in-place'], check=True)
    stats = {'comb': round(float(comb[covered].mean()), 4), 'housing': round(float(housing[covered].mean()), 4),
             'ranges': [[round(v, 4) for v in r] for r in ranges]}
    (dst / 'regions.json').write_text(json.dumps(stats, indent=1) + '\n')
    print('composed', stats)


if __name__ == '__main__':
    main()
