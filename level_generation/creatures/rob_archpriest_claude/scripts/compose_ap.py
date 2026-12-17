"""Archpriest texture set from the 4K Meshy paint on the uv_ap.py layout (TEXTURE_QUALITY_PASS.md; after
mm6_gua_rebuild_claude/scripts/compose_gua.py). One body set: colour 4K -> 2K Lanczos once, normal and ORM 1K, padded into
the gutters; ORM = (AO, roughness, metallic). The face is in the body set until the 1K head set exists (head masters pending).
--stage raw   writes textures/ap_raw.png (for grade_basecolor.py) and the 1K normal/ORM.
--stage final reads textures/ap_raw_graded.png and grades the feathers toward Maestro's xm1003 frames (reviewers' note:
              redder and more saturated than Maestro's, weak dark tips, backs only ~7 % darker): hue +2.5 deg, saturation
              x0.9, darks deepened, wing backs 22 % darker, outer and lower feather ends darker. Then the region mask
              (R feathers, G gown and arm wraps, B hair) and the tier ramps (A = the paint, B, C = recolours fitted as ramps).
Run with the gltf venv python from the project folder."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'; D = np.load(HERE / 'work/uv_v1_faces.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
JOB = HERE / 'meshy/ap_retex_body_v1'
part, P, UV = D['part'].copy(), D['P'], D['UV']
part[D['hand'] > 0] = 7
nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
cen = P.mean(1)


def raster(faces, values, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f, v in zip(faces, values):
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in UV[f]], fill=int(v))
    return np.asarray(im)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


faces = np.arange(len(part))
if STAGE == 'raw':
    lab = raster(faces, faces + 1, 2048); cov = lab > 0
    lab1 = raster(faces, faces + 1, 1024); cov1 = lab1 > 0
    col = np.asarray(Image.open(JOB / 'texture_urls_0_base_color.png').convert('RGB').resize((2048, 2048), Image.LANCZOS))
    nm = np.asarray(Image.open(JOB / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
    rg = np.asarray(Image.open(JOB / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    ao = np.asarray(Image.open(T / 'ap_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'ap_raw.png')
    Image.fromarray(pad(nm, cov1)).save(T / 'ap_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rg, 110), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'ap_metal_rough_1k.png')
    np.save(HERE / 'work/ap_labels.npy', lab)
    print('RAW atlas', round(float(cov.mean()) * 100, 1))
    sys.exit()
# ---- final
col = np.asarray(Image.open(T / 'ap_raw_graded.png').convert('RGB')).astype(float) / 255
lab = np.load(HERE / 'work/ap_labels.npy') - 1; cov = lab >= 0; fl = np.where(cov, lab, 0)
p = np.where(cov, part[fl], 0)
hsv = np.asarray(Image.fromarray((col * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
# hair-coloured blotches on the shoulders and neck (the masters' hair falls over them; our hair mesh does not cover them):
# skin texels above the bust with the hair's hue take the nearest clean skin texel's colour
zt = np.where(cov, cen[fl, 2], -9)
blotch = (p == 1) & (zt > 0.55) & (h > 29) & (h < 46) & (s > 0.28) & (v < 0.9)
blotch = ndimage.binary_dilation(ndimage.binary_opening(blotch, iterations=1), iterations=2) & (p == 1)
clean = (p == 1) & ~blotch & (h > 8) & (h < 27) & (s > 0.3)
_, (iy, ix) = ndimage.distance_transform_edt(~clean, return_indices=True)
fill = col[iy, ix]; bm_ = ndimage.gaussian_filter(blotch.astype(float), 1.5)[..., None]
col = col * (1 - bm_) + ndimage.gaussian_filter(fill, (2, 2, 0)) * bm_
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
print('BLOTCH texels', int(blotch.sum()))
feather = (p == 6) & (h > 3) & (h < 45) & (s > 0.22)
feather = ndimage.binary_opening(feather, iterations=1)
# per-texel position factors from the face
back = np.where(cov, np.clip(nrm[fl, 1] / 0.35, 0, 1), 0)                          # Blender rest: +y is her back
ax = np.abs(cen[fl, 0]); z = cen[fl, 2]
outer = np.clip((ax - 0.85) / 0.55, 0, 1); lower = np.clip((0.45 - z) / 0.8, 0, 1)
tipdark = np.maximum(outer, lower)
# feather grade in HSV
fm = feather.astype(float)
fm = ndimage.gaussian_filter(fm, 1.2)
h2 = h + 2.5 * fm
s2 = s * (1 - 0.10 * fm)
v2 = v * (1 - fm * (0.22 * back + 0.15 * tipdark))
v2 = np.where(fm > 0, v2 - fm * 0.06 * np.clip(0.55 - v2, 0, 0.55) / 0.55, v2)    # deepen the darks
hsv2 = np.stack([np.mod(h2, 360) / 360, np.clip(s2, 0, 1), np.clip(v2, 0, 1)], -1)
out = np.asarray(Image.fromarray((hsv2 * 255).round().astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
col2 = col * (1 - fm[..., None]) + out * fm[..., None]
col2 = pad((col2 * 255).round().astype(np.uint8), cov)
Image.fromarray(col2).save(T / 'ap_basecolor.png')
# ---- regions and tiers
gown = (p == 1) & (s < 0.18) & (v > 0.55)
gown = ndimage.binary_opening(gown, iterations=1)
hair = (p == 2)
masks = [feather.astype(float), gown.astype(float), hair.astype(float)]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import region_variants as RV
base = col2.astype(float) / 255


def recolour(rgb, hue_shift, sat_mul, val_mul, mask):
    im = Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV'); x = np.asarray(im).astype(float) / 255
    x[..., 0] = np.mod(x[..., 0] + hue_shift / 360, 1); x[..., 1] = np.clip(x[..., 1] * sat_mul, 0, 1)
    x[..., 2] = np.clip(x[..., 2] * val_mul, 0, 1)
    y = np.asarray(Image.fromarray((x * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
    return np.where(mask[..., None], y, rgb)


TIER = {'ap_a': [(0, 1, 1), (0, 1, 1), (0, 1, 1)],
        'ap_b': [(-8, 1.15, 0.72), (8, 1.6, 0.97), (-4, 1.1, 0.8)],      # B: deep bronze wings, cream gown, darker gold hair
        'ap_c': [(12, 0.35, 1.08), (200, 0.8, 0.95), (0, 0.4, 1.05)]}    # C: pale ash-gold wings, faint blue-grey gown, silver hair
ramps = {t: [] for t in TIER}; fit_err = []
for k in range(3):
    m = (masks[k] > 0.5) & cov
    tiers = {t: (recolour(base, *ops[k], m) if ops[k] != (0, 1, 1) else base) for t, ops in TIER.items()}
    rk, rep = RV.fit_ramps(base, tiers, m.astype(float))
    for t in TIER: ramps[t].append(rk[t])
    fit_err.append({t: rep[t]['mean_abs_8bit'] for t in TIER})
print('RAMP_ERR', fit_err)
ms = []
for m in masks:
    m = pad(m, cov); m = ndimage.gaussian_filter(m, 2.0)
    ms.append(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0)
RV.write_mask(ms, T / 'ap_region_mask.png', size=1024)
json.dump(dict(variants=list(TIER), materials=[dict(base='Archpriest_A', prefix='Archpriest', mask='ap_region_mask.png',
          regions=['feathers', 'gown', 'hair'], ramps=ramps)], note='A = the graded paint; B, C = HSV recolours fitted as ramps'),
          open(T / 'ap_ramps.json', 'w'), indent=1)
fs = feather & cov
hsvf = np.asarray(Image.fromarray(col2).convert('HSV')).astype(float) / 255
print('FINAL feathers hue %.1f sat %.2f val p10/50 %.2f %.2f' % (np.median(hsvf[..., 0][fs]) * 360, np.median(hsvf[..., 1][fs]),
      *np.percentile(hsvf[..., 2][fs], [10, 50])), 'back/front val %.2f' % (np.median(hsvf[..., 2][fs & (back > 0.9)]) / np.median(hsvf[..., 2][fs & (back < 0.05)])),
      'mask cover %', [round(float((m > 0.5).mean()) * 100, 1) for m in masks])
