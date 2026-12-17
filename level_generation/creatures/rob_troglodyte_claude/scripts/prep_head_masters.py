#!/usr/bin/env python3
"""Per-tier head masters (L1's references_hd/head/, head/tier_b/, head/tier_c/, 2026-12-11: the base open-mouth head
repainted per tier) into requests/head_masters_<t>/ with the upload rule: alpha < 16 set to 0 and RGB zeroed under
alpha 0; alpha otherwise untouched. Also writes requests/retexture_head_<t>.json (meshy-7, original UV, PBR, 4k) on
texturing/uv_head_keep_body_upload.glb, and review/head/prep_<t>.png (the four views on grey).
Usage (project folder): prep_head_masters.py a b c"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
VIEWS = ('01_front', '02_back', '03_left', '04_right')
(HERE / 'review' / 'head').mkdir(parents=True, exist_ok=True)
for t in sys.argv[1:] or ['a', 'b', 'c']:
    src = HERE / 'references_hd' / 'head' / ('' if t == 'a' else f'tier_{t}')
    out = HERE / 'requests' / f'head_masters_{t}'
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for v in VIEWS:
        a = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).copy()
        low = a[..., 3] < 16
        a[low] = 0
        Image.fromarray(a).save(out / f'{v}.png')
        grey = np.full(a.shape[:2] + (3,), 128.0)
        al = a[..., 3:4] / 255.0
        tiles.append((a[..., :3] * al + grey * (1 - al)).astype(np.uint8))
        print(t, v, a.shape, 'cleared', int(low.sum()), 'opaque', int((a[..., 3] > 0).sum()))
    sheet = Image.fromarray(np.concatenate(tiles, 1)).resize((4 * 512, 512), Image.Resampling.LANCZOS)
    sheet.save(HERE / 'review' / 'head' / f'prep_{t}.png')
    req = {
        'model_url': '@file:texturing/uv_head_keep_body_upload.glb',
        'multiview_image_urls': [f'@file:requests/head_masters_{t}/{v}.png'
                                 for v in ('01_front', '03_left', '02_back', '04_right')],
        'ai_model': 'meshy-7',
        'enable_original_uv': True,
        'enable_pbr': True,
        'texture_resolution': '4k',
        'target_formats': ['glb'],
    }
    (HERE / 'requests' / f'retexture_head_{t}.json').write_text(json.dumps(req, indent=1) + '\n')
    print('WROTE', out, f'requests/retexture_head_{t}.json')
