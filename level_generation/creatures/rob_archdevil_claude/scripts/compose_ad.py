#!/usr/bin/env python3
"""Archdevil body texture set from the 4K Meshy body paint (retexture_body_v1) on our uv_atlas layout
(TEXTURE_QUALITY_PASS.md; after the devil's compose_dv.py, without the whip). Run in the project folder with the gltf
venv python (scripts/tex.sh).

--stage raw: colour 4K -> 2K Lanczos once; normal 1K; ORM 1K = (AO, roughness >= 0.5, 0); padded into the gutters
  (gutter_fill.py runs again last). Then grade_basecolor.py with the AO.
--stage final, on the graded colour:
  - skin (body part 1 and the grafted hands; red texels only, not the armour or the black chain paint) scaled half way
    (log) toward Maestro's lit skin median (xm1430 standing_views, red pixels; the colour authority);
  - region mask: skin only (B channel), one tier `ad_a` (MonList row 672 alone uses xm1430);
  - emission mask: none on the body (the glow is the head set's eyes and brow flames).
Writes textures/ad_basecolor.png, ad_normal_1k.png, ad_metal_rough_1k.png, ad_region_mask.png, ad_emission_mask.png,
ad_ramps.json. Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
T = Path('textures'); T.mkdir(exist_ok=True); D = np.load('work/uv_ad_uv.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
JOB = 'retexture_body_v1'; SIZE = 2048
head = D['head']; hand = D['hand']; part = D['part']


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


if STAGE == 'raw':
    allf = np.arange(len(head))
    fid = raster(D['UV'], allf, SIZE); cov = fid > 0
    fid1 = raster(D['UV'], allf, 1024); cov1 = fid1 > 0
    np.save('work/ad_fid.npy', fid)
    col = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_base_color.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)).copy()
    nrm = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).copy()
    rgh = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS)).copy()
    ao = np.asarray(Image.open(T / 'ad_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'ad_raw.png')
    Image.fromarray(pad(nrm, cov1)).save(T / 'ad_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'ad_metal_rough_1k.png')
    aoc = T / 'ad_ao_c.png'
    Image.open(T / 'ad_ao.png').convert('L').resize((SIZE, SIZE), Image.LANCZOS).save(aoc)
    r = subprocess.run([sys.executable, '../claude_shared/grade_basecolor.py', '--ao', str(aoc), '--fine', '1.0', '--local', '0.3',
                        '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.05', str(T / 'ad_raw.png')],
                       capture_output=True, text=True)
    print('RAW atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:160])
    sys.exit()
# ---------------- final
fid = np.load('work/ad_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
rgb = np.asarray(Image.open(T / 'ad_raw_graded.png').convert('RGB')).astype(float) / 255
hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
skinf = cov & (np.isin(part[f0], [0, 1]) | hand[f0].astype(bool))
skin = skinf & (s > 0.4) & ((h < 25) | (h > 330)) & (v > 0.15)
MAESTRO = Path('../rise_of_baa/native/xm1430/standing_views.png')
mv = np.asarray(Image.open(MAESTRO).convert('RGBA')).astype(float)
mh = np.asarray(Image.open(MAESTRO).convert('RGB').convert('HSV')).astype(float)
red = (mv[..., 3] > 128) & (mh[..., 1] > 150) & ((mh[..., 0] < 12) | (mh[..., 0] > 245)) & (mh[..., 2] > 60)
m_rgb = np.median(mv[..., :3][red], 0) / 255
L = lin(rgb)
p_rgb = np.median(rgb[skin], 0)
print('SKIN paint median', (p_rgb * 255).round().tolist(), 'Maestro', (m_rgb * 255).round().tolist(), 'Maestro px', int(red.sum()))
gain = np.clip((lin(m_rgb) / np.maximum(lin(p_rgb), 1e-4)) ** 0.5, 0.55, 1.5)     # half way (log)
skin_w = ndimage.gaussian_filter(skin.astype(float), 0.8)
final = srgb(L * (1 - skin_w[..., None]) + (L * gain) * skin_w[..., None])
print('SKIN gain', gain.round(3).tolist())
sys.path.insert(0, '../claude_shared')
import region_variants as RV
W = ndimage.gaussian_filter(skin.astype(float), 0.6) * cov
flat = {'ad_a': final.reshape(-1, 3)[:, None]}
fit, err = RV.fit_ramps(flat['ad_a'], flat, W.reshape(-1)[:, None])
z = np.zeros((1024, 1024))
sk = np.asarray(Image.fromarray((np.clip(pad(W, cov), 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0
RV.write_mask([z, z, sk], T / 'ad_region_mask.png', size=1024)
Image.fromarray((pad(final, cov) * 255).round().astype(np.uint8)).save(T / 'ad_basecolor.png')
Image.new('L', (1024, 1024), 0).save(T / 'ad_emission_mask.png')
json.dump(dict(variants=['ad_a'], materials=[dict(base='Archdevil_A', prefix='Archdevil', mask='ad_region_mask.png',
                                                 regions=['unused_r', 'unused_g', 'skin'],
                                                 ramps={'ad_a': [fit['ad_a'], fit['ad_a'], fit['ad_a']]})],
               note='one tier: MonList row 672 alone uses xm1430; skin graded half way toward its lit median'),
          open(T / 'ad_ramps.json', 'w'), indent=1)
Image.fromarray((np.clip(final, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save('review/tex_ad_a.png')
print('FINAL skin cover %', round(float((W > 0.5).mean()) * 100, 1), 'fit', json.dumps(err)[:120])
