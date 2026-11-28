#!/usr/bin/env python3
"""The meteor's molten cracks: Meshy painted the crack network as thin light lines but no heat. Find the lines (local
luminance ridges of the 4K paint), paint them hot orange-yellow in the base colour and make them the emission mask,
then refill the gutters. Run after maps.py, before the export stage (finish.sh <prop> --from export).
Usage: meteor_glow.py [prop]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, grey_dilation, label

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
from gutter_fill import coverage, pad  # noqa: E402
from texture_quality import accessor, read_glb  # noqa: E402

Image.MAX_IMAGE_PIXELS = None


def crack_mask(rgb):
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    ridge = lum - gaussian_filter(lum, 4.0)
    low, high = np.percentile(ridge, [90, 98.5])
    mask = np.clip((ridge - low) / (high - low), 0, 1)
    # Keep the connected crack lines; drop the speckle of the paint's fine grain.
    parts, count = label(grey_dilation(mask, size=(3, 3)) > 0.15)
    sizes = np.bincount(parts.ravel())
    mask *= (sizes[parts] >= 40) & (parts > 0)
    return gaussian_filter(grey_dilation(mask, size=(2, 2)), 0.7)


def main(name):
    glow = json.loads((KIT / 'props.json').read_text())[name]['glow']
    maps = KIT / 'work' / name / 'maps'
    raw = np.asarray(Image.open(maps / 'base_raw.png').convert('RGB'), np.float32) / 255
    mask = crack_mask(raw)
    base = np.asarray(Image.open(maps / 'basecolor.png').convert('RGB'), np.float32)
    hot = np.array([255, 168, 70], np.float32)
    # The crust between the cracks darkens a little so the heat reads.
    base = base * (0.82 + 0.18 * (1 - mask[..., None])) * (1 - mask[..., None]) + hot * mask[..., None]
    emission = gaussian_filter(mask, 1.2)
    emission = np.clip(emission * 1.2, 0, 1)[..., None] * np.asarray(glow['color'], np.float32)
    emission = np.asarray(Image.fromarray(emission.astype(np.uint8)).resize((1024, 1024), Image.LANCZOS))
    document, binary = read_glb(KIT / 'meshy' / name / 'upload_v1.glb')
    prim = document['meshes'][0]['primitives'][0]
    uv = accessor(document, binary, prim['attributes']['TEXCOORD_0'])
    tri_uv = uv[accessor(document, binary, prim['indices']).astype(np.intp).reshape(-1, 3)]
    for array, path in ((np.clip(base + .5, 0, 255).astype(np.uint8), maps / 'basecolor.png'),
                        (emission, maps / 'emissive.png')):
        covered = coverage(tri_uv, array.shape[0], array.shape[1])
        Image.fromarray(pad(array, covered)).save(path, optimize=True)
    print('METEOR_GLOW crack share', round(float((mask > 0.3).mean()) * 100, 2), '% of texels')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'hh_meteor_rock')
