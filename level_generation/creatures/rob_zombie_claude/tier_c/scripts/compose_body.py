"""Body texture set of tier C from the 4K Meshy retexture on the locked layout work/uv_body_v1.npz (TEXTURE_QUALITY_PASS
section 0), after rob_soldier_claude/scripts/compose_tier.py:
- colour 4K -> 2K once (Lanczos), gutters padded;
- the stump's wound paint near the new joint (faces of the right stump between the elbow and the cut, build_body DCUT)
  regraded to skin: red wound texels take the right upper arm's median skin colour times their own luminance ratio
  (Meshy's fine shading kept), 2-texel feathered mask;
- gentle grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15 with the
  layout's own AO bake);
- normal 4K -> 1K (glTF +Y measured, tilt p90 capped at the base's), metal/roughness 1K: R specular mask (wound 0.55,
  skin 0.3, cloth 0.12, smoothed), G roughness floored at 128, B 0 (no metal texels);
- class map work/body_classes_2k.npz (0 empty, 1 skin, 2 wound, 3 cloth-brown, 4 cloth-dark, 5 cloth-pale) for the shirt
  shell.
Writes textures/body_c_raw.png, body_c_raw_graded.png, body_c_normal_1k.png, body_c_metal_rough_1k.png, body_c_compose.json.
Usage: python3 compose_body.py"""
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

JOB = C.parent / 'meshy' / 'retexture_body_c_v1'
T = C / 'textures'
L = np.load(C / 'work' / 'uv_body_v1.npz')
d = np.load(C / 'work' / 'base_lod0.npz')
DCUT = 0.035


def raster(size):
    p = C / 'work' / f'raster_body_{size}.npz'
    if not p.exists():
        tri_id, bary = texlib.raster(L['uv'], size)
        np.savez_compressed(p, tri_id=tri_id, bary=bary)
    return np.load(p)['tri_id']


tid2, tid1 = raster(2048), raster(1024)
cov2, cov1 = tid2 >= 0, tid1 >= 0


def load(path, size, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (size, size):
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


rep = {'job': str(JOB.relative_to(C.parent)), 'meshy_size': list(Image.open(JOB / 'texture_urls_0_base_color.png').size)}
col = load(JOB / 'texture_urls_0_base_color.png', 2048)

# ---- classes
hsv = np.asarray(Image.fromarray(col.round().astype(np.uint8)).convert('HSV'), np.float32) / 255
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
wound = ((h < 0.035) | (h > 0.94)) & (s > 0.45) & (v > 0.18)
skin = ((h > 0.6) & (h < 0.95) & (s < 0.35) & (v > 0.3)) | ((s < 0.12) & (v > 0.45) & (col[..., 2] >= col[..., 0] - 6))
dark = (v < 0.22) & ~wound
pale = (s < 0.3) & (v > 0.55) & ~skin & ~wound
cls = np.full(col.shape[:2], 3, np.uint8)
cls[dark] = 4
cls[pale] = 5
cls[skin] = 1
cls[wound] = 2
cls[~cov2] = 0

# ---- stump faces between the elbow and the cut (base dump face indices -> layout rows)
rest = d['rest']
jn = [str(n) for n in d['joint_names']]
mR = rest[jn.index('B_R_Forearm')]
eR, aR = mR[:3, 3], mR[:3, 1] / np.linalg.norm(mR[:3, 1])
XM = 0.5 * (rest[jn.index('B_L_UpperArm')][0, 3] + rest[jn.index('B_R_UpperArm')][0, 3])
cen = d['pos'][d['tri']].mean(1)
t = (cen - eR) @ aR
r = np.linalg.norm((cen - eR) - np.outer(t, aR), axis=1)
stump = (d['comp'] == 1) & (cen[:, 0] < XM - 0.12) & (t > -0.03) & (t < DCUT + 0.01) & (r < 0.09)
upper = (d['comp'] == 1) & (cen[:, 0] < XM - 0.12) & (t > -0.2) & (t < -0.05) & (r < 0.1)
row = np.full(len(d['tri']), -1)
row[L['faces']] = np.arange(len(L['faces']))
stump_rows = row[stump]
stump_rows = stump_rows[stump_rows >= 0]
upper_rows = row[upper]
upper_rows = upper_rows[upper_rows >= 0]
in_stump = np.isin(tid2, stump_rows)
in_upper = np.isin(tid2, upper_rows) & skin
lum = col @ np.array([0.2126, 0.7152, 0.0722], np.float32)
ref = np.median(col[in_upper], 0)
ref_l = float(np.median(lum[in_upper]))
mask = (in_stump & (wound | (s > 0.3))).astype(np.float32)
mask = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(mask > 0, iterations=2).astype(np.float32), 1.0), 0, 1)
mask *= ndimage.binary_dilation(in_stump, iterations=3)
ratio = np.clip(lum / max(ref_l, 1), 0.55, 1.35)
skin_col = ref[None, None, :] * ratio[..., None]
col = col * (1 - mask[..., None]) + skin_col * mask[..., None]
rep['stump'] = {'faces': int(len(stump_rows)), 'texels_regraded': int((mask > 0.5).sum()), 'skin_ref_srgb': ref.round(1).tolist()}
cls[in_stump & (mask > 0.5)] = 1
np.savez_compressed(C / 'work' / 'body_classes_2k.npz', cls=cls)
rep['classes_pct'] = {k: round(float((cls == i).sum()) / max(cov2.sum(), 1) * 100, 2)
                      for i, k in enumerate(['empty', 'skin', 'wound', 'brown', 'dark', 'pale']) if i}
Image.fromarray(texlib.pad(col, cov2).round().clip(0, 255).astype(np.uint8)).save(T / 'body_c_raw.png')

# ---- normal
n = load(JOB / 'texture_urls_0_normal.png', 2048) / 127.5 - 1
conv = NM.measure(np.clip((n + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    n[..., 1] *= -1
TARGET = 0.25
cur = float(np.percentile(np.linalg.norm(n[..., :2], axis=-1)[cov2], 90))
k = min(1.0, TARGET / max(cur, 1e-6))
n[..., :2] *= k
n[..., 2] = np.sqrt(np.clip(1 - (n[..., :2] ** 2).sum(-1), 0.0025, 1))
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n = texlib.pad(n, cov2)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
nimg.save(T / 'body_c_normal_1k.png')
rep['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                 'paint_p90_tilt': round(cur, 3), 'scale': round(k, 3)}

# ---- metal / roughness: R specular mask by class, G roughness, B 0
rough = load(JOB / 'texture_urls_0_roughness.png', 1024, 'L')
c1 = np.asarray(Image.fromarray(cls).resize((1024, 1024), Image.NEAREST))
spec = np.select([c1 == 2, c1 == 1], [0.55, 0.3], 0.12).astype(np.float32)
spec = ndimage.gaussian_filter(spec, 1.0) * 255
mr = np.stack([spec, np.maximum(rough, 128), np.zeros_like(spec)], -1)
Image.fromarray(texlib.pad(mr, cov1).round().astype(np.uint8)).save(T / 'body_c_metal_rough_1k.png')
rep['roughness_p50'] = float(np.median(rough[cov1]))
subprocess.run([sys.executable, str(C.parents[1] / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(T / 'ao_body_2k.png'),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                str(T / 'body_c_raw.png')], check=True)
rep['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'
json.dump(rep, open(T / 'body_c_compose.json', 'w'), indent=1)
print('COMPOSED', json.dumps(rep))
