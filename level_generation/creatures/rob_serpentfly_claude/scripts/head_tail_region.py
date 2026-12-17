#!/usr/bin/env python3
"""rob_serpentfly: add region channel 3 "head plus tail end" to the body materials only (the Plague Serpentfly's
purple head and its body fading from green to dark blue towards the tail).

add_region.py appends a ramp to every material that carries a mask, and the wing materials have one region against
the body's three, so it refuses this model; this project script does the same thing for the body alone, using
add_region.py's and gradient_channel.py's own functions (imported, not changed):

- channel = max(ch 0 scales, ch 1 belly) x max(tail, head). The body hangs in an S with the head on top, so the tail
  weight is a smoothstep of the bind-pose height y (full at --tail-full, none at --tail-none); the head points +z, so
  the head weight is a smoothstep of z (--head-full / --head-none) times a smoothstep of y (--head-y-full /
  --head-y-none: the lower S loop also reaches +z). Coordinates are rasterised per texel in UV space.
- ramp: add_region's rule (fit_ramps to the base colour; listed skins get their `mid` etc., others the identity).

    head_tail_region.py <in.glb> <out.glb> <spec.json> --tail-full -0.35 --tail-none -0.10 --head-full 0.19
        --head-none 0.15 --head-y-full 0.08 --head-y-none 0.0 [--preview out.png]"""
import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import gradient_channel as gc  # noqa: E402
import region_variants as rv  # noqa: E402

ar, xt = gc.ar, gc.xt
CH = 3


def fill(coord):
    from scipy import ndimage
    known = ~np.isnan(coord)
    for _ in range(6):
        c = np.where(known, coord, 0.0)
        k = known.astype(np.float32)
        cs = ndimage.uniform_filter(c, 3)
        ks = ndimage.uniform_filter(k, 3)
        grow = ~known & (ks > 0)
        coord = np.where(grow, cs / np.maximum(ks, 1e-6), coord)
        known = known | grow
    return coord, known


def step(v, none, full):
    t = np.clip((v - none) / (full - none), 0, 1)
    return t * t * (3 - 2 * t)


ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('spec')
for k in ('tail-full', 'tail-none', 'head-full', 'head-none', 'head-y-full', 'head-y-none'):
    ap.add_argument('--' + k, type=float, required=True)
ap.add_argument('--preview')
a = ap.parse_args()
spec = json.load(open(a.spec))
doc, binary = xt.read(a.src)
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
mat_skins = {}
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
            mat_skins.setdefault(m['material'], set()).update(variants[i] for i in m['variants'])
groups = {}
for mi, mat in enumerate(doc['materials']):
    ex = mat.get('extras', {})
    if 'openyamm_region_mask' in ex and mat['name'].startswith(tuple(spec['material_prefixes'])):
        key = (mat['pbrMetallicRoughness']['baseColorTexture']['index'], ex['openyamm_region_mask']['index'])
        groups.setdefault(key, []).append(mi)
if len(groups) != 1:
    raise SystemExit(f'expected one body atlas, found {len(groups)}')
(base_tex, mask_tex), mats = next(iter(groups.items()))
base = np.asarray(Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][base_tex]['source'])))
                  .convert('RGB'), np.float64) / 255
src = doc['textures'][mask_tex]['source']
mask_img = Image.open(io.BytesIO(ar.image_bytes(doc, binary, src))).convert('RGBA')
arr = np.asarray(mask_img).copy()
if arr[..., CH].max() > 0:
    raise SystemExit(f'channel {CH} is already used (run drop_channel.py first)')
y, known = fill(gc.raster_coordinate(doc, binary, mats, mask_img.size, 1))
z, _ = fill(gc.raster_coordinate(doc, binary, mats, mask_img.size, 2))
tail = np.nan_to_num(step(y, a.tail_none, a.tail_full))
head = np.nan_to_num(step(z, a.head_none, a.head_full) * step(y, a.head_y_none, a.head_y_full))
t = np.where(known, np.maximum(tail, head), 0.0)
body = np.maximum(arr[..., 0], arr[..., 1]).astype(np.float64)
arr[..., CH] = np.round(body * t).astype(np.uint8)
out = io.BytesIO()
Image.fromarray(arr, 'RGBA').save(out, 'PNG', optimize=True)
binary = ar.replace_image(doc, binary, src, out.getvalue())
print(f'mask texture {mask_tex}: channel {CH} above half on {(arr[..., CH] > 127).sum()} texels '
      f'(head {((body > 127) & (head > 0.5)).sum()}, tail {((body > 127) & (tail > 0.5)).sum()})')
if a.preview:
    Image.fromarray(arr[..., CH]).save(a.preview)
# ramp, add_region's rule: identity fitted to the base colour over the region at full weight
H, W = base.shape[:2]
wfull = np.asarray(Image.fromarray(arr[..., CH]).resize((W, H), Image.BILINEAR), np.float64) / 255
identity, report = rv.fit_ramps(base, {'id': base}, wfull)
identity = identity['id']
lum = rv.luminance(base)[wfull >= 0.9]
lo, hi = identity['range']
tt = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1)
stops = np.array([xt.luminance(c) for c in identity['colors']])
reference = float(np.interp(tt * 15, np.arange(16), stops).mean())
print(f'identity fit {report["id"]}, reference luminance {reference:.4f}')
for mi in mats:
    ramps = doc['materials'][mi]['extras']['openyamm_region_ramps']
    if len(ramps) != CH:
        raise SystemExit(f'material {doc["materials"][mi]["name"]}: {len(ramps)} ramps, channel {CH}')
    rule = next((spec['skins'][s] for s in mat_skins.get(mi, set()) if s in spec['skins']), None)
    ramps.append(ar.coloured_ramp(identity, rule, reference) if rule else identity)
doc, binary = rv._compact(doc, bytes(binary))
xt.write(a.dst, doc, binary)
print('WROTE', a.dst)
