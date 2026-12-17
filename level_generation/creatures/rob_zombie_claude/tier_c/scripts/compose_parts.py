"""Parts texture set of tier C (helmet + boot on one layout, work/uv_parts_v1.npz) from the two 4K Meshy retextures:
each texel takes the paint of the job that painted its face (helmet faces parts 10-13, boot 14); 4K -> 2K once
(Lanczos), gutters padded; gentle grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.04
--saturation 1.0, own AO bake textures/ao_parts_2k.png); normal 2K (glTF +Y, tilt p90 capped 0.3); metal/roughness
2K: R specular mask (helmet steel 0.6, goggle rims 0.6, lenses 0.85, strap 0.2, boot leather 0.25), G Meshy roughness
floored at 110 (lenses 60), B 0. Writes textures/parts_c_{raw,raw_graded,normal,metal_rough}.png, parts_c_compose.json.
Usage: python3 compose_parts.py"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path(__file__).resolve().parents[1]
REPO = C.parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO / 'tools'))
import texlib  # noqa: E402
import normal_map_convention as NM  # noqa: E402

T = C / 'textures'
uv = np.load(C / 'work' / 'uv_parts_v1.npz')['uv']
part = np.load(C / 'work' / 'parts_v1.npz')['part']
S = 2048
tid, _ = texlib.raster(uv, S)
cov = tid >= 0
fpart = np.where(cov, part[np.maximum(tid, 0)], 0)
# texels outside every chart take the nearest chart's part (for the job choice in the gutters)
_, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
fpart_n = fpart[iy, ix]
helm = fpart_n != 14
JOBS = {'helmet': C.parent / 'meshy' / 'retexture_helmet_c_v1', 'boot': C.parent / 'meshy' / 'retexture_boot_c_v1'}


def load(path, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (S, S):
        img = img.resize((S, S), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


def pick(name, mode='RGB'):
    a, b = load(JOBS['helmet'] / name, mode), load(JOBS['boot'] / name, mode)
    return np.where(helm[..., None] if a.ndim == 3 else helm, a, b)


rep = {'jobs': {k: str(v.relative_to(C.parent)) for k, v in JOBS.items()}}
col = pick('texture_urls_0_base_color.png')
Image.fromarray(texlib.pad(col, cov).round().clip(0, 255).astype(np.uint8)).save(T / 'parts_c_raw.png')
n = pick('texture_urls_0_normal.png') / 127.5 - 1
conv = NM.measure(np.clip((n + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    n[..., 1] *= -1
cur = float(np.percentile(np.linalg.norm(n[..., :2], axis=-1)[cov], 90))
k = min(1.0, 0.3 / max(cur, 1e-6))
n[..., :2] *= k
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n = texlib.pad(n, cov)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8))
nimg.save(T / 'parts_c_normal.png')
rep['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                 'paint_p90_tilt': round(cur, 3), 'scale': round(k, 3)}
rough = pick('texture_urls_0_roughness.png', 'L')
spec = np.select([fpart_n == 10, fpart_n == 11, fpart_n == 12, fpart_n == 13], [0.6, 0.6, 0.85, 0.2], 0.25)
spec = ndimage.gaussian_filter(spec.astype(np.float32), 1.0) * 255
g = np.where(fpart_n == 12, 60, np.maximum(rough, 110))
mr = np.stack([spec, g, np.zeros_like(spec)], -1)
Image.fromarray(texlib.pad(mr, cov).round().clip(0, 255).astype(np.uint8)).save(T / 'parts_c_metal_rough.png')
rep['roughness_p50'] = float(np.median(rough[cov]))
subprocess.run([sys.executable, str(C.parents[1] / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(T / 'ao_parts_2k.png'),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.04', '--saturation', '1.0',
                str(T / 'parts_c_raw.png')], check=True)
rep['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.04 saturation 1.0'
json.dump(rep, open(T / 'parts_c_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(rep))
