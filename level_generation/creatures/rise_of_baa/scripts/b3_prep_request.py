#!/usr/bin/env python3
"""Lane B3 (T2R): a paint's upload masters and Meshy request, without submitting anything.
- Copies the four retexture views (01_front, 03_left, 02_back, 04_right; the 00 three-quarter too, for the record)
  from <masters dir> into <project>/requests/<name>/, cleaned: alpha >= 240 -> 255, alpha < 8 -> 0, RGB 0 where
  alpha is 0 (T2R plan, build step 3).
- Writes <project>/requests/<name>.json: meshy-7, enable_original_uv, enable_pbr, 4k, glb, model_url = the locked
  layout's upload GLB, multiview_image_urls front, left, back, right.
- Records in creature_3d_progress.json under "t2r_uploads"/<name>: the source masters' sha256 (must equal the
  accepted set's), the cleaned copies' sha256 (what is uploaded), the upload GLB's sha256 and the request path.

Usage: b3_prep_request.py <family> <name, e.g. retexture_body_a> <masters dir rel. to project> <upload glb rel.>"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
fam, name, masters_rel, upload_rel = sys.argv[1:5]
P = CREATURES / f'rob_{fam}_claude'
src_dir = P / masters_rel
upload = P / upload_rel
assert upload.is_file(), upload
out_dir = P / 'requests' / name
out_dir.mkdir(parents=True, exist_ok=True)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


views = ['00_three_quarter', '01_front', '03_left', '02_back', '04_right']
record = {'masters_source': {}, 'uploaded': {}, 'clean': 'alpha >= 240 -> 255, < 8 -> 0, RGB 0 under alpha 0'}
for v in views:
    src = src_dir / f'{v}.png'
    if v == '00_three_quarter' and not src.exists():      # head turnarounds have no three-quarter view
        continue
    im =np.array(Image.open(src).convert('RGBA'))
    a = im[..., 3]
    a[a >= 240] = 255
    a[a < 8] = 0
    im[a == 0, :3] = 0
    dst = out_dir / f'{v}.png'
    Image.fromarray(im, 'RGBA').save(dst)
    record['masters_source'][str(src.relative_to(P))] = sha(src)
    record['uploaded'][str(dst.relative_to(P))] = sha(dst)
    print(v, 'source', sha(src)[:8], 'uploaded', sha(dst)[:8], 'alpha 0/255/partial',
          f'{(a == 0).mean():.3f}/{(a == 255).mean():.3f}/{((a > 0) & (a < 255)).mean():.4f}')
request = {
    'model_url': f'@file:{upload_rel}',
    'multiview_image_urls': [f'@file:requests/{name}/{v}.png' for v in ('01_front', '03_left', '02_back', '04_right')],
    'ai_model': 'meshy-7',
    'enable_original_uv': True,
    'enable_pbr': True,
    'texture_resolution': '4k',
    'target_formats': ['glb'],
}
req_path = P / 'requests' / f'{name}.json'
req_path.write_text(json.dumps(request, indent=1) + '\n')
record.update(request=str(req_path.relative_to(P)), upload_glb=upload_rel, upload_glb_sha256=sha(upload),
              submitted=False)
prog_path = P / 'creature_3d_progress.json'
prog = json.loads(prog_path.read_text())
prog.setdefault('t2r_uploads', {})[name] = record
tmp = prog_path.with_suffix('.json.tmp')
tmp.write_text(json.dumps(prog, indent=1) + '\n')
tmp.chmod(prog_path.stat().st_mode & 0o777)
tmp.replace(prog_path)
print('WROTE', req_path, 'upload', upload_rel, sha(upload)[:8])
