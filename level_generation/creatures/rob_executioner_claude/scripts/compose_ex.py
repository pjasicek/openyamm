#!/usr/bin/env python3
"""Executioner body texture set (copy of rob_archdevil_claude compose_ad.py; three tiers ex_a/b/c by region:
armour, gold, skin). Was: Archdevil body texture set from the 4K Meshy body paint (retexture_body_v1) on our uv_atlas layout
(TEXTURE_QUALITY_PASS.md; after the devil's compose_dv.py, without the whip). Run in the project folder with the gltf
venv python (scripts/tex.sh).

--stage raw: colour 4K -> 2K Lanczos once; normal 1K; ORM 1K = (AO, roughness >= 0.5, 0); padded into the gutters
  (gutter_fill.py runs again last). Then grade_basecolor.py with the AO.
--stage final, on the graded colour:
  - skin (body part 1 and the grafted hands; red texels only, not the armour or the black chain paint) scaled half way
    (log) toward Maestro's lit skin median (xm1430 standing_views, red pixels; the colour authority);
  - region mask: skin only (B channel), one tier `ad_a` (MonList row 672 alone uses xm1430);
  - emission mask: none on the body (the glow is the head set's eyes and brow flames);
  - the beard (beard_ex.py, 2026-12-11): black on the chin, the jaw's underside and the goatee's point, out of every
    tier region.
Writes textures/ad_basecolor.png, ad_normal_1k.png, ad_metal_rough_1k.png, ad_region_mask.png, ad_emission_mask.png,
ad_ramps.json. Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
T = Path('textures'); T.mkdir(exist_ok=True); D = np.load('work/uv_ex_uv.npz')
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
    np.save('work/ex_fid.npy', fid)
    col = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_base_color.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)).copy()
    nrm = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).copy()
    rgh = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS)).copy()
    ao = np.asarray(Image.open(T / 'ex_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'ex_raw.png')
    Image.fromarray(pad(nrm, cov1)).save(T / 'ex_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'ex_metal_rough_1k.png')
    aoc = T / 'ex_ao_c.png'
    Image.open(T / 'ex_ao.png').convert('L').resize((SIZE, SIZE), Image.LANCZOS).save(aoc)
    r = subprocess.run([sys.executable, '../claude_shared/grade_basecolor.py', '--ao', str(aoc), '--fine', '1.0', '--local', '0.3',
                        '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.05', str(T / 'ex_raw.png')],
                       capture_output=True, text=True)
    print('RAW atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:160])
    sys.exit()
# ---------------- final
fid = np.load('work/ex_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
rgb = np.asarray(Image.open(T / 'ex_raw_graded.png').convert('RGB')).astype(float) / 255
hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
skinf = cov & (np.isin(part[f0], [0, 1]) | hand[f0].astype(bool))
skin = skinf & (s > 0.4) & ((h < 25) | (h > 330)) & (v > 0.15)
MAESTRO = Path('../rise_of_baa/native/xm1024/standing_views.png')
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
# the beard (beard_ex.py: the chin, the jaw's underside and the goatee's point are body faces), black in every tier
sys.path.insert(0, 'scripts')
import beard_ex
beard_w = beard_ex.beard_weights(D['UV'], D['tri'], D['co'], head.astype(bool), SIZE)
final = beard_ex.paint(final, beard_w)
print('BEARD texels', int((beard_w > 0.5).sum()))
sys.path.insert(0, '../claude_shared')
import region_variants as RV
# regions by colour on the graded paint: gold trim and skulls; black scale armour (vest, underskirt, wristbands);
# skin (above). Tiers: A the graded paint; B and C our choice (rows 667-669 and 671 share xm1024 and one tint):
# B oxblood skin, bronze trim, black armour; C charcoal-maroon skin, pale steel trim, dark brown armour.
gold = cov & (h > 30) & (h < 62) & (s > 0.35) & (v > 0.3)
dark = cov & ~skin & ~gold & (v < 0.32) & ~head[f0].astype(bool)
regions = (('armour', dark), ('gold', gold), ('skin', skin))
W = {k: ndimage.gaussian_filter(m.astype(float), 0.6) * cov * (1 - beard_w) for k, m in regions}
TIER = {'b': {'armour': (0, 0.05, 0.9), 'gold': (28, 0.75, 0.8), 'skin': (352, 0.85, 0.62)},
        'c': {'armour': (22, 0.3, 1.3), 'gold': (210, 0.08, 1.15), 'skin': (355, 0.35, 0.42)}}


def tier_look(base, spec):
    out = base.copy()
    hsv_ = np.asarray(Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
    for k, _ in regions:
        hh, ss, vv = spec[k]
        x = hsv_.copy(); x[..., 0] = hh / 360
        x[..., 1] = np.minimum(1, ss * np.clip(hsv_[..., 1] / 0.6, 0.3, 1.2)); x[..., 2] = np.clip(hsv_[..., 2] * vv, 0, 1)
        rgbt = np.asarray(Image.fromarray((x * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
        out = out * (1 - W[k][..., None]) + rgbt * W[k][..., None]
    return out


looks = {'ex_a': final}
for tk, spec in TIER.items():
    looks[f'ex_{tk}'] = tier_look(final, spec)
flat = {k: v.reshape(-1, 3)[:, None] for k, v in looks.items()}
ramps = {k: [] for k in looks}
for k, _ in regions:
    fit, err = RV.fit_ramps(flat['ex_a'], flat, W[k].reshape(-1)[:, None])
    for vn in looks:
        ramps[vn].append(fit[vn])
    print('FIT', k, json.dumps(err)[:200])
ms = [np.asarray(Image.fromarray((np.clip(pad(W[k], cov), 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0
      for k, _ in regions]
RV.write_mask(ms, T / 'ex_region_mask.png', size=1024)
Image.fromarray((pad(final, cov) * 255).round().astype(np.uint8)).save(T / 'ex_basecolor.png')
Image.new('L', (1024, 1024), 0).save(T / 'ex_emission_mask.png')
json.dump(dict(variants=list(looks), materials=[dict(base='Executioner_A', prefix='Executioner', mask='ex_region_mask.png',
                                                     regions=[k for k, _ in regions], ramps=ramps)],
               note='tier A = graded paint toward Maestro xm1024; B, C our choice (rows 667-669, 671 share xm1024)'),
          open(T / 'ex_ramps.json', 'w'), indent=1)
for vn, look in looks.items():
    Image.fromarray((np.clip(look, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(f'review/tex_{vn}.png')
print('FINAL cover %', {k: round(float((W[k] > 0.5).mean()) * 100, 1) for k, _ in regions})
