#!/usr/bin/env python3
"""Wolf Raider texture sets from the 4K Meshy paints on our uv_atlas layouts (TEXTURE_QUALITY_PASS.md; after
rob_horned_demon_claude/scripts/compose_hd.py). Run with system python3.

--stage raw: body colour 4K -> 2K Lanczos once, head colour 4K -> 1K; normal 2K (body) / 1K (head); ORM 1K =
  (AO, roughness >= 0.5, metallic from Meshy); every map padded into its gutters (gutter_fill.py runs again last on
  the runtime GLB). Then claude_shared/grade_basecolor.py (gentle).
--stage final, on the graded colour (Maestro is the colour authority, work/maestro_colours.json):
  - the wolf (group 0 and its small parts but eyes and teeth) toward charcoal: fur texels (all but the chainmail)
    scaled to Maestro's fur luminance and turned to his neutral grey; the chainmail barding (bright, unsaturated,
    high local contrast) kept but dimmed to his steel;
  - the rider's skin (green-grey to pink-grey paint texels: low saturation, mid value; body and head sets together)
    turned to Maestro's dusky grey-olive at his luminance; gold, leather, eyes and hair keep the paint;
  - one tier only (no region mask).
Args: --stage raw|final"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

N = Path(__file__).resolve().parents[1]
T = N / 'textures'
D = np.load(N / 'work' / 'uv_v7d_uv.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
head = D['head']
group = D['group']
bf = np.nonzero(~head)[0]
hf = np.nonzero(head)[0]
SETS = (('wr', 'retexture_body_v1', bf, 'UV', 2048, 2048, 'wr_ao.png'),
        ('wr_head', 'retexture_head_v2', hf, 'HU', 1024, 1024, 'wr_head_ao.png'))
LUMA = np.array([0.2126, 0.7152, 0.0722])


def raster(uv, faces, size):
    """per-texel face index + 1 (0 = empty)"""
    im = Image.new('I', (size, size))
    d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def load(path, size, mode='RGB'):
    return np.asarray(Image.open(path).convert(mode).resize((size, size), Image.LANCZOS))


if STAGE == 'raw':
    for key, job, faces, uvk, csize, nsize, ao in SETS:
        M = N / 'meshy' / job
        fid = raster(D[uvk], faces, csize)
        cov = fid > 0
        fidn = raster(D[uvk], faces, nsize) if nsize != csize else fid
        covn = fidn > 0
        fid1 = raster(D[uvk], faces, 1024)
        cov1 = fid1 > 0
        col = load(M / 'texture_urls_0_base_color.png', csize)
        nrm = load(M / 'texture_urls_0_normal.png', nsize)
        rgh = load(M / 'texture_urls_0_roughness.png', 1024, 'L')
        met = load(M / 'texture_urls_0_metallic.png', 1024, 'L')
        Image.fromarray(pad(col, cov)).save(T / f'{key}_raw.png')
        Image.fromarray(pad(nrm, covn)).save(T / f'{key}_normal.png')
        aoi = load(T / ao, 1024, 'L')
        Image.merge('RGB', [Image.fromarray(pad(aoi, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                            Image.fromarray(pad(met, cov1))]).save(T / f'{key}_metal_rough_1k.png')
        np.save(N / 'work' / f'{key}_fid.npy', fid)
        aoc = T / f'{key}_ao_c.png'
        Image.open(T / ao).convert('L').resize((csize, csize), Image.LANCZOS).save(aoc)
        r = subprocess.run([sys.executable, str(N.parents[0] / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(aoc),
                            '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06',
                            '--saturation', '1.05', str(T / f'{key}_raw.png')], capture_output=True, text=True)
        print('RAW', key, 'atlas', round(float(cov.mean()) * 100, 1),
              ((r.stdout + r.stderr).strip().splitlines() or [''])[-1][:160])
    sys.exit()

# ---------------- final
MC = json.loads((N / 'work' / 'maestro_colours.json').read_text())
ALB = 1.25           # Maestro's renders are lit and shaded: albedo targets a little above his medians
FUR_LUM, MAIL_LUM, SKIN_LUM = (MC[k]['lum_median'] * ALB for k in ('fur', 'chainmail', 'skin'))
FUR_RGB = np.array(MC['fur']['srgb_median']) / 255
SKIN_RGB = np.array(MC['skin']['srgb_median']) / 255
rep = {}
sets = {}
for key, job, faces, uvk, csize, nsize, ao in SETS:
    fid = np.load(N / 'work' / f'{key}_fid.npy')
    cov = fid > 0
    f0 = np.where(cov, fid - 1, 0)
    rgb = np.asarray(Image.open(T / f'{key}_raw_graded.png').convert('RGB')).astype(float) / 255
    hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    L = lin(rgb)
    lum = L @ LUMA
    g = np.where(cov, group[f0], -1)
    sets[key] = dict(rgb=rgb, L=L, lum=lum, h=h, s=s, v=v, g=g, cov=cov, f0=f0, size=csize)
# ---- wolf: fur and chainmail
s_ = sets['wr']
wolf = (s_['g'] == 0) | (s_['g'] == 1)
eyes_teeth = (s_['g'] == 1) & ((s_['v'] > 0.75) | (s_['s'] > 0.45))
wolf &= ~eyes_teeth
# chainmail: bright and unsaturated with a fine ring pattern (local contrast over a 3-texel window)
lum = s_['lum']
loc = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 5) - ndimage.uniform_filter(lum, 5) ** 2, 0))
rel_c = loc / np.maximum(ndimage.uniform_filter(lum, 5), 1e-4)
mail = wolf & (ndimage.uniform_filter(s_['v'], 9) > 0.62) & (ndimage.uniform_filter(rel_c, 9) > 0.18) & \
    (ndimage.uniform_filter(s_['s'], 9) < 0.25)
mail = ndimage.binary_opening(mail, iterations=2)
mail = ndimage.binary_closing(mail, iterations=3) & wolf
mw = ndimage.gaussian_filter(mail.astype(float), 1.5)
fw = ndimage.gaussian_filter((wolf & ~mail).astype(float), 1.5) * wolf
med_fur = float(np.median(lum[wolf & ~mail]))
med_mail = float(np.median(lum[mail])) if mail.any() else 1.0
rep['wolf'] = {'fur_texels': int((wolf & ~mail).sum()), 'mail_texels': int(mail.sum()),
               'paint_fur_lum': round(med_fur, 4), 'paint_mail_lum': round(med_mail, 4),
               'target_fur_lum': round(FUR_LUM, 4), 'target_mail_lum': round(MAIL_LUM, 4)}
hue_fur = lin(FUR_RGB) / (lin(FUR_RGB) @ LUMA)
chroma = s_['L'] / np.maximum(lum[..., None], 1e-5)
fur_L = (chroma * 0.25 + hue_fur * 0.75) * (FUR_LUM * (lum / med_fur) ** 0.9)[..., None]
mail_L = (chroma * 0.5 + hue_fur * 0.5) * (MAIL_LUM * (lum / med_mail))[..., None]
out = s_['L'] * (1 - fw - mw)[..., None] + fur_L * fw[..., None] + mail_L * mw[..., None]
s_['out'] = out
# ---- rider skin (both sets): low saturation, mid value, not gold, in the rider (group 3) or the head set
skin_px = []
for key, s2 in sets.items():
    # the skin is on rider piece 4 (torso, arms, head) and in the head set; olive paint, hue 15-70, saturation
    # 0.12-0.45 (gold is more saturated, the helmet rope red, the hair dark)
    rider = ((s2['g'] == 3) & (D['piece'][s2['f0']] == 4)) | ((key == 'wr_head') & s2['cov'])
    skin = rider & (s2['h'] > 15) & (s2['h'] < 70) & (s2['s'] > 0.12) & (s2['s'] < 0.45) & (s2['v'] > 0.18) & \
        (s2['v'] < 0.72)
    skin = ndimage.binary_opening(skin, iterations=1)
    s2['skin'] = ndimage.gaussian_filter(skin.astype(float), 1.0) * rider
    skin_px.append(s2['lum'][skin])
    s2['med_skin'] = float(np.median(s2['lum'][skin]))
med_skin = float(np.median(np.concatenate(skin_px)))
rep['skin'] = {'paint_lum': round(med_skin, 4), 'per_set': [round(s2['med_skin'], 4) for s2 in sets.values()],
               'target_lum': round(SKIN_LUM, 4),
               'texels': [int((s2['skin'] > 0.5).sum()) for s2 in sets.values()]}
hue_skin = lin(SKIN_RGB) / (lin(SKIN_RGB) @ LUMA)
# ---- trousers (rider piece 0: legs and feet): the orange paint to Maestro's dark brown; the feet (skin) stay
TRO_LUM = MC['trousers']['lum_median'] * ALB
TRO_RGB = np.array(MC['trousers']['srgb_median']) / 255
s_ = sets['wr']
tro = (s_['g'] == 3) & (D['piece'][s_['f0']] == 0) & (s_['h'] > 12) & (s_['h'] < 45) & (s_['s'] > 0.38)
tro = ndimage.binary_closing(ndimage.binary_opening(tro, iterations=1), iterations=2) & (s_['g'] == 3) & \
    (D['piece'][s_['f0']] == 0)
tw = ndimage.gaussian_filter(tro.astype(float), 1.0) * tro.astype(float)
med_tro = float(np.median(s_['lum'][tro]))
hue_tro = lin(TRO_RGB) / (lin(TRO_RGB) @ LUMA)
ch = s_['L'] / np.maximum(s_['lum'][..., None], 1e-5)
tro_L = (ch * 0.3 + hue_tro * 0.7) * (TRO_LUM * (s_['lum'] / med_tro) ** 0.9)[..., None]
s_['out'] = s_.get('out', s_['L']) * (1 - tw[..., None]) + tro_L * tw[..., None]
rep['trousers'] = {'texels': int(tro.sum()), 'paint_lum': round(med_tro, 4), 'target_lum': round(TRO_LUM, 4)}
for key, s2 in sets.items():
    base = s2.get('out', s2['L'])
    ch = s2['L'] / np.maximum(s2['lum'][..., None], 1e-5)
    # each set to the target at its own median, so the body and head paints meet at the neck
    sk = (ch * 0.15 + hue_skin * 0.85) * (SKIN_LUM * (s2['lum'] / s2['med_skin']) ** 0.8)[..., None]
    w = s2['skin'][..., None]
    s2['out'] = base * (1 - w) + sk * w
    col = (srgb(s2['out']) * 255 + 0.5).astype(np.uint8)
    col = pad(col, s2['cov'])
    Image.fromarray(col).save(T / f'{key}_basecolor.png')
    print('FINAL', key, T / f'{key}_basecolor.png')
(N / 'work' / 'compose_final.json').write_text(json.dumps(rep, indent=1))
print('COMPOSE', json.dumps(rep))
