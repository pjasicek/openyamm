"""Tier ramps of one texture set (H-3: tiers differ only in the flesh / chitin / leather ramps; bone and ember never).
Tier A is fitted to the graded paint itself (the shader reproduces the paint); B, C and Vharg are fitted to the paint
recoloured per class by an HSV transform (hue shift in degrees, saturation and value factors) from TIERS below.

Usage: tier_ramps.py <maps prefix> <regions comma list> <out json>
Reads <prefix>_basecolor.png and <prefix>_region_mask.png; writes {variant: [ramp per mask channel]} and a report."""
import colorsys
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/claude_shared')
import region_variants as RV  # noqa: E402

# class -> (hue shift deg, saturation x, value x); identity for A
TIERS = {
    'ov_a': {},
    'ov_b': {'flesh': (-8, 1.05, 0.80), 'chitin': (-22, 1.30, 1.00), 'leather': (-10, 1.0, 0.85)},
    'ov_c': {'flesh': (-24, 0.95, 0.82), 'chitin': (0, 0.55, 0.72), 'leather': (-40, 0.9, 0.80)},
    'ov_vharg': {'flesh': (14, 0.80, 0.92), 'chitin': (55, 0.85, 0.95), 'leather': (16, 0.90, 1.00)},
}


def hsv_shift(rgb, dh, ks, kv):
    """rgb HxNx3 in 0..1 (sRGB) -> shifted."""
    flat = rgb.reshape(-1, 3)
    mx, mn = flat.max(1), flat.min(1)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = flat.T
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    v = mx
    h = (h + dh / 360) % 1
    s = np.clip(s * ks, 0, 1)
    v = np.clip(v * kv, 0, 1)
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    out = np.select([i[:, None] == k for k in range(6)],
                    [np.stack(x, 1) for x in ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))])
    return out.reshape(rgb.shape)


prefix, regions, out = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
base = np.asarray(Image.open(f'{prefix}_basecolor.png').convert('RGB'), np.float32) / 255
S = base.shape[0]
with Image.open(f'{prefix}_region_mask.png') as image:
    mask = np.stack([np.asarray(band.resize((S, S), Image.Resampling.BILINEAR), np.float32)
                     for band in image.convert('RGBA').split()], -1) / 255
step = max(1, S // 1024)                 # fit on at most 1024^2 texels
base_s = base[::step, ::step]
ramps = {v: [] for v in TIERS}
report = {}
for ch, cls in enumerate(regions):
    w = mask[::step, ::step, ch]
    tiers = {}
    for variant, table in TIERS.items():
        dh, ks, kv = table.get(cls, (0, 1, 1))
        tiers[variant] = base_s if (dh, ks, kv) == (0, 1, 1) else hsv_shift(base_s, dh, ks, kv)
    fitted, rep = RV.fit_ramps(base_s, tiers, w)
    for variant in TIERS:
        ramps[variant].append(fitted[variant])
    report[cls] = rep
json.dump({'ramps': ramps, 'regions': regions, 'tiers': {k: {c: list(t) for c, t in v.items()} for k, v in
                                                             TIERS.items()}, 'report': report}, open(out, 'w'),
          indent=1)
print('RAMPS', out, json.dumps({c: {v: rep[v]['mean_abs_8bit'] for v in TIERS} for c, rep in report.items()}))
