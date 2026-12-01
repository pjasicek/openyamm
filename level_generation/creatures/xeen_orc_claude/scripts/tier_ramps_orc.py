#!/usr/bin/env python3
"""Orc skins: one shared body set + head set, four regions (compose_orc.py): R leotard, G trousers (thighs and
knees above the boots), B skin, A gloves (forearms and hands). Trousers and gloves take the row's skin ramp unless the
row wears them, so no seam shows. The helmet is steel in every tier (no fifth channel).
Which picture a row draws comes from level_generation/creatures/xeen_tiers_claude/xeen_monster_images.json: Orc A/B and
Snog draw X6 (the paint: ochre-brown skin, teal leotard); Orc Guard C and Orc Elite (dark index 74) draw D40 (dark skin,
brown leather vest over a teal shirt, green trousers, red loincloth, chain sleeves: here the leotard is the vest, the
trousers channel green, the gloves channel grey for the chain sleeves and bracers; the teal shirt and red loincloth
have no region); Orc Shaman and Shaalth (dark index 75) draw D43 (tan skin, blue robe and gloves, black leggings; the
grey fur chest with yellow bands has no region). Drum-Master, Captain and Archer have no picture of their own.
Every region of every variant keeps the paint's shading: stop k = mid colour (linear) x (A's stop luminance / the
region's mean shown luminance) ^ contrast (the xeen_tiers_claude 'mid' rule, as the sorceress).
The head set uses the same channels and ramps as the body (merge_head_material.py requires it); each channel's ramp is
fitted over the body and head texels together. Writes textures/orc_ramps.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

# variant: (skin, leotard, helmet, gloves) sRGB mid colours; None = the paint (tier A's fit); 'skin' = the skin ramp
# variant: (skin, leotard, trousers, gloves) sRGB mid colours; None = the paint (tier A's fit); 'skin' = the skin ramp
DESIGN = {
    'orc_a':     (None,            None,            'skin',          'skin'),          # Orc (X6)
    'orc_b':     ((122, 96, 62),   (72, 96, 46),    'skin',          'skin'),          # Orc Archer: olive-brown, moss green
    'orc_c':     ((112, 74, 50),   (128, 84, 46),   (58, 116, 44),   (92, 94, 98)),    # Orc Guard (D40): leather vest, green trousers, chain sleeves
    'orc_dm':    ((100, 64, 42),   (170, 128, 40),  'skin',          'skin'),          # Drum-Master (no picture): mustard
    'orc_e':     ((86, 58, 42),    (70, 44, 30),    (30, 84, 36),    (58, 60, 66)),    # Orc Elite (D40, darker): dark leather, dark green, dark iron
    'orc_sh':    ((160, 108, 70),  (34, 56, 170),   (26, 26, 34),    (34, 56, 170)),   # Orc Shaman (D43): blue robe + gloves, black leggings
    'orc_cap':   ((118, 66, 46),   (140, 24, 24),   'skin',          'skin'),          # Orc Captain (no picture): deep red
    'orc_snog':  ((158, 130, 102), (150, 136, 108), 'skin',          'skin'),          # Snog (X6 look): pale, undyed rags
    'orc_sha':   ((104, 66, 44),   (54, 22, 120),   (16, 14, 20),    (54, 22, 120)),   # Shaalth (D43, the boss): deep indigo-violet robe + gloves
}
CONTRAST = {0: 1.05, 2: 1.0}
CH = {'leotard': 0, 'skin': 2}
bb = RV.load_srgb(ROOT / 'textures/orc_basecolor_graded.png', 1024)
hb = RV.load_srgb(ROOT / 'textures/orc_head_basecolor_graded.png', 1024)
bm = np.asarray(Image.open(ROOT / 'textures/orc_region_mask.png').convert('RGBA'), np.float64) / 255
hm = np.asarray(Image.open(ROOT / 'textures/orc_head_region_mask.png').convert('RGBA'), np.float64) / 255
base = np.concatenate([bb, hb], 1); mask = np.concatenate([bm, hm], 1)
# tier A is fitted on each region's clean texels only (the paint put 11 % skin-brown on the leotard's rims and some teal
# on the skin hidden under its edges; the ramp recolours those to the region's own colour, as intended)
mxs = base.max(-1); mns = base.min(-1); sat = np.where(mxs > 1e-4, (mxs - mns) / np.maximum(mxs, 1e-4), 0)
hue = np.degrees(np.arctan2(np.sqrt(3) * (base[..., 1] - base[..., 2]), 2 * base[..., 0] - base[..., 1] - base[..., 2])) % 360
CLEAN = {0: (hue > 120) & (hue < 240), 2: ((hue < 45) | (hue > 330)) & (sat > 0.25)}
fit, rep = {}, {}
for name, c in CH.items():
    w = mask[..., c] * CLEAN.get(c, True)
    r, e = RV.fit_ramps(base, {'a': base}, w)
    fit[c] = r['a']; rep[name] = e['a']
lum = RV.luminance(base)


def mid_ramp(c, mid, k):
    ra = fit[c]; lin_a = np.array(ra['colors']); lum_stops = lin_a @ RV.LUMA
    core = (mask[..., c] >= 0.9) & CLEAN[c]
    t = np.clip((lum[core] - ra['range'][0]) / (ra['range'][1] - ra['range'][0]), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f; mean = float(shown.mean())
    ml = RV.srgb_to_linear(np.array(mid) / 255.0)
    ratio = np.maximum(lum_stops / mean, 1e-4) ** k
    sr = (np.maximum(shown / mean, 1e-4) ** k).mean()
    return {'range': ra['range'], 'colors': np.round(np.clip(ml[None, :] * (ratio / sr)[:, None], 0, 1), 6).tolist()}


ramps = {}
for v, (sk, le, tr, gl) in DESIGN.items():
    out = [None] * 4
    out[0] = fit[0] if le is None else mid_ramp(0, le, CONTRAST[0])
    out[2] = fit[2] if sk is None else mid_ramp(2, sk, CONTRAST[2])
    for c, mid in ((1, tr), (3, gl)):      # on the skin's luminance range and shading
        out[c] = out[2] if mid == 'skin' else mid_ramp(2, mid, 1.0)
    ramps[v] = out
mats = [{'base': 'Orc_A', 'prefix': 'Orc', 'mask': 'orc_region_mask.png', 'ramps': ramps},
        {'base': 'OrcHead_A', 'prefix': 'OrcHead', 'mask': 'orc_head_region_mask.png', 'ramps': ramps}]
json.dump({'variants': list(ramps), 'materials': mats,
           'fit_report': {'tier_a_fit': rep, 'design_mid_srgb': {v: d for v, d in DESIGN.items()}}},
          open(ROOT / 'textures/orc_ramps.json', 'w'), indent=1)
print('RAMPS tier-A fit', json.dumps(rep))
