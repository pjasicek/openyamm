"""Meshy retexture requests (4K, original UVs, PBR) for each tier's body+parts upload, with the tier's prepared views
(texturing/views_<t>/, prep_masters.py). Usage: write_requests.py <rev>"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
rev = sys.argv[1]
(HERE / 'meshy').mkdir(exist_ok=True)
for t in 'abc':
    req = {
        'model_url': f'@file:texturing/body_upload_{rev}_{t}.glb',
        'ai_model': 'meshy-7',
        'enable_original_uv': True,
        'enable_pbr': True,
        'texture_resolution': '4k',
        'target_formats': ['glb'],
        'multiview_image_urls': [f'@file:texturing/views_{t}/{v}.png'
                                 for v in ('01_front', '03_left', '02_back', '04_right')],
    }
    p = HERE / 'meshy' / f'req_body_{t}_{rev}.json'
    p.write_text(json.dumps(req, indent=1) + '\n')
    print('REQUEST', p)
