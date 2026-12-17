"""Body texture set of one rob_soldier tier from its 4K Meshy retexture on the locked layout work/uv_rob1.npz
(TEXTURE_QUALITY_PASS.md section 0): colour 4K -> 2K once (Lanczos), normal 4K -> 1K (measured to the glTF +y-up
convention, tilt p90 matched to the base's normal map, never raised), metal/roughness 1K as the base's
(R = AO, G = roughness floored at 128, B = 0: no metallic texels, they render black without specular), then the
gentle grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15).
Region mask and ramps are a separate step (tier_regions.py); gutter_fill.py runs last on every map.

Usage (project folder): python3 scripts/compose_tier.py <tier a|b|c> <meshy job dir>
Writes textures/rob_<t>_raw.png, rob_<t>_raw_graded.png, rob_<t>_normal_1k.png, rob_<t>_metal_rough_1k.png and
textures/rob_<t>_compose.json."""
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

tier, job = sys.argv[1], (HERE / sys.argv[2]).resolve()
T = HERE / 'textures'
layout = np.load(HERE / 'work' / 'uv_rob1.npz')


def coverage(size):
    path = HERE / 'work' / f'raster{size}.npz'
    if not path.exists():
        tri_id, bary = texlib.raster(layout['uv'], size)
        np.savez_compressed(path, tri_id=tri_id, bary=bary)
    return np.load(path)['tri_id'] >= 0


def load(path, size, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


cov2, cov1 = coverage(2048), coverage(1024)
report = {'tier': tier, 'job': str(job.relative_to(HERE))}
src = Image.open(job / 'texture_urls_0_base_color.png')
report['meshy_size'] = list(src.size)
col = load(job / 'texture_urls_0_base_color.png', 2048)
Image.fromarray(texlib.pad(col, cov2).round().astype(np.uint8)).save(T / f'rob_{tier}_raw.png')

# normal
n = load(job / 'texture_urls_0_normal.png', 2048) / 127.5 - 1
conv = NM.measure(np.clip((n + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    n[..., 1] *= -1
base_n = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_normal_1k.png').convert('RGB'), np.float32) / 127.5 - 1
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

# metal / roughness (R AO, G roughness, B metal 0), as the base
rough = load(job / 'texture_urls_0_roughness.png', 1024, 'L')
ao = load(T / 'tp_ao_2k.png', 1024, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov1).round().astype(np.uint8)).save(T / f'rob_{tier}_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov1]))

subprocess.run([sys.executable, str(HERE.parent / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(T / 'tp_ao_2k.png'),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                str(T / f'rob_{tier}_raw.png')], check=True)
report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'
json.dump(report, open(T / f'rob_{tier}_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(report))
