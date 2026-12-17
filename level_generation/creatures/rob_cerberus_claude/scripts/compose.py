"""Cerberus body texture set from the 4K Meshy retexture (TEXTURE_QUALITY_PASS.md section 0), on the hound layout
(work/layout.npz, make_layout.py): colour 4K -> 2K once (Lanczos); normal 4K -> 1K, measured to the glTF +y-up
convention, its tilt p90 matched to the base's normal map (never raised); metal/roughness 1K as the base's (R = baked AO
of the hound, G = roughness floored at 128, B = 0); then the gentle grade (grade_basecolor.py --fine 0.6 --local 0.3
--ao-strength 0.5 --contrast 1.04 --saturation 1.0: the muzzle keeps a faint scale grain in the masters, so a lighter fine pass (0.6), no extra
fine contrast and no saturation push). Region mask, ramps and emission are regions.py; gutter_fill.py runs last.

Usage: compose.py <meshy job dir relative to the project>
Writes textures/cerb_raw.png, cerb_raw_graded.png, cerb_normal_1k.png, cerb_metal_rough_1k.png, cerb_compose.json."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO / 'tools'))
import texlib  # noqa: E402
import normal_map_convention as NM  # noqa: E402

job = (HERE / sys.argv[1]).resolve()
T = HERE / 'textures'


def coverage(size):
    return np.load(HERE / 'work' / f'raster{size}.npz')['tri_id'] >= 0


def load(path, size, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


cov2, cov1 = coverage(2048), coverage(1024)
report = {'job': str(job.relative_to(HERE))}
report['meshy_size'] = list(Image.open(job / 'texture_urls_0_base_color.png').size)
col = load(job / 'texture_urls_0_base_color.png', 2048)
Image.fromarray(texlib.pad(col, cov2).round().astype(np.uint8)).save(T / 'cerb_raw.png')

n = load(job / 'texture_urls_0_normal.png', 2048) / 127.5 - 1
conv = NM.measure(np.clip((n + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    n[..., 1] *= -1
base_n = np.asarray(Image.open(HERE / 'base' / 'textures' / '00_hound_normal_1k.png').convert('RGB'),
                    np.float32) / 127.5 - 1
target = float(np.percentile(np.linalg.norm(base_n[..., :2], axis=-1), 90))
current = float(np.percentile(np.linalg.norm(n[..., :2], axis=-1)[cov2], 90))
k = min(1.0, target / max(current, 1e-6))
n[..., :2] *= k
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n = texlib.pad(n, cov2)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((1024, 1024),
                                                                                         Image.Resampling.LANCZOS)
nimg.save(T / 'cerb_normal_1k.png')
report['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                    'base_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

rough = load(job / 'texture_urls_0_roughness.png', 1024, 'L')
ao = load(T / 'hound_ao_2k.png', 1024, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov1).round().astype(np.uint8)).save(T / 'cerb_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov1]))

subprocess.run([sys.executable, str(HERE.parent / 'claude_shared' / 'grade_basecolor.py'), '--ao',
                str(T / 'hound_ao_2k.png'), '--fine', '0.6', '--local', '0.3', '--ao-strength', '0.5', '--contrast',
                '1.04', '--saturation', '1.0', str(T / 'cerb_raw.png')], check=True)
report['grade'] = 'fine 0.6 local 0.3 ao 0.5 contrast 1.04 saturation 1.0'
json.dump(report, open(T / 'cerb_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(report))
