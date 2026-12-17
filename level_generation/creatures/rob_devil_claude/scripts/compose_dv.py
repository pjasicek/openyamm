#!/usr/bin/env python3
"""Baa devil texture set from the 4K Meshy body paint on our uv_atlas layout (TEXTURE_QUALITY_PASS.md; after
rob_horned_demon_claude compose_hd.py). Run in the project folder with the gltf venv python (scripts/tex.sh).

--stage raw: colour 4K -> 2K Lanczos once; normal 1K; ORM 1K = (AO, roughness >= 0.5, 0); the whip's texels from
  whip_tex.py (the prop master's strand) over the paint, flat normal, roughness 0.55; every map padded into its gutters
  (gutter_fill.py runs again last). Then grade_basecolor.py.
--stage final, on the graded colour:
  - skin (part 1 and the hands, not the grey horns or the bright eyes) scaled toward Maestro's skin (xm1023
    standing_views median, the colour authority);
  - region mask R loincloth/belt (clean_dv part 3, 4, 6, 7), G whip, B skin; tiers A (the graded paint), B and C our choice
    (the four MonList rows share xm1023 and its tint): B oxblood skin, black leather, crimson fire; C (Pit Lord)
    charcoal skin, bone leather, white-gold fire;
  - emission mask: the whip's glowing cracks (whip_tex.py) and the eyes (saturated yellow texels on head faces).
Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
T = Path('textures'); T.mkdir(exist_ok=True); D = np.load('work/uv_v1_uv.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
JOB = 'retexture_body_v1'; SIZE = 2048
whip = D['whip']; head = D['head']; fpart = D['fpart']; hand = D['hand']; part = D['part']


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


LUMA = np.array([0.2126, 0.7152, 0.0722])
if STAGE == 'raw':
    allf = np.arange(len(whip))
    fid = raster(D['UV'], allf, SIZE); cov = fid > 0
    fid1 = raster(D['UV'], allf, 1024); cov1 = fid1 > 0
    np.save('work/dv_fid.npy', fid)
    col = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_base_color.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)).copy()
    nrm = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).copy()
    rgh = np.asarray(Image.open(f'meshy/{JOB}/texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS)).copy()
    wl = np.asarray(Image.open(T / 'dv_whip_layer.png').convert('RGBA'))
    wa = wl[..., 3] > 127
    col[wa] = wl[..., :3][wa]
    wa1 = np.asarray(Image.fromarray((wa * 255).astype(np.uint8)).resize((1024, 1024), Image.BILINEAR)) > 127
    # the whip's normal: the strand's luminance as a gentle height (braid relief), else flat
    lum = np.asarray(Image.fromarray(wl[..., :3]).convert('L').resize((1024, 1024), Image.LANCZOS)).astype(float) / 255
    hgt = ndimage.gaussian_filter(lum, 0.8); gx = ndimage.sobel(hgt, 1); gy = ndimage.sobel(hgt, 0)
    nz = np.ones_like(gx); k = 1.2
    nn = np.stack([-gx * k, gy * k, nz], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    nrm[wa1] = ((nn[wa1] * 0.5 + 0.5) * 255).astype(np.uint8)
    rgh[wa1] = 140
    ao = np.asarray(Image.open(T / 'dv_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'dv_raw.png')
    Image.fromarray(pad(nrm, cov1)).save(T / 'dv_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'dv_metal_rough_1k.png')
    aoc = T / 'dv_ao_c.png'
    Image.open(T / 'dv_ao.png').convert('L').resize((SIZE, SIZE), Image.LANCZOS).save(aoc)
    r = subprocess.run([sys.executable, '../claude_shared/grade_basecolor.py', '--ao', str(aoc), '--fine', '1.0', '--local', '0.3',
                        '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.05', str(T / 'dv_raw.png')],
                       capture_output=True, text=True)
    print('RAW atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:160])
    sys.exit()
# ---------------- final
def blur_in(m, sigma, cov):
    """gaussian blur of a 0..1 weight inside the charts only (normalised convolution; audit F5 2026-12-12: the plain
    blur times cov left every chart-border texel at a partial weight, so tier C's raw red showed along the seams)"""
    num = ndimage.gaussian_filter(m.astype(float) * cov, sigma)
    return num / np.maximum(ndimage.gaussian_filter(cov.astype(float), sigma), 1e-6) * cov

fid = np.load('work/dv_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
rgb = np.asarray(Image.open(T / 'dv_raw_graded.png').convert('RGB')).astype(float) / 255
wl = np.asarray(Image.open(T / 'dv_whip_layer.png').convert('RGBA'))
wa = (wl[..., 3] > 127)
rgb[wa] = wl[..., :3][wa] / 255.0                        # the grade leaves the whip as the master painted it
hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
fw = cov & whip[f0]
leather = cov & np.isin(part[f0], [3, 4, 6, 7]) & ~fw & ~((v > 0.38) & (s < 0.32))      # studs, buckles, sigil keep their paint
skinf = cov & ~fw & ~leather & (np.isin(part[f0], [0, 1]) | hand[f0])
grey = (s < 0.28)                                         # horns, teeth, skull bone
eyes = cov & head[f0] & (h > 35) & (h < 70) & (s > 0.45) & (v > 0.55)
skin = skinf & ~grey & ~eyes
# Maestro's skin (lit median of standing_views, red pixels) -> our albedo target: keep the paint's relative pattern
MAESTRO = Path('../rise_of_baa/native/xm1023/standing_views.png')
mv = np.asarray(Image.open(MAESTRO).convert('RGBA')).astype(float)
mh = np.asarray(Image.open(MAESTRO).convert('RGB').convert('HSV')).astype(float)
red = (mv[..., 3] > 128) & (mh[..., 1] > 150) & ((mh[..., 0] < 12) | (mh[..., 0] > 245)) & (mh[..., 2] > 60)
m_rgb = np.median(mv[..., :3][red], 0) / 255
L = lin(rgb); lum = L @ LUMA
p_rgb = np.median(rgb[skin], 0)
print('SKIN paint median', (p_rgb * 255).round().tolist(), 'Maestro', (m_rgb * 255).round().tolist())
target = lin(m_rgb); cur = lin(p_rgb)
gain = np.clip((target / np.maximum(cur, 1e-4)) ** 0.5, 0.55, 1.5)     # half way (log) toward Maestro's lit median
skin_w = ndimage.gaussian_filter(skin.astype(float), 0.8)
out = L * (1 - skin_w[..., None]) + (L * gain) * skin_w[..., None]
final = srgb(out)
print('SKIN gain', gain.round(3).tolist())
regions = (('leather', leather), ('whip', fw), ('skin', skin))
W = {k: blur_in(m, 0.6, cov) for k, m in regions}
W['skin'] = np.maximum(W['skin'], skin.astype(float))   # audit F5: every skin texel full weight
TIER = {'b': {'leather': (20, 0.25, 0.45), 'whip': (8, 0.95, 0.95), 'skin': (352, 0.85, 0.62)},
        'c': {'leather': (35, 0.15, 1.25), 'whip': (45, 0.55, 1.15), 'skin': (355, 0.35, 0.42)}}


def tier_look(base, spec):
    out = base.copy()
    hsv = np.asarray(Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
    for k, _ in regions:
        hh, ss, vv = spec[k]
        x = hsv.copy(); x[..., 0] = hh / 360
        x[..., 1] = np.minimum(1, ss * np.clip(hsv[..., 1] / 0.6, 0.3, 1.2)); x[..., 2] = np.clip(hsv[..., 2] * vv, 0, 1)
        rgbt = np.asarray(Image.fromarray((x * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
        out = out * (1 - W[k][..., None]) + rgbt * W[k][..., None]
    return out


sys.path.insert(0, '../claude_shared')
import region_variants as RV
looks = {'dv_a': final}
for tk, spec in TIER.items():
    looks[f'dv_{tk}'] = tier_look(final, spec)
flat = {k: v.reshape(-1, 3)[:, None] for k, v in looks.items()}
ramps = {k: [] for k in looks}
for k, _ in regions:
    fit, err = RV.fit_ramps(flat['dv_a'], flat, W[k].reshape(-1)[:, None])
    for vn in looks:
        ramps[vn].append(fit[vn])
    print('FIT', k, json.dumps(err)[:200])
ms = [np.asarray(Image.fromarray((np.clip(pad(W[k], cov), 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0
      for k, _ in regions]
RV.write_mask(ms, T / 'dv_region_mask.png', size=1024)
Image.fromarray((pad(final, cov) * 255).round().astype(np.uint8)).save(T / 'dv_basecolor.png')
we = np.asarray(Image.open(T / 'dv_whip_emit.png').convert('L')).astype(float) / 255
em = np.maximum(we * fw, ndimage.gaussian_filter(eyes.astype(float), 0.7) * cov)
Image.fromarray((pad(np.clip(em, 0, 1), cov) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(T / 'dv_emission_mask.png')
json.dump(dict(variants=list(looks), materials=[dict(base='BaaDevil_A', prefix='BaaDevil', mask='dv_region_mask.png',
                                                     regions=[k for k, _ in regions], ramps=ramps)],
               note='tier A = graded paint toward Maestro xm1023; B, C our choice (all rows share xm1023)'),
          open(T / 'dv_ramps.json', 'w'), indent=1)
for vn, look in looks.items():
    Image.fromarray((np.clip(look, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(f'review/tex_{vn}.png')
print('FINAL cover %', {k: round(float((W[k] > 0.5).mean()) * 100, 1) for k, _ in regions}, 'eyes', int(eyes.sum()))
