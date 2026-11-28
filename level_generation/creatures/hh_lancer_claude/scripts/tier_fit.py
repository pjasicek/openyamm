"""Tier-A region ramps of one texture set fitted to its own graded paint (the shader then reproduces the paint);
kc_apply.py (H-77) keys the bound tiers' ramps from these per-stop luminances.
Usage: tier_fit.py <maps prefix> <channels> <out json>     (reads <prefix>_basecolor.png, <prefix>_region_mask.png)"""
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/claude_shared')
import region_variants as RV  # noqa: E402

prefix, channels, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
base = np.asarray(Image.open(f'{prefix}_basecolor.png').convert('RGB').resize((1024, 1024), Image.Resampling.BOX),
                  np.float32) / 255
mask = np.asarray(Image.open(f'{prefix}_region_mask.png').convert('RGBA').resize((1024, 1024),
                  Image.Resampling.BILINEAR), np.float32) / 255
ramps, report = [], {}
for ch in range(channels):
    fitted, rep = RV.fit_ramps(base, {'a': base}, mask[..., ch])
    ramps.append(fitted['a'])
    report['RGBA'[ch]] = rep['a']
json.dump({'ramps': ramps, 'report': report}, open(out, 'w'), indent=1)
print('TIER_FIT', out, {k: v.get('mean_abs_8bit') for k, v in report.items()})
