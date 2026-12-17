"""Style references for the helmet and boot retextures: the part masters' three-quarter views (raw/preplace, 1024x1536
RGBA, the part small in a body-sized canvas) cropped to the alpha box + 12 % margin, on white, scaled to 1024 long side.
Writes requests/masters/part_helmet.png, part_boot.png and requests/retexture_{helmet,boot}_c_v1.json.
Usage: python3 prep_part_refs.py <layout name>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

C = Path(__file__).resolve().parents[1]
REF = C.parent / 'references_hd'
name = sys.argv[1]
for part in ('helmet', 'boot'):
    im = Image.open(REF / f'part_{part}' / 'raw' / 'preplace' / '00_three_quarter.png').convert('RGBA')
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > 16)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    m = int(0.12 * max(x1 - x0, y1 - y0))
    box = (max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, im.width), min(y1 + m, im.height))
    crop = im.crop(box)
    bg = Image.new('RGBA', crop.size, (255, 255, 255, 255))
    bg.alpha_composite(crop)
    s = 1024 / max(bg.size)
    out = bg.convert('RGB').resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    out.save(C / 'requests' / 'masters' / f'part_{part}.png')
    req = {'model_url': f'@file:tier_c/texturing/{name}_{part}_upload.glb', 'ai_model': 'meshy-7',
           'enable_original_uv': True, 'enable_pbr': True, 'texture_resolution': '4k', 'target_formats': ['glb'],
           'image_style_url': f'@file:tier_c/requests/masters/part_{part}.png'}
    json.dump(req, open(C / 'requests' / f'retexture_{part}_c_v1.json', 'w'), indent=1)
    print(part, box, out.size)
