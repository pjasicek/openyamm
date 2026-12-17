#!/usr/bin/env python3
"""Lane L6 (R families after the soldier pilot): body texture set of one tier from its 4K Meshy retexture on the
project's locked layout work/uv_rob1.npz (TEXTURE_QUALITY_PASS.md section 0), as rob_soldier_claude/scripts/
compose_tier.py: colour 4K -> 2K once (Lanczos), normal 4K -> 1K (glTF +y, tilt p90 matched to the base's normal map,
never raised), metal/roughness 1K (R = AO, G = roughness floored at 128, B = 0), then the gentle grade
(grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15).

Usage: l6_compose.py <family> <tier> <meshy job dir relative to the project>
Writes the project's textures/rob_<t>_raw.png, _raw_graded.png, _normal_1k.png, _metal_rough_1k.png, _compose.json."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
REPO = CREATURES.parents[1]
family, tier, job_rel = sys.argv[1:4]
HERE = CREATURES / f'rob_{family}_claude'
import os as _os, json as _json  # lane B2: layout, raster cache and AO from the texpass config
_CFG = _json.load(open(HERE / _os.environ.get('TEXPASS', 'texpass.json')))
LAYOUT = HERE / _CFG['layout']
RTAG = '_' + LAYOUT.stem
AO = HERE / _CFG.get('ao', 'textures/tp_ao_2k.png')
PFX = _CFG.get('paint_prefix', 'rob')
sys.path.insert(0, str(HERE / 'scripts'))
sys.path.insert(0, str(REPO / 'tools'))
import texlib  # noqa: E402
import normal_map_convention as NM  # noqa: E402
import tp  # noqa: E402

job = (HERE / job_rel).resolve()
T = HERE / 'textures'
layout = np.load(LAYOUT)


def coverage(size):
    path = HERE / 'work' / f'raster{size}{RTAG}.npz'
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
    """The base GLB's LOD0 normal map (the tilt reference), cached as base/textures/base_normal.png."""
    path = HERE / 'base' / 'textures' / 'base_normal.png'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        g = tp.Glb(HERE / 'base' / f'{tp.CFG["targets"][0][1]}.glb')
        mesh = g.doc['meshes'][tp.mesh_index(g.doc, tp.CFG['layout_meshes'][0])]
        images = tp.material_images(g.doc, mesh['primitives'][0]['material'])
        g.image(images['normal']).convert('RGB').save(path)
    return np.asarray(Image.open(path).convert('RGB'), np.float32) / 127.5 - 1


cov2, cov1 = coverage(2048), coverage(1024)
report = {'family': family, 'tier': tier, 'job': str(job.relative_to(HERE))}
src = Image.open(job / 'texture_urls_0_base_color.png')
report['meshy_size'] = list(src.size)
col = load(job / 'texture_urls_0_base_color.png', 2048)
Image.fromarray(texlib.pad(col, cov2).round().astype(np.uint8)).save(T / f'rob_{tier}_raw.png')

n = load(job / 'texture_urls_0_normal.png', 2048) / 127.5 - 1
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
nimg.save(T / f'rob_{tier}_normal_1k.png')
report['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                    'base_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

rough = load(job / 'texture_urls_0_roughness.png', 1024, 'L')
ao = load(AO, 1024, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov1).round().astype(np.uint8)).save(T / f'rob_{tier}_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov1]))

subprocess.run([sys.executable, str(CREATURES / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(AO),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                str(T / f'rob_{tier}_raw.png')], check=True)
report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'
json.dump(report, open(T / f'rob_{tier}_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(report))
