#!/usr/bin/env python3
"""C-02 Pruner: compose the Meshy 4K paint on its locked layout (TEXTURE_QUALITY_PASS.md; lanes/C.md 6.2 steps 3, 5).
Plain python3. `scripts/compose.py <layout> <job>` writes textures/: base.png (graded, 2K), orm.png (R AO, G roughness,
B metallic 0; 1K), normal.png (glTF +y up, 1K), mask.png (R shell, G fittings, B moss; 1K), variants.json (the
palette's ramps for kr_pruner_a/b/c, from kr_shared/palette.yml: the palette is an input here, never a later tool)
and regions.json. Every map gets the nearest-texel gutter fill last.

Regions: fittings are the faces of the Arm and blade bones plus the Hull's bronze pieces (eye rim, nose knob, belly
eyelet: picked by position); moss is the paint's yellow-green on the other faces; shell is the rest. The colour is
downsampled once from 4K to 2K and graded gently (--fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06
--saturation 1.15).
"""
import colorsys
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

H0 = 0.48
BRONZE_SPHERES = [((0.0, -0.404, H0 + 0.01), 0.085),     # eye rim
                  ((0.0, -0.425, H0 - 0.072), 0.045),    # nose knob
                  ((0.0, 0.06, H0 - 0.165), 0.045)]      # belly eyelet
FITTING_BONES = ('Arm', 'Blade_Upper', 'Blade_Lower')
SKINS = ['kr_pruner_a', 'kr_pruner_b', 'kr_pruner_c']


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
    centre = atlas['xyz'][primary].mean(1)
    fitting_face = np.isin(bone, FITTING_BONES)
    for point, radius in BRONZE_SPHERES:
        fitting_face |= np.linalg.norm(centre - np.array(point), axis=1) < radius

    size = 2048
    face, _ = raster(uv, size)
    covered = face >= 0
    by_face = np.maximum(face, 0)

    def source(name, mode, resolution=size):
        with Image.open(job / f'texture_urls_0_{name}.png') as image:
            return np.asarray(image.convert(mode).resize((resolution, resolution), Image.Resampling.LANCZOS),
                              np.float32) / 255

    def save(name, values, resolution=size):
        full = pad(np.clip(values, 0, 1), covered)
        image = Image.fromarray(np.rint(full * 255).astype(np.uint8))
        if resolution != size:
            image = image.resize((resolution, resolution), Image.Resampling.LANCZOS)
        image.save(dst / f'{name}.png')

    save('base', source('base_color', 'RGB'))
    subprocess.run([sys.executable, str(SHARED / 'grade_basecolor.py'), '--ao', str(layout / 'ao.png'), '--fine', '1.0',
                    '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                    str(dst / 'base.png')], check=True)
    colour = np.asarray(Image.open(dst / 'base_graded.png').convert('RGB'), np.float32) / 255
    hsv = np.asarray(Image.fromarray(np.rint(colour * 255).astype(np.uint8)).convert('HSV'), np.float32) / 255
    hue, sat, val = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    moss = (hue >= 50) & (hue <= 105) & (sat >= 0.30) & (val >= 0.12)
    fittings = fitting_face[by_face] & covered
    moss &= ~fittings & covered
    shell = covered & ~fittings & ~moss
    regions = np.stack((shell, fittings, moss), axis=-1).astype(np.float32)
    # Pad like the colour, then a one-texel feather (CLAUDE_CREATURE_TEXTURES.md "Pad the mask like the colour").
    regions = pad(regions, covered)
    mask_image = Image.fromarray(np.rint(regions * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    regions = np.asarray(mask_image, np.float32) / 255

    roughness = np.clip(source('roughness', 'L'), 0.35, 0.9)
    with Image.open(layout / 'ao.png') as image:
        ao = np.asarray(image.convert('L').resize((size, size), Image.Resampling.BILINEAR), np.float32) / 255
    save('orm', np.stack((ao, roughness, np.zeros_like(ao)), axis=-1), 1024)
    normal = source('normal', 'RGB') * 2 - 1
    normal[..., 1] *= -1                       # Meshy +y down -> glTF +y up
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-3)
    save('normal', normal * 0.5 + 0.5, 1024)
    save('mask', regions, 1024)
    save('base', colour)

    # Ramps from the palette on the graded paint's own luminance range per region.
    lum = (np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)
           @ np.array([0.2126, 0.7152, 0.0722]))
    ranges = []
    for channel in range(3):
        weight = regions[..., channel] * covered
        ranges.append(palette.region_range(lum, weight))
    pal = palette.load()
    ramps = {skin: palette.skin_ramps('pruners', skin, ranges, pal) for skin in SKINS}
    (dst / 'variants.json').write_text(json.dumps({'variants': SKINS, 'materials': [
        {'base': 'Pruner_Body', 'prefix': 'Pruner_Body', 'mask': 'mask.png', 'ramps': ramps}]}, indent=1) + '\n')
    subprocess.run([sys.executable, str(SHARED / 'gutter_fill.py'), str(layout / 'primary_uv.npz'),
                    *[str(dst / f'{name}.png') for name in ('base', 'orm', 'normal', 'mask')], '--in-place'],
                   check=True)
    stats = {'shell': round(float(shell[covered].mean()), 4), 'fittings': round(float(fittings[covered].mean()), 4),
             'moss': round(float(moss[covered].mean()), 4), 'ranges': [list(map(lambda v: round(v, 4), r))
                                                                        for r in ranges]}
    (dst / 'regions.json').write_text(json.dumps(stats, indent=1) + '\n')
    print('composed', stats)


if __name__ == '__main__':
    main()
