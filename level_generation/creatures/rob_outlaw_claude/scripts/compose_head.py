"""Head texture set of one rob_outlaw tier (copied from rob_soldier_claude, base head normal thf_head_normal_1k) from its 4K Meshy head retexture on the head layout work/uv_head1.npz
(texpass_head.json; TEXTURE_QUALITY_PASS.md section 0): colour 4K -> 1K once (Lanczos), normal 4K -> 1K (glTF +y up,
tilt p90 matched to the base head's normal map, never raised), metal/roughness 1K as the base's (R = head AO,
G = roughness floored at 128, B = 0), then the gentle grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength
0.5 --contrast 1.04 --saturation 1.05).

Usage (project folder): python3 scripts/compose_head.py <tier a|b|c> <meshy job dir>
Writes textures/rob_head_<t>_raw.png, _raw_graded.png, _normal_1k.png, _metal_rough_1k.png, _compose.json."""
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
S = 1024
layout = np.load(HERE / 'work' / 'uv_head1.npz')
rpath = HERE / 'work' / 'head1_raster1024.npz'
if not rpath.exists():
    tri_id, bary = texlib.raster(layout['uv'], S)
    np.savez_compressed(rpath, tri_id=tri_id, bary=bary)
cov = np.load(rpath)['tri_id'] >= 0
AO = T / 'tp_head_ao_1k.png'


def load(path, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (S, S):
        img = img.resize((S, S), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


report = {'tier': tier, 'job': str(job.relative_to(HERE)), 'layout': 'work/uv_head1.npz'}
report['meshy_size'] = list(Image.open(job / 'texture_urls_0_base_color.png').size)
col = load(job / 'texture_urls_0_base_color.png')
Image.fromarray(texlib.pad(col, cov).round().astype(np.uint8)).save(T / f'rob_head_{tier}_raw.png')

big = np.asarray(Image.open(job / 'texture_urls_0_normal.png').convert('RGB'), np.float32) / 127.5 - 1
conv = NM.measure(np.clip((big + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    big[..., 1] *= -1
cov_big = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize(big.shape[:2][::-1], Image.NEAREST)) > 0
base_n = np.asarray(Image.open(HERE / 'base' / 'textures' / 'thf_head_normal_1k.png').convert('RGB'), np.float32) / 127.5 - 1
target = float(np.percentile(np.linalg.norm(base_n[..., :2], axis=-1), 90))
current = float(np.percentile(np.linalg.norm(big[..., :2], axis=-1)[cov_big], 90))
k = min(1.0, target / max(current, 1e-6))
big[..., :2] *= k
big[..., 2] = np.sqrt(np.clip(1 - (big[..., :2] ** 2).sum(-1), 0.0025, 1))
big /= np.linalg.norm(big, axis=-1, keepdims=True)
nimg = Image.fromarray(np.clip((big + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((S, S), Image.Resampling.LANCZOS)
n = np.asarray(nimg, np.float32) / 127.5 - 1
n = texlib.pad(n, cov)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8))
nimg.save(T / f'rob_head_{tier}_normal_1k.png')
report['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                    'base_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

rough = load(job / 'texture_urls_0_roughness.png', 'L')
ao = load(AO, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov).round().astype(np.uint8)).save(T / f'rob_head_{tier}_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov]))

subprocess.run([sys.executable, str(HERE.parent / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(AO),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.04', '--saturation', '1.05',
                str(T / f'rob_head_{tier}_raw.png')], check=True)
report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.04 saturation 1.05'
json.dump(report, open(T / f'rob_head_{tier}_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(report))
