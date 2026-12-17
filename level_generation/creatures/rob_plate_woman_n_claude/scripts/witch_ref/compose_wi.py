"""Witch texture sets from the 4K Meshy paints on the uv_wi.py layout (TEXTURE_QUALITY_PASS.md; after
rob_archpriest_claude/scripts/compose_ap.py). Tier A and tier B are separate paints of the same mesh and UVs: B differs
in pattern (a plain purple suit and blue panels with pale swirls against A's red suit with gold vines), so B gets its own
base colour (CLAUDE_CREATURE_TEXTURES.md: "Bake a separate base colour for a tier only when it differs in pattern").
Colour 4K -> 2K Lanczos once; normal and ORM 1K from tier A (same mesh), padded into the gutters; ORM = (AO, roughness,
metallic 0).
--stage raw   --tier a|b  writes textures/wi_<t>_raw.png (for grade_basecolor.py); tier a also the 1K normal/ORM.
--stage final --tier a|b  reads textures/wi_<t>_raw_graded.png, repaints hair-coloured blotches on the bare skin above
              the bust (the masters' hair falls over the shoulders; our hair mesh does not cover all of it) and writes
              textures/wi_<t>_basecolor.png.
Run with the gltf venv python."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'; D = np.load(HERE / 'work/uv_v1_faces.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
TIER = sys.argv[sys.argv.index('--tier') + 1]
JOB = HERE / f'meshy/wi_retex_body_{TIER}_v1'
part, P, UV = D['part'].copy(), D['P'], D['UV']
part[D['hand'] > 0] = 8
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
    col = np.asarray(Image.open(JOB / 'texture_urls_0_base_color.png').convert('RGB').resize((2048, 2048), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / f'wi_{TIER}_raw.png')
    np.save(HERE / 'work/wi_labels.npy', lab)
    if TIER == 'a':
        lab1 = raster(faces, faces + 1, 1024); cov1 = lab1 > 0
        nm = np.asarray(Image.open(JOB / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
        rg = np.asarray(Image.open(JOB / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
        ao = np.asarray(Image.open(T / 'wi_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
        Image.fromarray(pad(nm, cov1)).save(T / 'wi_normal_1k.png')
        Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rg, 110), cov1)),
                            Image.new('L', (1024, 1024), 0)]).save(T / 'wi_metal_rough_1k.png')
    print('RAW', TIER, 'atlas', round(float(cov.mean()) * 100, 1))
    sys.exit()
# ---- final
col = np.asarray(Image.open(T / f'wi_{TIER}_raw_graded.png').convert('RGB')).astype(float) / 255
lab = np.load(HERE / 'work/wi_labels.npy') - 1; cov = lab >= 0; fl = np.where(cov, lab, 0)
p = np.where(cov, part[fl], 0)
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
# hair hue per tier: A blonde (hue 35-50), B copper red (hue 12-28)
HAIR = {'a': (34, 52, 0.2), 'b': (10, 28, 0.45)}[TIER]
SKIN = {'a': (8, 30), 'b': (5, 24)}[TIER]
hair_h = (p == 2)
hh = np.median(h[hair_h & cov]); hs = np.median(s[hair_h & cov])
zt = np.where(cov, cen[fl, 2], -9); ax = np.where(cov, np.abs(cen[fl, 0]), 9)
skin_zone = (p == 1) & (zt > 0.62) & (zt < 0.9)
blotch = skin_zone & (h > HAIR[0]) & (h < HAIR[1]) & (s > HAIR[2])
blotch = ndimage.binary_dilation(ndimage.binary_opening(blotch, iterations=1), iterations=2) & skin_zone
clean = skin_zone & ~blotch & (h > SKIN[0]) & (h < SKIN[1]) & (s > 0.15) & (s < 0.6) & (v > 0.45)
if blotch.any() and clean.any():
    _, (iy, ix) = ndimage.distance_transform_edt(~clean, return_indices=True)
    fill = col[iy, ix]; bm_ = ndimage.gaussian_filter(blotch.astype(float), 1.5)[..., None]
    col = col * (1 - bm_) + ndimage.gaussian_filter(fill, (2, 2, 0)) * bm_
# B's pauldrons: Meshy painted them cream with a lime streak; the masters' are purple leather with gold trim. Take
# A's pauldrons (red leather, gold vines), turn the leather to B's suit hue, saturation and value (medians over the
# suit, part 1, outside gold), keep the gold (graded below). Needs wi_a_basecolor.png first.
if TIER == 'b':
    ca = np.asarray(Image.open(T / 'wi_a_basecolor.png').convert('RGB')).astype(float) / 255
    ha = np.asarray(Image.open(T / 'wi_a_basecolor.png').convert('HSV')).astype(float) / 255
    gold_a = (ha[..., 0] * 360 > 28) & (ha[..., 0] * 360 < 62) & (ha[..., 1] > 0.2) & (ha[..., 2] > 0.55)
    gold_b = (h > 28) & (h < 62) & (s > 0.2) & (v > 0.55)
    sa = cov & (p == 1) & ~gold_a; sb = cov & (p == 1) & ~gold_b
    hb = np.median(h[sb]) / 360
    ks = np.median(s[sb]) / max(np.median(ha[..., 1][sa]), 1e-3); kv = np.median(v[sb]) / max(np.median(ha[..., 2][sa]), 1e-3)
    pm = cov & (p == 4)
    leather = pm & ~gold_a
    hn = ha.copy(); hn[..., 0][leather] = hb
    hn[..., 1][leather] = np.clip(ha[..., 1][leather] * ks, 0, 1); hn[..., 2][leather] = np.clip(ha[..., 2][leather] * kv, 0, 1)
    rgb = np.asarray(Image.fromarray((hn * 255).round().astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
    col[pm] = np.where(leather[pm][:, None], rgb[pm], ca[pm])
    hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV')).astype(float) / 255
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    print('PAULDRON b from a: texels', int(pm.sum()), 'hue %.0f ks %.2f kv %.2f' % (hb * 360, ks, kv))
# Gold trim toward the masters' gold (01_front, alpha > 200, hue 30-55, s > .35, v > .59): Meshy painted A's vines
# lighter and greyer (201,172,105 against 192,151,87) and B's trims nearly cream (230,208,139 against 189,157,106).
GOLD = {'a': (192, 151, 87), 'b': (189, 157, 106)}[TIER]
gm = cov & (p != 2) & (p != 3) & (h > 28) & (h < 62) & (s > 0.2) & (v > 0.55)
gm = ndimage.binary_opening(gm, iterations=1)
if gm.any():
    gn = gm & (h > 30) & (h < 55) & (s > 0.35) & (v > 0.59)  # same selection as the masters' mean
    gain = np.asarray(GOLD, float) / 255 / col[gn].mean(0)
    gw = ndimage.gaussian_filter(gm.astype(float), 1.0)[..., None]
    col = np.clip(col * (1 - gw) + col * gain * gw, 0, 1)
    print('GOLD', TIER, 'texels', int(gm.sum()), 'gain', gain.round(3))
col2 = pad((col * 255).round().astype(np.uint8), cov)
Image.fromarray(col2).save(T / f'wi_{TIER}_basecolor.png')
print('FINAL', TIER, 'hair hue %.1f sat %.2f' % (hh, hs), 'blotch texels', int(blotch.sum()), 'clean', int(clean.sum()))
