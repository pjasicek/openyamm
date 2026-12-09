#!/usr/bin/env python3
"""Emission by part (wave 2): the glowing parts of a prop (honey, sap, wax, embers, sight glasses, lamp lenses) are
chosen by boxes instead of by hue, so a warm glow does not light the copper and bronze round it.

Boxes come from work/<prop>/glow.json (written by a route-BP build script through bp_lib.write_glow: build coordinates
and the build's bounds) or from props.json `glow_boxes` (fractions 0..1 of the model's bounds, for route ST). Axes:
x right, y back, z up. A triangle of the locked upload glows when its centroid lies in a box (and, with `up`, its
normal's z is at least that). Its texels in maps/emissive.png become the box colour (default props.json glow colour)
times a little of the paint's own brightness, so the glow keeps the paint's ripples. With props.json glow hue `none`
the hue emission of maps.py is replaced, otherwise kept under the boxes (max). A box with `base` [r, g, b] (and
optional `rough` 0..1) also regrades its texels in maps/basecolor.png and maps/mr.png (honey, sap and wax read deep
amber and glossy instead of the paint's pale cream). Gutter re-fill last.
Usage: glow_parts.py <prop>"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KIT, '..', '..', 'creatures', 'claude_shared'))
from gutter_fill import coverage, pad  # noqa: E402
from texture_quality import accessor, read_glb  # noqa: E402

name = sys.argv[1]
entry = json.load(open(os.path.join(KIT, 'props.json')))[name]
work = os.path.join(KIT, 'work', name)
glow = entry.get('glow') or {}
spec = os.path.join(work, 'glow.json')
if os.path.exists(spec):
    data = json.load(open(spec))
    lo_b, hi_b = np.array(data['bounds'][0]), np.array(data['bounds'][1])
    boxes = []
    for b in data['boxes']:
        box = np.array(b['box'], float)
        frac = np.concatenate([(box[:3] - lo_b) / (hi_b - lo_b), (box[3:] - lo_b) / (hi_b - lo_b)])
        boxes.append(dict(b, frac=frac))
elif entry.get('glow_boxes'):
    boxes = [dict(b, frac=np.array(b['box'], float)) for b in entry['glow_boxes']]
else:
    print('GLOW_PARTS none for', name)
    sys.exit(0)

# props.json `glow_style` fills what a box leaves out (color, base, rough, gain), so the build's boxes stay plain.
boxes = [dict(entry.get('glow_style', {}), **b) for b in boxes]
doc, binary = read_glb(os.path.join(KIT, 'meshy', name, f"upload_{entry.get('layout_version', 'v1')}.glb"))
prim = doc['meshes'][0]['primitives'][0]
pos = accessor(doc, binary, prim['attributes']['POSITION'])
uv = accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
idx = accessor(doc, binary, prim['indices']).astype(np.int64).reshape(-1, 3)
p = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1)          # glTF -> x right, y back, z up
lo, hi = p.min(0), p.max(0)
f = (p - lo) / np.maximum(hi - lo, 1e-9)
tri = p[idx]
centroid = f[idx].mean(1)
normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
up = normal[:, 2] / np.maximum(np.linalg.norm(normal, axis=1), 1e-12)

maps = os.path.join(work, 'maps')
size = 1024
paint = np.asarray(Image.open(os.path.join(maps, 'basecolor.png')).convert('RGB').resize((size, size), Image.LANCZOS),
                   np.float32)
lum = paint @ np.array([0.2126, 0.7152, 0.0722], np.float32)
out = np.zeros((size, size, 3), np.float32)
picked = 0
for b in boxes:
    fr = b['frac']
    eps = 1e-4
    sel = np.all((centroid >= fr[:3] - eps) & (centroid <= fr[3:] + eps), axis=1)
    if b.get('up') is not None:
        sel &= up >= b['up']
    picked += int(sel.sum())
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    for t in idx[sel]:
        draw.polygon([(uv[k][0] * size, uv[k][1] * size) for k in t], fill=255)
    m = np.asarray(mask, np.float32)[..., None] / 255
    colour = np.asarray(b.get('color', glow.get('color', [255, 190, 80])), np.float32)
    shade = (0.55 + 0.45 * np.clip(lum / max(np.percentile(lum[m[..., 0] > 0], 90) if m.any() else 1, 1), 0, 1.2))
    out = np.maximum(out, m * colour * shade[..., None] * b.get('gain', 1.0))
    print('GLOW_BOX', b.get('what', ''), 'triangles', int(sel.sum()))
for file, channel in (('basecolor.png', None), ('mr.png', 1)):
    regrade = [b for b in boxes if (b.get('base') if channel is None else b.get('rough') is not None)]
    if not regrade:
        continue
    image = Image.open(os.path.join(maps, file)).convert('RGB')
    w, h = image.size
    a = np.asarray(image, np.float32)
    lum_map = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    for b in regrade:
        fr = b['frac']
        sel = np.all((centroid >= fr[:3] - 1e-4) & (centroid <= fr[3:] + 1e-4), axis=1)
        if b.get('up') is not None:
            sel &= up >= b['up']
        mask = Image.new('L', (w, h), 0)
        draw = ImageDraw.Draw(mask)
        for tr in idx[sel]:
            draw.polygon([(uv[k][0] * w, uv[k][1] * h) for k in tr], fill=255)
        m = np.asarray(mask, np.float32)[..., None] / 255
        if channel is None:
            ripple = 0.8 + 0.4 * np.clip(lum_map / max(np.percentile(lum_map, 99), 1), 0, 1)[..., None]
            a = a * (1 - m) + np.asarray(b['base'], np.float32) * ripple * m
        else:
            a[..., 1:2] = a[..., 1:2] * (1 - m) + b['rough'] * 255 * m
    covered_map = coverage(uv[idx], h, w)
    Image.fromarray(pad(np.clip(a + 0.5, 0, 255).astype(np.uint8), covered_map)).save(os.path.join(maps, file),
                                                                                      optimize=True)
    print('GLOW_REGRADE', file, len(regrade))
path = os.path.join(maps, 'emissive.png')
if glow.get('hue', 'none') != 'none' and os.path.exists(path):
    old = np.asarray(Image.open(path).convert('RGB').resize((size, size), Image.LANCZOS), np.float32)
    out = np.maximum(out, old)
image = np.clip(out + 0.5, 0, 255).astype(np.uint8)
covered = coverage(uv[idx], size, size)
Image.fromarray(pad(image, covered)).save(path, optimize=True)
print('GLOW_PARTS', name, 'triangles', picked, 'of', len(idx), 'share of texels',
      round(float((out.max(-1) > 20).mean()) * 100, 2), '%')
