"""Region mask, ramps and emission mask of rob_cerberus from the NEW graded paint (CLAUDE_CREATURE_TEXTURES.md; never
the base's mask). Layout: the hound's (work/layout.npz, raster2048.npz; make_layout.py).

Regions (mask channels):
  R fur     every low-saturation texel that is not bone (below): its colours are matched to the masters' fur by
            luminance quantile (the paint came out mid grey, the masters are charcoal to black with a brown sheen)
  G bone    horns (the horn charts above the skull and pale texels on the horns' lower faces), the whole paws
            (claws and pads) and the pale spine ridge (within 2 cm of the back's top line): darkened
            to the masters' dark grey-brown horn (`mid`, kept contrast); the reviewers asked for a dark ridge and claws
Unmasked: teeth, gums and tongue, inner ears and eyes keep the paint.
Emission (1K grey): the red eye texels only (Maestro's red eyes); the material's emissive colour turns dim red in apply.py.

Usage: regions.py
Writes textures/cerb_region_mask.png, cerb_ramps.json, cerb_emission_mask.png, cerb_preview.png (shader's mix)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import region_variants as RV  # noqa: E402

T = HERE / 'textures'
S = 2048
HORN_CHARTS = (105, 41, 37)      # chart_probe.py: the two long horns and the small middle horn (min y > 0.9)
FUR_CONTRAST = 0.6
FUR_GAIN = 0.35              # linear, about x0.62 in sRGB: fur mean near #1c1715, toward Maestro's near-black (orchestrator 2026-12-11)
BONE_MID = '#3a3431'             # masters' horn and claw colour (dark grey-brown), as the T candidate's channel 2
BONE_CONTRAST = 0.55          # flatter than the T candidate: the paint's horn scales and pale ridge are high-contrast
EYE_BOX = ((0.035, 0.115), (0.815, 0.885), (1.03, 1.135))   # |x|, y, z of the eyes (red_probe.py)

col = RV.load_srgb(T / 'cerb_raw_graded.png')
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
lay = np.load(HERE / 'work' / 'layout.npz')
pos = np.zeros((S, S, 3))
pos[cov] = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
charts = np.load(HERE / 'work' / 'charts2048.npy')
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
X, Y, Z = pos[..., 0], pos[..., 1], pos[..., 2]
red = ((H <= 25) | (H >= 330)) & (Sa > 0.22)

horns = np.isin(charts, HORN_CHARTS) & cov
# the horns' lower faces lie in the head charts: pale texels above the skull behind the brow
horns |= cov & (Y > 0.92) & (Z < 1.0) & (Z > 0.86) & (V > 0.26) & (Sa < 0.2) & (np.abs(X) > 0.015)
horns = ndimage.binary_opening(horns, iterations=1) | (np.isin(charts, HORN_CHARTS) & cov)
claws = cov & (Y < 0.055)                                      # whole paws: claws and pads dark (reviewers)
# spine ridge: pale texels within 2 cm of the back's top line (per 2 cm slice along z), not the chest
top = np.full(130, -np.inf)
zi = np.clip(((Z + 1.3) / 0.02).astype(int), 0, 129)
back = cov & (np.abs(X) < 0.05)
np.maximum.at(top, zi[back], Y[back])
spine = cov & (np.abs(X) < 0.018) & (Y > top[zi] - 0.02) & (Y > 0.5) & (Z < 0.85) & (Z > -0.45) & (V > 0.26) \
    & (Sa < 0.2)
spine = ndimage.binary_closing(spine, iterations=2) & cov & (np.abs(X) < 0.022) & (Y > top[zi] - 0.025)
bone = ndimage.binary_closing(horns | claws | spine, iterations=2) & cov
mouth = cov & (Z > 1.0) & (Y < 0.81) & (Y > 0.66)          # muzzle front: teeth, gums, tongue (unmasked)
teeth_or_gum = mouth & (red | (V > 0.33))
eye = cov & (np.abs(X) > EYE_BOX[0][0]) & (np.abs(X) < EYE_BOX[0][1]) & (Y > EYE_BOX[1][0]) & (Y < EYE_BOX[1][1]) \
    & (Z > EYE_BOX[2][0]) & (Z < EYE_BOX[2][1]) & red & (V > 0.22)
ears = cov & red & (Y > 0.88) & (Z > 0.85) & (Z < 1.0)
fur = cov & ~bone & ~teeth_or_gum & ~eye & ~ears & ~(red & (Sa > 0.35))
fur = ndimage.binary_opening(fur, iterations=1) & cov


def masters_fur():
    out = []
    for view in ('01_front', '02_back', '03_left', '04_right'):
        m = np.asarray(Image.open(HERE / 'requests' / 'masters_a' / f'{view}.png').convert('RGBA'), np.float64)
        px = m[m[..., 3] > 250][:, :3] / 255
        mh = np.asarray(Image.fromarray((px[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0]
        h = mh[:, 0] * 360 / 255
        ok = (mh[:, 1] / 255 < 0.35) & ~(((h <= 25) | (h >= 330)) & (mh[:, 1] / 255 > 0.25))
        out.append(px[ok])
    return np.concatenate(out)


lum = RV.luminance(col)
weights, ramps, report = [], [], []

# fur: luminance quantile match to the masters' fur
mp = masters_fur()
mlum = RV.luminance(mp)
mp_sorted = mp[np.argsort(mlum)]
q = np.argsort(np.argsort(lum[fur])) / max(fur.sum() - 1, 1)
idx = np.clip((q * (len(mp_sorted) - 1)).round().astype(int), 0, len(mp_sorted) - 1)
k = max(len(mp_sorted) // 64, 1)
smooth = ndimage.uniform_filter1d(RV.srgb_to_linear(mp_sorted), k, axis=0)
tl = RV.srgb_to_linear(col.copy())
tl[fur] = smooth[idx]
# flatten the fur around its mean luminance: Meshy's rope weave puts many texels at the masters' top highlights, which
# read as white flecks close up (viewer head shots); FUR_CONTRAST < 1 keeps the strands but drops the speckle
fl = tl[fur] @ np.array([0.2126, 0.7152, 0.0722])
fm = fl.mean()
tl[fur] *= (((np.maximum(fl, 1e-6) / fm) ** FUR_CONTRAST) * fm / np.maximum(fl, 1e-6))[:, None]
tl[fur] *= FUR_GAIN    # the masters' fur (mean #2e2826) renders mid grey in the viewer; Maestro's body mean is #201a17
target = np.where(tl <= 0.0031308, tl * 12.92, 1.055 * np.clip(tl, 0, None) ** (1 / 2.4) - 0.055)
w = ndimage.gaussian_filter(fur.astype(np.float64), 0.7) * cov
w[fur] = 1.0
fitted, err = RV.fit_ramps(col, {'a': target}, w)
ramps.append(fitted['a'])
weights.append(w)
report.append({'name': 'fur', 'texels': int(fur.sum()), 'share_pct': round(100 * fur.sum() / cov.sum(), 2), 'fit': err,
               'contrast': FUR_CONTRAST, 'gain': FUR_GAIN, 'master_pixels': int(len(mp)), 'master_mean_srgb': (mp.mean(0) * 255).round(1).tolist()})

# bone: mid colour, contrast kept
mid = np.array([int(BONE_MID[i:i + 2], 16) for i in (1, 3, 5)]) / 255
mid_lum = RV.luminance(mid[None])[0]
ratio = (lum / max(lum[bone].mean(), 1e-6)) ** BONE_CONTRAST
target = np.clip(mid[None, None, :] * ratio[..., None], 0, 1)
target = np.where(bone[..., None], target, col)
w = ndimage.gaussian_filter(bone.astype(np.float64), 0.7) * cov
w[bone] = 1.0
w = np.minimum(w, 1 - weights[0] * (weights[0] > 0.999))
fitted, err = RV.fit_ramps(col, {'a': target}, w)
ramps.append(fitted['a'])
weights.append(w)
report.append({'name': 'bone', 'texels': int(bone.sum()), 'horns': int(horns.sum()), 'claws': int(claws.sum()),
               'spine': int(spine.sum()), 'mid': BONE_MID, 'contrast': BONE_CONTRAST, 'fit': err})

RV.write_mask(weights, T / 'cerb_region_mask.png', 1024)
em = ndimage.binary_dilation(eye, iterations=2) & cov
emi = ndimage.gaussian_filter(em.astype(np.float64), 1.0)
Image.fromarray((np.clip(emi, 0, 1) * 255).round().astype(np.uint8)).resize((1024, 1024), Image.Resampling.BOX) \
    .convert('RGB').save(T / 'cerb_emission_mask.png')
report.append({'name': 'emission (eyes)', 'texels': int(eye.sum())})
json.dump({'ramps': ramps, 'report': report}, open(T / 'cerb_ramps.json', 'w'), indent=1)

lin = RV.srgb_to_linear(col)
out = lin.copy()
for w, ramp in zip(weights, ramps):
    lo, hi = ramp['range']
    t = np.clip((lum - lo) / (hi - lo), 0, 1)
    i0, f = RV._hat_weights(t)
    stops = np.asarray(ramp['colors'])
    rc = stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]
    out = out * (1 - w[..., None]) + rc * w[..., None]
srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
Image.fromarray(np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / 'cerb_preview.png')
for rep in report:
    print(rep)
