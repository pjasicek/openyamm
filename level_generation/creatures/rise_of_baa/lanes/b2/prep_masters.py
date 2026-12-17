#!/usr/bin/env python3
"""Lane B2 (T->R): a tier's upload masters from the accepted set. Copies the five masters into
<project>/requests/<set>/ cleaned (T2R plan step 3: alpha >= 240 -> 255, alpha < 8 -> 0, RGB 0 under alpha 0), prints
their sha256 (the values creature_3d_progress.json records) and writes requests/retexture_<job stem>.json
(meshy-7, original UV, PBR, 4K, multiview front, left, back, right) on the given upload.
Pays nothing. Usage: prep_masters.py <project> <masters dir (relative)> <set name, e.g. masters_a>
    <request stem, e.g. body_a> <upload glb (relative), e.g. texturing/uv_rob1_body_upload.glb>"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

proj, src, setname, stem, upload = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
assert (proj / upload).is_file(), upload
out = proj / 'requests' / setname
out.mkdir(parents=True, exist_ok=True)
for name in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    path = proj / src / f'{name}.png'
    if not path.exists():
        if name == '00_three_quarter':
            continue
        raise SystemExit(f'missing {path}')
    im = np.array(Image.open(path).convert('RGBA'))
    a = im[..., 3]
    a[a >= 240] = 255
    a[a < 8] = 0
    im[a == 0, :3] = 0
    dst = out / f'{name}.png'
    Image.fromarray(im).save(dst)
    print(name, im.shape[1], 'x', im.shape[0], 'sha256', hashlib.sha256(dst.read_bytes()).hexdigest(),
          'alpha partial', int(((a > 0) & (a < 255)).sum()))
req = {
    'model_url': f'@file:{upload}',
    'multiview_image_urls': [f'@file:requests/{setname}/{n}.png' for n in ('01_front', '03_left', '02_back', '04_right')],
    'ai_model': 'meshy-7', 'enable_original_uv': True, 'enable_pbr': True, 'texture_resolution': '4k',
    'target_formats': ['glb'],
}
path = proj / 'requests' / f'retexture_{stem}.json'
path.write_text(json.dumps(req, indent=1) + '\n')
print('request', path)
