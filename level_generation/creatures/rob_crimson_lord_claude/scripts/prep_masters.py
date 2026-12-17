"""Copy one tier's five masters into requests/masters_<tier>/ with alpha below 16 cleared to 0 and the RGB under alpha 0 zeroed, and write
requests/retexture_body_<tier>.json (meshy-7, original UV, PBR, 4k; front, left, back, right) on the family's upload
(rob.json "upload"). Masters folder: rob.json "tiers"[tier] unless given.

Usage (project folder): prep_masters.py <tier> [masters dir]"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
CFG = json.load(open(HERE / 'rob.json'))
TIER = sys.argv[1]
SRC = HERE / (sys.argv[2] if len(sys.argv) > 2 else CFG['tiers'][TIER])
out = HERE / 'requests' / f'masters_{TIER}'
os.makedirs(out, exist_ok=True)
for name in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = np.array(Image.open(SRC / f'{name}.png').convert('RGBA'))
    zero = im[..., 3] < 16                     # haze (orchestrator 2026-12-11): alpha < 16 -> 0, RGB zeroed under it
    im[zero] = 0
    Image.fromarray(im).save(out / f'{name}.png')
    print(name, im.shape[1], 'x', im.shape[0], 'transparent px zeroed', int(zero.sum()))
req = {
    'model_url': f"@file:{CFG['upload']}",
    'multiview_image_urls': [f'@file:requests/masters_{TIER}/{n}.png' for n in ('01_front', '03_left', '02_back', '04_right')],
    'ai_model': 'meshy-7',
    'enable_original_uv': True,
    'enable_pbr': True,
    'texture_resolution': '4k',
    'target_formats': ['glb'],
}
with open(HERE / 'requests' / f'retexture_body_{TIER}.json', 'w') as f:
    json.dump(req, f, indent=1)
print('WROTE', HERE / 'requests' / f'retexture_body_{TIER}.json')
