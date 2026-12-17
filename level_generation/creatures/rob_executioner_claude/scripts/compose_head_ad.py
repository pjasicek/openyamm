#!/usr/bin/env python3
"""Archdevil 1K head set (HeadUV) from the 4K Meshy head retexture (retexture_head_v1 on L1's head masters
head/clean/01-04), after the devil's compose_head_dv.py (copied; the horns are painted by the head set here, no body
horn transfer; eyes and brow flames to the emission mask). Run in the project folder with the gltf venv python
(scripts/tex.sh), after compose_ad.py --stage final (it reads the body's final colour and appends to ad_ramps.json).

--stage raw: colour 4K -> 1K Lanczos once; normal 1K; ORM 1K = (head AO, roughness >= 0.5, 0); padded; then
  grade_basecolor.py with the head AO.
--stage final, on the graded colour:
  - skin: scaled so its median matches the body paint's median on the same faces (one tone across the neck seam);
  - neck seam: texels of faces within FEATHER m of a body face take the body paint, fading out over that distance;
  - eyes and brow flames: saturated yellow-orange texels, kept as painted and written to the emission mask;
  - region mask: skin only (B channel; R and G empty), with the body's ramps (one tier look).
Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
T = Path('textures'); D = np.load('work/uv_ad_uv.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
JOB = 'retexture_head_v1'; S = 1024; FEATHER = 0.03
head = D['head']; part = D['part']; HU = D['HU']; UV = D['UV']; tri = D['tri']; co = D['co']
rim = np.load('work/ad_head_rim_faces.npy') if Path('work/ad_head_rim_faces.npy').exists() else np.zeros(0, int)
hd = head.copy(); hd[rim] = False
hf = np.nonzero(hd)[0]


def raster(uv, faces, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def bilinear(img, u, v):
    H, W = img.shape[:2]
    x = np.clip(u * W - 0.5, 0, W - 1.001); y = np.clip((1 - v) * H - 0.5, 0, H - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


fid = raster(HU, hf, S); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
if STAGE == 'raw':
    col = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_base_color.png').convert('RGB').resize((S, S), Image.LANCZOS)).copy()
    nrm = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_normal.png').convert('RGB').resize((S, S), Image.LANCZOS)).copy()
    rgh = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_roughness.png').convert('L').resize((S, S), Image.LANCZOS)).copy()
    ao = np.asarray(Image.open(T / 'ad_head_ao.png').convert('L').resize((S, S), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'ad_head_raw.png')
    Image.fromarray(pad(nrm, cov)).save(T / 'ad_head_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov)), Image.fromarray(pad(np.maximum(rgh, 128), cov)),
                        Image.new('L', (S, S), 0)]).save(T / 'ad_head_metal_rough_1k.png')
    r = subprocess.run([sys.executable, '../claude_shared/grade_basecolor.py', '--ao', str(T / 'ad_head_ao.png'), '--fine', '1.0',
                        '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.05',
                        str(T / 'ad_head_raw.png')], capture_output=True, text=True)
    print('HEADRAW cover', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:160])
    sys.exit()
# ---------------- final
rgb = np.asarray(Image.open(T / 'ad_head_raw_graded.png').convert('RGB')).astype(float) / 255
body = np.asarray(Image.open(T / 'ad_basecolor.png').convert('RGB')).astype(float) / 255
# per texel: barycentrics in its HeadUV face -> the same point in UVMap -> body paint there
iy, ix = np.nonzero(cov); f = f0[iy, ix]
p = np.stack([(ix + 0.5) / S, 1 - (iy + 0.5) / S], 1)
a, b, c = HU[f, 0], HU[f, 1], HU[f, 2]
v0, v1, v2 = b - a, c - a, p - a
d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-14, 1e-14, d00 * d11 - d01 * d01)
w1 = np.clip((d11 * d20 - d01 * d21) / den, 0, 1); w2 = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)
w0 = np.clip(1 - w1 - w2, 0, 1); ws = w0 + w1 + w2; w0, w1, w2 = w0 / ws, w1 / ws, w2 / ws
buv = UV[f, 0] * w0[:, None] + UV[f, 1] * w1[:, None] + UV[f, 2] * w2[:, None]
bodyc = np.zeros_like(rgb); bodyc[iy, ix] = bilinear(body, buv[:, 0], buv[:, 1])
# texel -> 3D point (seam distance)
P3 = co[tri[f, 0]] * w0[:, None] + co[tri[f, 1]] * w1[:, None] + co[tri[f, 2]] * w2[:, None]
bodyverts = np.unique(tri[~hd])
dist = np.full((S, S), 1.0); dist[iy, ix] = cKDTree(co[bodyverts]).query(P3)[0]
seam = np.clip(1 - dist / FEATHER, 0, 1) * cov
hsv_b = np.asarray(Image.fromarray((bodyc * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
horn = np.zeros_like(cov); horn_w = np.zeros(cov.shape)
eyes = cov & (h > 28) & (h < 70) & (s > 0.45) & (v > 0.6)          # yellow eyes and brow flames
skin = cov & ~horn & ~eyes & (s > 0.4) & ((h < 25) | (h > 330))
L = lin(rgb); Lb = lin(bodyc)
bskin = skin & (hsv_b[..., 1] > 0.4)
gain = np.clip(np.median(Lb[bskin], 0) / np.maximum(np.median(L[skin], 0), 1e-4), 0.4, 2.5)
print('HEADSKIN head median', (srgb(np.median(L[skin], 0)) * 255).round().tolist(), 'body there',
      (srgb(np.median(Lb[bskin], 0)) * 255).round().tolist(), 'gain', gain.round(3).tolist())
skin_w = ndimage.gaussian_filter(skin.astype(float), 0.8)
out = L * (1 - skin_w[..., None]) + L * gain * skin_w[..., None]
mixw = np.maximum(horn_w, seam)[..., None]
out = out * (1 - mixw) + Lb * mixw
final = srgb(out)
Image.fromarray((pad(final, cov) * 255).round().astype(np.uint8)).save(T / 'ad_head_basecolor.png')
sw = ndimage.gaussian_filter((skin & ~horn).astype(float), 0.6) * cov * (1 - horn_w)
sys.path.insert(0, '../claude_shared')
import region_variants as RV
RV.write_mask([np.zeros((S, S)), np.zeros((S, S)), np.clip(pad(sw, cov), 0, 1)], T / 'ad_head_region_mask.png', size=S)
em = ndimage.gaussian_filter(eyes.astype(float), 0.7) * cov
Image.fromarray((pad(np.clip(em, 0, 1), cov) * 255).astype(np.uint8)).save(T / 'ad_head_emission_mask.png')
R = json.load(open(T / 'ad_ramps.json'))
body_m = next(m for m in R['materials'] if m['base'] == 'Archdevil_A')
R['materials'] = [body_m, dict(base='ArchdevilHead_A', prefix='ArchdevilHead', mask='ad_head_region_mask.png',
                                regions=body_m['regions'], ramps=body_m['ramps'])]
json.dump(R, open(T / 'ad_ramps.json', 'w'), indent=1)
Image.fromarray((final * 255).astype(np.uint8)).save('review/tex_ad_head_a.png')
print('HEADFINAL cover %', round(float(cov.mean()) * 100, 1), 'horn %', round(float(horn.mean()) * 100, 1),
      'skin %', round(float(skin.mean()) * 100, 1), 'eyes', int(eyes.sum()), 'seam texels', int((seam > 0.05).sum()))
