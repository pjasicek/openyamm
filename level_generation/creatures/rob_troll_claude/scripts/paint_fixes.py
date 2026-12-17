"""Paint edits of the close-up audit (lane F5, 2026-12-12), applied to the graded paint of one tier after compose_tier.py
and before tier_regions.py / finalize_maps.py (both read textures/rob_<t>_fixed.png when it exists).
Always starts from textures/rob_<t>_raw_graded.png, so a rerun gives the same result.

- a "nose": Meshy painted the nose tip a muted tan (hue ~43) where the masters and Maestro xm1250 have green skin. The
  tan texels fell into tier A's hair region (y >= 1.28, hue 0-48) and its ramp turned them flat cream with a hard
  edge. They are recoloured to the surrounding green skin by luminance-quantile matching (each tan texel takes the
  colour of the skin texel at the same luminance rank, so the paint's own fine detail stays), weighted softly by
  3D distance from the nose tip and by hue (no per-face cut). They then join the skin region by their colour.
- c "hair cards": tier C's crest cards carry patches of Meshy's brown lumpy skin paint where the masters and Maestro
  xm1252 have black dreadlocks. On the hair cards (whole detached mesh pieces, tier_regions.json c/hair "islands"),
  texels brighter than the black paint are recoloured to the cards' own black paint by luminance-quantile matching
  (soft by value), so the hair ramp gets a narrow range of black and keeps the strand detail.

Every edit re-pads the gutter from the centre-covered texels (texlib.pad), so bilinear lookups at chart borders read the
edited paint (the crimson_lord lesson). Writes textures/rob_<t>_fixed.png and review/f5/paint_fix_<t>.png (changed
texels, strength as grey).
Usage (any folder): paint_fixes.py <tier>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
import texlib  # noqa: E402

tier = sys.argv[1]
T = HERE / 'textures'
CFG = json.load(open(HERE / 'rob.json'))
layout = np.load(HERE / CFG['layout'])
col = np.asarray(Image.open(T / f'rob_{tier}_raw_graded.png').convert('RGB'), np.float64)
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
pos = np.zeros((S, S, 3))
pos[cov] = (layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
hsv = np.asarray(Image.fromarray(col.round().astype(np.uint8)).convert('HSV'), np.float64)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
LUMA = np.array([0.2126, 0.7152, 0.0722])
lum = col @ LUMA


def smoothstep(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def quantile_match(dst, ref):
    """Colours for the dst texels: each takes the reference colour at its own luminance rank (reference sorted by
    luminance and smoothed along that order, palette-like, no pixel noise)."""
    ref_col = col[ref]
    order = np.argsort(ref_col @ LUMA)
    ref_sorted = ndimage.uniform_filter1d(ref_col[order], max(len(order) // 64, 1), axis=0)
    q = np.argsort(np.argsort(lum[dst])) / max(dst.sum() - 1, 1)
    return ref_sorted[np.clip((q * (len(order) - 1)).round().astype(int), 0, len(order) - 1)]


out = col.copy()
weight = np.zeros((S, S))
if tier == 'a':
    tip = np.array([-0.006, 1.394, 0.213])                  # bind-pose nose tip (tan blob centre)
    d = np.linalg.norm(pos - tip, axis=-1)
    near = (1 - smoothstep(d, 0.032, 0.042)) * cov            # the tan reaches 0.04 m (nose wings); eyes at 0.048
    tan = 1 - smoothstep(H, 48, 56)                           # skin hue 60-80, the tan 40-48
    w = near * tan * (Sa > 0.2)
    ref = cov & (d > 0.03) & (d < 0.07) & (H >= 56) & (H <= 100) & (Sa >= 0.3)   # green skin round the nose
    dst = w > 0.01
    out[dst] = col[dst] * (1 - w[dst, None]) + quantile_match(dst, ref) * w[dst, None]
    weight = np.where(dst, w, 0)
elif tier == 'c':
    rule = next(g for g in json.load(open(HERE / 'scripts' / 'tier_regions.json'))['c'] if g['name'] == 'hair')['islands']
    d = np.load(HERE / 'work' / 'lod0_before.npz')
    cards = texlib.detached_islands(d['tri'], d['weld'], layout['xyz'], tri_id, V, rule)
    w = smoothstep(V, 0.10, 0.20) * cards                     # the black paint is V < 0.10, the brown skin V 0.25-0.6
    ref = cards & (V < 0.10)
    dst = w > 0.01
    out[dst] = col[dst] * (1 - w[dst, None]) + quantile_match(dst, ref) * w[dst, None]
    weight = np.where(dst, w, 0)
else:
    sys.exit(f'no paint fixes for tier {tier}')

out = texlib.pad(out, cov)
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(T / f'rob_{tier}_fixed.png')
(HERE / 'review' / 'f5').mkdir(parents=True, exist_ok=True)
Image.fromarray((weight * 255).round().astype(np.uint8)).save(HERE / 'review' / 'f5' / f'paint_fix_{tier}.png')
print('PAINT_FIX', tier, 'texels', int((weight > 0.01).sum()), 'full', int((weight > 0.99).sum()))
