#!/usr/bin/env python3
"""Pull a prop's chitin back to the Hesper palette on its existing paint (no new Meshy job).

Meshy painted several Kreegan props' chitin plates saturated red. The concepts (and MM6's Hive) have purple-black,
triangle-tessellated chitin with plum highlights only; red flesh only in the gaps between plates and on the lower
body; ivory bone. This regrades work/<prop>/maps/basecolor.png in place (from the untouched copy
basecolor_paint.png, so it can be re-run):

- region: where on the model the chitin is (props.json `chitin`: `y_min`/`y_max`/`r_max` in metres of the upload,
  `end_faces_flesh`: faces turned to +-X stay flesh), found per texel by rasterising the upload's UV triangles;
- bone: ivory texels (green close to red, bright) are kept;
- gaps: thin bright saturated red lines (the seams between plates, veins) are kept red;
- the rest of the region is remapped by its own luminance onto near-black purple (sRGB about 50, 30, 56 at the
  region's median), with plum on the brightest edges. Gutters are refilled after.
Usage: chitin_grade.py <prop>  (then finish.sh <prop> --from export, or the chest's finish_chest.sh)"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
sys.path.insert(0, str(REPO / 'level_generation/props/items_claude/view_model_weapons_20261114/scripts'))
from gutter_fill import coverage, pad  # noqa: E402
from texture_quality import accessor, read_glb  # noqa: E402
from post import rasterize  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
PURPLE = np.array([50, 30, 56], np.float32)
PLUM = np.array([96, 58, 102], np.float32)
MASK = 1024


def upload_triangles(name, version):
    doc, binary = read_glb(KIT / 'meshy' / name / f'upload_{version}.glb')
    prim = doc['meshes'][0]['primitives'][0]
    index = accessor(doc, binary, prim['indices']).astype(np.intp).reshape(-1, 3)
    return accessor(doc, binary, prim['attributes']['POSITION'])[index], accessor(doc, binary, prim['attributes']['TEXCOORD_0'])[index]


def region_mask(rule, xyz, uv):
    faces, bary = rasterize(uv, MASK)
    inside = faces >= 0
    pos = np.einsum('hwk,hwkc->hwc', bary, xyz[np.maximum(faces, 0)])
    normal = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    normal = normal[np.maximum(faces, 0)]
    region = inside.astype(np.float32)
    radius = np.hypot(pos[..., 0], pos[..., 2])
    if 'y_min' in rule:
        region *= np.clip((pos[..., 1] - rule['y_min']) / 0.04 + 0.5, 0, 1)
    if 'y_max' in rule:
        region *= np.clip((rule['y_max'] - pos[..., 1]) / 0.04 + 0.5, 0, 1)
    if 'r_max' in rule:
        region *= np.clip((rule['r_max'] - radius) / 0.08 + 0.5, 0, 1)
    if rule.get('end_faces_flesh'):
        region *= np.clip((0.75 - np.abs(normal[..., 0])) / 0.15, 0, 1)
    return gaussian_filter(region, 1.0), inside


def main(name):
    entry = json.loads((KIT / 'props.json').read_text())[name]
    rule = entry['chitin']
    maps = KIT / 'work' / name / 'maps'
    original = maps / 'basecolor_paint.png'
    if not original.exists():
        shutil.copy2(maps / 'basecolor.png', original)
    rgb = np.asarray(Image.open(original).convert('RGB'), np.float32)
    size = rgb.shape[0]
    xyz, uv = upload_triangles(name, entry.get('layout_version', 'v1'))
    region, inside = region_mask(rule, xyz, uv)
    region = np.clip(zoom(region, size / MASK, order=1), 0, 1)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # Ivory bone: green close to red and bright.
    bone = np.clip((g / np.maximum(r, 1) - 0.55) / 0.12, 0, 1) * np.clip((lum - 70) / 30, 0, 1)
    # Gaps between the plates: thin lines brighter and redder than their surroundings.
    scale = size / 2048
    redness = r - np.maximum(g, b)
    lift = redness - gaussian_filter(redness, 5 * scale)
    gap = np.clip((lift - 18) / 22, 0, 1) * np.clip((redness - 60) / 40, 0, 1)
    gap = gaussian_filter(gap, 0.8 * scale)
    weight = region * (1 - bone) * (1 - gap)
    median = np.median(lum[(region > 0.5) & (bone < 0.5)])
    k = np.clip(lum / max(median, 1), 0.3, 1.9)[..., None]
    chitin = PURPLE * np.minimum(k, 1.3)
    plum = np.clip((k - 1.3) / 0.6, 0, 1)
    chitin = chitin * (1 - plum) + PLUM * plum
    out = rgb * (1 - weight[..., None]) + chitin * weight[..., None]
    covered = coverage(uv, size, size)
    Image.fromarray(pad(np.clip(out + 0.5, 0, 255).astype(np.uint8), covered)).save(maps / 'basecolor.png', optimize=True)
    lit = out[weight > 0.8]
    print('CHITIN', name, 'regraded share', round(float((weight > 0.5)[covered].mean()) * 100, 1), '% of the atlas;',
          'gaps kept', round(float(((gap > 0.5) & (region > 0.5))[covered].mean()) * 100, 1), '%; chitin median sRGB',
          np.round(np.median(lit, axis=0)).astype(int).tolist() if len(lit) else None)


if __name__ == '__main__':
    main(sys.argv[1])
