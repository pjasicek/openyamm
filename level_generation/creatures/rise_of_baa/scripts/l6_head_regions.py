#!/usr/bin/env python3
"""Lane L6: region mask of one tier's 1K head paint on the head layout work/uv_head1.npz, with the body's own region
rules (scripts/tier_regions.json[<tier>], the same selectors as l6_regions.py: height, hue, saturation, value,
exclude_bones; same channel order), so the head material can carry the body material's ramps unchanged
(CLAUDE_CREATURE_TEXTURES.md: the head set uses the same region channels and ramps as the body; skin stays one
region across both). No ramps are fitted here: l6_add_tiers.py heads=... copies the skin's body ramps.
Optional "head_regions" in scripts/head_split.json: the names of the body regions that may take head texels (default
all). A region left out keeps its channel empty on the head, so a body rule whose colours the head paint also has
(the servant's red check coat hue on a warm face, the crossbowman's brown leather on skin and hair) cannot recolour
the head through that region's ramp.
Usage: l6_head_regions.py <family> <tier> [--prefix rob_head]
Writes textures/<prefix>_<t>_region_mask.png (1024 RGBA), <prefix>_<t>_regions.json, and the shader's mix with the
body ramps textures/rob_<t>_ramps.json (when present) as <prefix>_<t>_preview.png."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_headlib as HL  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('--prefix', default='rob_head')
a = ap.parse_args()
sys.path.insert(0, str(HL.CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

H = HL.Head(a.family)
HERE = H.P
T = HERE / 'textures'
name = f'{a.prefix}_{a.tier}'
spec = json.load(open(HERE / 'scripts' / 'tier_regions.json'))[a.tier]
col = RV.load_srgb(T / f'{name}_raw_graded.png')
S = col.shape[0]
tri_id, _ = H.raster(S)
cov, pos = H.texel_pos(S)
Hh, Sa, V = HL.hsv((col * 255).round().astype(np.uint8))
hb = H.before
skin_area = HL.body_skin_area(H, a.tier, S)
head_skin = json.load(open(HERE / 'scripts' / 'head_split.json')).get('head_skin')
if head_skin is not None and 'hue_max' not in head_skin:
    head_skin = head_skin.get(a.tier)  # per tier: {"a": {...}, "b": {...}}


def hue_in(h, ranges):
    out = np.zeros(h.shape, bool)
    for lo, hi in ranges:
        out |= (h >= lo) & (h <= hi)
    return out


def select(reg):
    sel = cov.copy()
    if 'y' in reg:
        sel &= (pos[..., 1] >= reg['y'][0]) & (pos[..., 1] <= reg['y'][1])
    if 'skin' in reg['name'].lower() and head_skin is not None and skin_area is not None:
        # head_split.json "head_skin" {hue_max, sat_min, val_min}: on the head the skin region is every texel the
        # head paint shows as skin by these bounds, instead of the body rule's colour picks (and the body's own skin
        # channel, itself patchy on the face), which left peach patches beside ramped ones (recruit: face and hair
        # share hue 10-30, the hair is darker)
        sel &= ((Hh <= head_skin['hue_max']) | (Hh >= 345)) & (Sa >= head_skin['sat_min'])
        sel &= (V >= head_skin['val_min']) & (V <= 0.98)
    else:
        if 'hue' in reg:
            sel &= hue_in(Hh, reg['hue'])
        if 'sat' in reg:
            sel &= (Sa >= reg['sat'][0]) & (Sa <= reg['sat'][1])
        if 'val' in reg:
            sel &= (V >= reg['val'][0]) & (V <= reg['val'][1])
        if 'skin' in reg['name'].lower() and skin_area is not None:
            # one skin across the neck: head texels the body build calls skin (its region carried through the same
            # triangles) that the head paint shows as skin join the skin region (hue capped at 30: blond and light
            # brown hair, hue 32-45, stays out)
            sel |= skin_area & HL.skin_mask((col * 255).round().astype(np.uint8)) & (Hh <= 30)
    if 'exclude_bones' in reg:
        bsel = np.array([any(s.lower() in str(n).lower() for s in reg['exclude_bones']) for n in hb['joint_names']])
        w = np.zeros(len(hb['pos']))
        for k in range(hb['joints'].shape[1]):
            w += hb['weights'][:, k] * bsel[hb['joints'][:, k]]
        drop = w[hb['tri']].mean(1) > 0.5
        sel &= ~(cov & drop[np.maximum(tri_id, 0)])
    sel = ndimage.binary_opening(sel, iterations=1)
    sel = ndimage.binary_closing(sel, iterations=2) & cov
    return sel


allowed = json.load(open(HERE / 'scripts' / 'head_split.json')).get('head_regions')
weights, report = [], []
taken = np.zeros((S, S), bool)
for reg in spec:
    sel = select(reg) & ~taken
    if allowed is not None and reg['name'] not in allowed:
        sel[:] = False
    taken |= sel
    w = ndimage.gaussian_filter(sel.astype(np.float64), 0.7) * cov
    w[sel] = 1.0
    weights.append(w)
    report.append({'name': reg['name'], 'texels': int(sel.sum()), 'share_of_head_pct': round(100 * sel.sum() / cov.sum(), 2)})
    print(a.family, a.tier, reg['name'], report[-1])
# the weights exist on centre-covered texels only (0 outside), and the gutter fill keeps every texel a triangle
# touches, so chart-border texels kept ~0.25 weights and bilinear lookups at every chart edge mixed unramped paint into
# the skin's colour: dark hairline cracks across the devotee's cheeks and temples (audit F5 2026-12-12). Pad each
# weight from the nearest covered texel.
_, (pad_y, pad_x) = ndimage.distance_transform_edt(~cov, return_indices=True)
RV.write_mask([w[pad_y, pad_x] for w in weights], T / f'{name}_region_mask.png', 1024)
json.dump({'tier': a.tier, 'rules': 'scripts/tier_regions.json', 'report': report}, open(T / f'{name}_regions.json', 'w'),
          indent=1)
ramps_path = T / f'rob_{a.tier}_ramps.json'
if ramps_path.exists():
    ramps = json.load(open(ramps_path))['ramps']
    assert len(ramps) == len(weights), 'body ramps and head regions differ in count'
    lum = RV.luminance(col)
    out = RV.srgb_to_linear(col)
    for w, ramp in zip(weights, ramps):
        lo, hi = ramp['range']
        i0, f = RV._hat_weights(np.clip((lum - lo) / (hi - lo), 0, 1))
        stops = np.asarray(ramp['colors'])
        out = out * (1 - w[..., None]) + (stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]) * w[..., None]
    Image.fromarray(HL.to_srgb8(out)).save(T / f'{name}_preview.png')
print('WROTE', T / f'{name}_region_mask.png')
