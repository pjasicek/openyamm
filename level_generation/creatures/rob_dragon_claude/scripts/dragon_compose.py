#!/usr/bin/env python3
"""rob_dragon T2R (lane B3): one texture set (body, wings or head) of tier A from its 4K Meshy retexture, as
rise_of_baa/scripts/l6_compose.py does for one-layout families, on that set's locked layout:
colour 4K -> 2K once (Lanczos), normal 4K -> 1K (glTF +y, tilt p90 matched to the base's normal map of that set, never
raised), metal/roughness 1K (R = AO, G = roughness floored at 128, B = 0), then the gentle grade
(grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15).
The whole-dragon upload put the other two sets into a free square of this set's atlas: those texels lie outside the
set's own charts and are dropped by the gutter pad.
Run with TEXPASS=<the set's config> (texpass.json body, texpass_wings.json, texpass_head.json).
Usage: dragon_compose.py <set: body|wings|head>
Writes textures/rob_<set>_a_raw.png, _raw_graded.png, _normal_1k.png, _metal_rough_1k.png, _compose.json and the
coverage rasters work/raster_<set><size>.npz."""
import json
import subprocess
import sys

import numpy as np
from PIL import Image

import tp
import texlib

sys.path.insert(0, str(tp.REPO / 'tools'))
import normal_map_convention as NM  # noqa: E402

SET = sys.argv[1]
HERE, CREATURES = tp.HERE, tp.CREATURES
T = HERE / 'textures'
JOB = HERE / 'meshy' / f'retexture_{SET}_a_v1'
layout = np.load(HERE / tp.CFG['layout'])
pre = f'rob_{SET}_a'


def coverage(size):
    path = HERE / 'work' / f'raster_{SET}{size}.npz'
    if not path.exists():
        tri_id, bary = texlib.raster(layout['uv'], size)
        np.savez_compressed(path, tri_id=tri_id, bary=bary)
    return np.load(path)['tri_id'] >= 0


def load(path, size, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


def base_normal():
    path = HERE / 'base' / 'textures' / f'base_normal_{SET}.png'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        g = tp.Glb(HERE / 'base' / f'{tp.CFG["targets"][0][1]}.glb')
        mi, pi = tp.layout_prims(g.doc)[0]
        images = tp.material_images(g.doc, g.doc['meshes'][mi]['primitives'][pi]['material'])
        g.image(images['normal']).convert('RGB').save(path)
    return np.asarray(Image.open(path).convert('RGB'), np.float32) / 127.5 - 1


cov2, cov1 = coverage(2048), coverage(1024)
report = {'set': SET, 'job': str(JOB.relative_to(HERE)), 'layout': tp.CFG['layout']}
report['meshy_size'] = list(Image.open(JOB / 'texture_urls_0_base_color.png').size)
col = load(JOB / 'texture_urls_0_base_color.png', 2048)
Image.fromarray(texlib.pad(col, cov2).round().astype(np.uint8)).save(T / f'{pre}_raw.png')

n = load(JOB / 'texture_urls_0_normal.png', 2048) / 127.5 - 1
conv = NM.measure(np.clip((n + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    n[..., 1] *= -1
base_n = base_normal()
target = float(np.percentile(np.linalg.norm(base_n[..., :2], axis=-1), 90))
current = float(np.percentile(np.linalg.norm(n[..., :2], axis=-1)[cov2], 90))
k = min(1.0, target / max(current, 1e-6))
n[..., :2] *= k
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n = texlib.pad(n, cov2)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((1024, 1024),
                                                                                         Image.Resampling.LANCZOS)
nimg.save(T / f'{pre}_normal_1k.png')
report['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                    'base_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

ao_path = T / f'tp_{SET}_ao_2k.png'
rough = load(JOB / 'texture_urls_0_roughness.png', 1024, 'L')
ao = load(ao_path, 1024, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov1).round().astype(np.uint8)).save(T / f'{pre}_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov1]))

subprocess.run([sys.executable, str(CREATURES / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(ao_path),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                str(T / f'{pre}_raw.png')], check=True)
report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'
json.dump(report, open(T / f'{pre}_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(report))
