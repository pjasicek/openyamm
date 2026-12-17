#!/usr/bin/env python3
"""Lane L6 (audit F5, 2026-12-12): match a limb's skin paint to a reference skin part in a tier's graded body colour,
between l6_skin_smooth.py and l6_regions.py (l6_repaint.sh runs it when the project has scripts/skin_match.json).

Why: Meshy carried the robe's pebble pattern onto the devotee's bare forearms, and l6_skin_smooth.py (head and hands
only) left them as they were, so the forearms showed a pebbled, lighter skin with a hard tone step at the wrist against
the smooth, darker hands, and the skin ramp (fitted by luminance quantile over all skin) stretched the pebbles further.

What: per entry, the skin texels of triangles weighted to the "bones" (substring match, e.g. B_L_Forearm) take the
reference part's skin tone (the "ref_bones" texels' median low-pass colour, linear RGB) with their own shading kept
damped (low-pass relative to their own mean, raised to "keep_shading") and their own fine detail scaled to the
reference's detail amplitude (never above 1): the paint's detail is kept, not blurred over. The share is per texel,
from the vertex weights interpolated over each texel (bone share / (bone share + reference share)) through a
smoothstep "share": [a, b], so the change fades out towards the wrist and both sides of the wrist seam meet on the
same tone. Skin texels: not the robe (hue in "not_hue" with saturation above "not_sat") and inside the bones' area;
the low-pass is taken over skin texels only (no robe colour bleeds in).

scripts/skin_match.json: {"<tier>": [{"name", "bones": [..], "ref_bones": [..], "share": [a, b], "sigma": texels,
"keep_shading": 0..1, "not_hue": [[lo, hi]], "not_sat": s}]}
The graded image is kept once as textures/rob_<t>_raw_graded_preskinmatch.png and read from there (rerunnable).
Writes review/paint/<t>_skin_match_<name>.png (before | after crops).
Usage: l6_skin_match.py <family> <tier>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

fam, tier = sys.argv[1:3]
P = CREATURES / f'rob_{fam}_claude'
T = P / 'textures'
cfg = json.load(open(P / 'scripts' / 'skin_match.json')).get(tier, [])
src = T / f'rob_{tier}_raw_graded.png'
keep = T / f'rob_{tier}_raw_graded_preskinmatch.png'
if not cfg:
    print('SKIN MATCH', fam, tier, 'none')
    sys.exit(0)
if not keep.exists():
    shutil.copyfile(src, keep)
srgb = np.asarray(Image.open(keep).convert('RGB'), np.float64) / 255
before = (srgb * 255).round().astype(np.uint8)
lin = RV.srgb_to_linear(srgb)
S = srgb.shape[0]
r = np.load(P / 'work' / f'raster{S}.npz')
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
names = [str(n) for n in d['joint_names']]
hsv = np.asarray(Image.fromarray(before).convert('HSV'), np.float64)
hue, sat = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255


def texel_weight(subs):
    """Per texel: the summed skin weight of the joints whose names contain any substring (vertex weights
    interpolated with the texel's barycentrics)."""
    sel = np.array([any(s in n for s in subs) for n in names])
    vw = (d['weights'] * sel[d['joints']]).sum(1)
    out = np.zeros((S, S))
    out[cov] = (vw[d['tri'][tid[cov]]] * bary[cov]).sum(1)
    return out


def masked_lowpass(img, m, sigma):
    num = ndimage.gaussian_filter(img * m[..., None], (sigma, sigma, 0))
    den = ndimage.gaussian_filter(m.astype(np.float64), sigma)
    return num / np.maximum(den, 1e-6)[..., None]


out = lin.copy()
for e in cfg:
    wb, wr = texel_weight(e['bones']), texel_weight(e['ref_bones'])
    robe = np.zeros((S, S), bool)
    for lo, hi in e.get('not_hue', [[150, 215]]):
        robe |= (hue >= lo) & (hue <= hi) & (sat > e.get('not_sat', 0.12))
    area = cov & (wb + wr > 0.5)
    skin = area & ~robe
    skin = ndimage.binary_opening(skin, iterations=1) & area
    share = wb / np.maximum(wb + wr, 1e-6)
    a0, a1 = e.get('share', [0.3, 0.7])
    t = np.clip((share - a0) / (a1 - a0), 0, 1)
    alpha = t * t * (3 - 2 * t) * skin
    ref = skin & (share < a0)
    tgt = skin & (share >= a0)
    sigma = e.get('sigma', 8)
    low = masked_lowpass(lin, skin, sigma)
    rel = lin / np.maximum(low, 1e-5)  # fine detail as a ratio to the local tone
    ref_low = np.median(low[ref], 0)
    ref_amp = np.std(np.log(np.maximum(rel[ref] @ RV.LUMA, 1e-4)))
    tgt_low_mean = np.median(low[tgt], 0)
    tgt_amp = np.std(np.log(np.maximum(rel[tgt] @ RV.LUMA, 1e-4)))
    k = min(1.0, ref_amp / max(tgt_amp, 1e-6))
    shading = (low / tgt_low_mean) ** e.get('keep_shading', 0.4)
    new = ref_low * shading * np.exp(k * np.log(np.maximum(rel, 1e-4)))
    out = out * (1 - alpha[..., None]) + new * alpha[..., None]
    print(f'SKIN MATCH {fam} {tier} {e["name"]}: {int(tgt.sum())} texels to {int(ref.sum())} reference texels; tone '
          f'{np.round(tgt_low_mean * 255, 1).tolist()} -> {np.round(ref_low * 255, 1).tolist()} (linear x255), '
          f'detail amplitude {tgt_amp:.3f} -> x{k:.2f} (reference {ref_amp:.3f}), keep_shading {e.get("keep_shading", 0.4)}')
    ys, xs = np.nonzero(alpha > 0)
    if len(xs):
        lab, n = ndimage.label(ndimage.binary_dilation(alpha > 0, iterations=4))
        sizes = ndimage.sum(alpha > 0, lab, range(1, n + 1))
        k0 = int(np.argmax(sizes)) + 1
        yy, xx = np.nonzero(lab == k0)
        y0, y1, x0, x1 = max(yy.min() - 10, 0), min(yy.max() + 11, S), max(xx.min() - 10, 0), min(xx.max() + 11, S)
        aft = np.clip(np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055), 0, 1)
        A = Image.fromarray(before[y0:y1, x0:x1])
        B = Image.fromarray((aft[y0:y1, x0:x1] * 255).round().astype(np.uint8))
        s = max(1, min(4, 700 // max(A.width, A.height)))
        A, B = A.resize((A.width * s, A.height * s), Image.NEAREST), B.resize((B.width * s, B.height * s), Image.NEAREST)
        sheet = Image.new('RGB', (A.width * 2 + 8, A.height), (40, 40, 40))
        sheet.paste(A, (0, 0))
        sheet.paste(B, (A.width + 8, 0))
        f = P / 'review' / 'paint' / f'{tier}_skin_match_{e["name"]}.png'
        f.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(f)
        print('SHEET', f)
res = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
Image.fromarray((np.clip(res, 0, 1) * 255).round().astype(np.uint8)).save(src)
print('WROTE', src)
