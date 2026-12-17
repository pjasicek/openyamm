"""Head-fix lane: 1K maps of the new head set (or tier A's hair) from a 4K Meshy retexture on hf_uv.py's layouts, after
rise_of_baa/scripts/l6_compose_head.py (TEXTURE_QUALITY_PASS.md): colour 4K -> 1K once (Lanczos); the body's gentle
grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15, with the
layout's own AO); normal 4K -> 1K (glTF +y up, tilt p90 matched to --normal-ref, never raised); metal/roughness
(R = AO, G = roughness floored at 128, B = 0); gutter_fill.py last on every final map. No seam gain: the head shell
is its own loose part (face, ears and neck in one paint), and A's hair and ears come from the same paint as A's head.

--quad head|hair: tier A's upload put the head layout in the top-left quarter and the hair layout in the top-right
quarter of one 4K paint; the quarter is cut out first (2K each).
Usage: hf_compose_head.py <meshy job dir> <uv npz> <ao png> <out prefix> [--quad head|hair] --normal-ref <png>
Writes <prefix>_raw.png, _raw_graded.png, _final_{basecolor,normal,metal_rough}.png, _compose.json."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import texlib  # noqa: E402
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / 'tools'))
import normal_map_convention as NM  # noqa: E402
CS = HERE.parents[1] / 'claude_shared'
Image.MAX_IMAGE_PIXELS = None

ap = argparse.ArgumentParser()
ap.add_argument('job')
ap.add_argument('uv')
ap.add_argument('ao')
ap.add_argument('prefix')
ap.add_argument('--quad', default='none')
ap.add_argument('--normal-ref', required=True)
a = ap.parse_args()
S = 1024
job = Path(a.job)
pre = Path(a.prefix)
pre.parent.mkdir(parents=True, exist_ok=True)
lay = np.load(a.uv)
tri_id, _ = texlib.raster(lay['uv'], S)
cov = tri_id >= 0
Image.fromarray(cov.astype(np.uint8) * 255).save(f'{pre}_coverage.png')


def crop(img):
    if a.quad == 'none':
        return img
    w, h = img.size
    box = (0, 0, w // 2, h // 2) if a.quad == 'head' else (w // 2, 0, w, h // 2)
    return img.crop(box)


def load(name, mode='RGB'):
    im = crop(Image.open(job / name).convert(mode))
    return im


rep = {'job': str(job), 'uv': a.uv, 'quad': a.quad}
col = load('texture_urls_0_base_color.png')
rep['meshy_size'] = list(Image.open(job / 'texture_urls_0_base_color.png').size)
rep['crop_size'] = list(col.size)
raw = np.asarray(col.resize((S, S), Image.Resampling.LANCZOS), np.float32)
Image.fromarray(texlib.pad(raw, cov).round().astype(np.uint8)).save(f'{pre}_raw.png')
subprocess.run([sys.executable, str(CS / 'grade_basecolor.py'), '--ao', a.ao, '--fine', '1.0', '--local', '0.3',
                '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15', f'{pre}_raw.png'], check=True)
rep['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'

big = np.asarray(load('texture_urls_0_normal.png'), np.float32) / 127.5 - 1
conv = NM.measure(np.clip((big + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    big[..., 1] *= -1
cov_big = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize(big.shape[:2][::-1], Image.NEAREST)) > 0
ref = np.asarray(Image.open(a.normal_ref).convert('RGB'), np.float32) / 127.5 - 1
target = float(np.percentile(np.linalg.norm(ref[..., :2], axis=-1), 90))
current = float(np.percentile(np.linalg.norm(big[..., :2], axis=-1)[cov_big], 90))
k = min(1.0, target / max(current, 1e-6))
big[..., :2] *= k
big[..., 2] = np.sqrt(np.clip(1 - (big[..., :2] ** 2).sum(-1), 0.0025, 1))
big /= np.linalg.norm(big, axis=-1, keepdims=True)
nimg = Image.fromarray(np.clip((big + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((S, S),
                                                                                         Image.Resampling.LANCZOS)
n = np.asarray(nimg, np.float32) / 127.5 - 1
n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8))
nimg.save(f'{pre}_final_normal.png')
rep['normal'] = {'meshy_convention': round(float(conv), 3), 'out_convention': round(float(NM.measure(np.asarray(nimg))), 3),
                 'ref_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

rough = np.asarray(load('texture_urls_0_roughness.png', 'L').resize((S, S), Image.Resampling.LANCZOS), np.float32)
ao = np.asarray(Image.open(a.ao).convert('L').resize((S, S), Image.Resampling.LANCZOS), np.float32)
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(mr.round().astype(np.uint8)).save(f'{pre}_final_metal_rough.png')
rep['roughness_p50'] = float(np.median(rough[cov]))
Image.open(f'{pre}_raw_graded.png').convert('RGB').save(f'{pre}_final_basecolor.png')
subprocess.run([sys.executable, str(CS / 'gutter_fill.py'), a.uv, f'{pre}_final_basecolor.png',
                f'{pre}_final_normal.png', f'{pre}_final_metal_rough.png', '--in-place'], check=True)
json.dump(rep, open(f'{pre}_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(rep))
