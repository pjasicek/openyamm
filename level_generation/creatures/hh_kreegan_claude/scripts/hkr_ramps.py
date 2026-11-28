"""Tier ramps of the hellworld Kreegan body (DECISIONS.md H-3) and their GLB step.

Tier A of every region reproduces the paint: 16 stops = the region's mean linear colour at 16 luminance quantiles
(2nd-98th percentile range, full-weight texels). Other tiers recolour that ramp with claude_shared/kreegan_skin.py
recolour() (keeps the luminance spread, hits the target colour at 70 % of the ramp, lifts dark highlights).
Regions: R flesh, G harness, B chitin (hkr_compose.py).

CLI:
  hkr_ramps.py fit <maps prefix> <out json>              palette per caste/tier -> {material prefix: {tier: [ramps]}}
  hkr_ramps.py apply <in glb> <ramps json> <out glb>     writes extras.openyamm_region_ramps on every material whose
                                                         name matches <prefix>_<TIER>[_LODn]
"""
import json
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/claude_shared')
import kreegan_skin as K  # noqa: E402
from glb import Glb  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])
# Hellworld palette (H-3). Per caste prefix and tier: flesh, harness, chitin (sRGB hex at 70 % of the ramp; None =
# tier A = the paint itself). Cinder Reach key: ash grey with ember.
PALETTE = {
    'HSD': {   # Drudge (bare): A maroon flesh, B ash-grey flesh, C ember-rust flesh
        'a': [None, None, None],
        'b': ['#6d5e5a', '#3a302c', '#2a2628'],
        'c': ['#8a3420', '#3c2620', '#2c1a1a'],
    },
    'HKR': {   # Trooper body under the shell: A maroon, B bruise violet, C black crimson
        'a': [None, None, None],
        'b': ['#5c2f4f', '#30242c', '#251b2e'],
        'c': ['#4a1620', '#2a1a1c', '#1d1216'],
    },
}


def linear(srgb):
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def fit(prefix, out):
    col = linear(np.asarray(Image.open(f'{prefix}_basecolor.png').convert('RGB').resize((1024, 1024)),
                            np.float64) / 255)
    mask = np.asarray(Image.open(f'{prefix}_region_mask.png').convert('RGBA'), np.float64) / 255
    lum = col @ LUMA
    base = []
    for ch in range(3):
        sel = mask[..., ch] > 0.9
        lo, hi = np.percentile(lum[sel], [2, 98])
        q = np.quantile(lum[sel], np.linspace(0.02, 0.98, 16))
        order = np.argsort(lum[sel])
        colors = []
        vals = col[sel][order]
        ls = lum[sel][order]
        for v in q:
            k = np.searchsorted(ls, v)
            colors.append(vals[max(0, k - 200):k + 200].mean(0))
        base.append({'range': [round(float(lo), 6), round(float(max(hi, lo + 1e-3)), 6)],
                     'colors': np.round(np.array(colors), 6).tolist()})
    result = {}
    for caste, tiers in PALETTE.items():
        result[caste] = {}
        for tier, targets in tiers.items():
            result[caste][tier] = [b if t is None else K.recolour(b, t) for b, t in zip(base, targets)]
    json.dump(result, open(out, 'w'), indent=1)
    print('HKR_RAMPS', {c: {t: [K.measure(r) for r in rs] for t, rs in v.items()} for c, v in result.items()})


def apply(src, ramps_path, dst):
    ramps = json.load(open(ramps_path))
    g = Glb(src)
    hits = 0
    drudge = any(m.get('name') == 'HSD_A' for m in g.doc['materials'])
    for m in g.doc['materials']:
        if drudge and m.get('name') == 'Demon_Iris':
            m['pbrMetallicRoughness']['baseColorFactor'] = [.82, .22, .035, 1]
            m['emissiveFactor'] = [.62, .11, .012]
        hit = re.match(r'^([A-Z]+)_([ABC])(?:_LOD\d)?$', m.get('name', ''))
        if not hit or hit.group(1) not in ramps:
            continue
        m.setdefault('extras', {})['openyamm_region_ramps'] = ramps[hit.group(1)][hit.group(2).lower()]
        hits += 1
    g.save(dst)
    print('HKR_RAMPS_APPLY', hits, 'materials')


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        fit(sys.argv[2], sys.argv[3])
    else:
        apply(sys.argv[2], sys.argv[3], sys.argv[4])
