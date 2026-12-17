#!/usr/bin/env python3
"""Lane B2 (T->R): ramps of a colour-only skin on another skin's paint (TIERS.md: "B stays a ramp on A"), read by
l6_add_tiers.py as textures/rob_<skin>_ramps.json. Starts from the paint's own ramps (textures/rob_<paint>_ramps.json,
written by b2_regions.py) and recolours the regions named in scripts/tier_<skin>.json with xeen_tiers.recolour():
{"<region index>": {"mid": "#rrggbb", "contrast": k, "lift": l, "shadow": ..., "highlight": ...}, "_note": "..."},
or {"<region index>": {"ratio": [r, g, b]}}: a per-channel linear gain on the paint's ramp (maestro_ratio.py).
The reference luminance of each region is what the paint's ramp shows on the region's full-weight texels (the shader's
mapping), so "mid" is the region's mean colour on the new skin. Regions not named keep the paint's ramp.
A skin equal to its paint (a grade note on A's own colours) rewrites rob_<paint>_ramps.json in place; run it straight
after b2_regions.py (it refuses ramps that are already a recolour).
Usage: b2_tier_ramps.py <family> <skin letter> <paint>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
sys.path.insert(0, str(CREATURES / 'xeen_tiers_claude'))
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402
import xeen_tiers as XT  # noqa: E402

family, skin, paint = sys.argv[1:4]
HERE = CREATURES / f'rob_{family}_claude'
T = HERE / 'textures'
rules = json.loads((HERE / 'scripts' / f'tier_{skin}.json').read_text())
src = json.loads((T / f'rob_{paint}_ramps.json').read_text())
# skin == paint (a grade note on the paint's own skin, e.g. griffin A toward golden ochre): the paint's ramps are
# replaced, so they must be b2_regions.py's fresh output, never an earlier recolour
if skin == paint and 'paint' in src:
    sys.exit(f'rob_{paint}_ramps.json is already a recolour ({src["paint"]}): run b2_regions.py {family} {paint} first')
col = RV.load_srgb(T / f'rob_{paint}_raw_graded.png')
lum = RV.luminance(col)
# each channel resized on its own: PIL resizes RGBA premultiplied, which zeroed every region where channel 3 is 0
mask = np.stack([np.asarray(ch.resize(lum.shape[::-1], Image.BILINEAR), np.float64) / 255
                 for ch in Image.open(T / f'rob_{paint}_region_mask.png').convert('RGBA').split()], -1)
out = []
report = []
for i, ramp in enumerate(src['ramps']):
    rule = rules.get(str(i))
    if rule is None:
        out.append(ramp)
        report.append({'region': i, 'kept': True})
        continue
    if 'ratio' in rule:
        # per-channel linear gain on the paint's ramp (maestro_ratio.py: Maestro's other tier over tier A for the
        # region's pixels), the paint's detail and hue spread kept
        g = rule['ratio']
        cols = [[round(float(min(1.0, c[k] * g[k])), 6) for k in range(3)] for c in ramp['colors']]
        out.append({'range': ramp['range'], 'colors': cols})
        report.append({'region': i, 'rule': rule})
        continue
    lo, hi = ramp['range']
    sel = mask[..., i] > 0.5
    t = np.clip((lum[sel] - lo) / max(hi - lo, 1e-4), 0, 1)
    stops = np.array([XT.luminance(c) for c in ramp['colors']])
    ref = float(np.interp(t * 15, np.arange(16), stops).mean()) if t.size else XT.luminance(ramp['colors'][8])
    out.append({'range': ramp['range'], 'colors': XT.recolour(ramp['colors'], rule, ref)})
    report.append({'region': i, 'rule': rule, 'reference_lum': round(ref, 5), 'texels': int(sel.sum())})
doc = {'tier': skin, 'paint': paint, 'ramps': out, 'report': report, 'note': rules.get('_note', '')}
(T / f'rob_{skin}_ramps.json').write_text(json.dumps(doc, indent=1) + '\n')
print('WROTE', T / f'rob_{skin}_ramps.json', json.dumps(report)[:600])
