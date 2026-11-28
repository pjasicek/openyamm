#!/usr/bin/env python3
"""Per-tier base colour composites of the kc_apply armour (fs_model.sc's region step via kc_apply.composite) for
Blender renders: work/tiers/<tier>/<material name of tier A>.png, from a kc-built GLB folder.
    tier_maps.py <kc dir>"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[2] / 'level_generation/projects/hesper_hive/tools'))
import kc_apply  # noqa: E402

src = Path(sys.argv[1])
for name in kc_apply.PIT_ARMOUR:
    doc = kc_apply.Doc(src / name)
    mats = doc.json['materials']
    for tier in ('A', 'B', 'C'):
        m = next(x for x in mats if x['name'].endswith('_' + tier) and 'openyamm_region_mask' in x.get('extras', {}))
        base = np.asarray(doc.image(m['pbrMetallicRoughness']['baseColorTexture']['index'], 'RGB'), np.float64) / 255
        mask = np.asarray(doc.image(m['extras']['openyamm_region_mask']['index'], 'RGBA'), np.float64) / 255
        out = kc_apply.composite(base, mask, m['extras']['openyamm_region_ramps'])
        d = HERE / 'work/tiers' / tier
        d.mkdir(parents=True, exist_ok=True)
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(d / f"{m['name'][:-2]}_A.png")
    print('TIERS', name)
