#!/usr/bin/env python3
"""Upload copies of the passed masters (reviewers r2/r3): alpha below 16 set to 0 (the generator's haze around the
figure; C's 00 has about 9,500 px of violet haze), then the RGB of every fully transparent pixel zeroed.
Tier A's 00 goes to texturing/st_00.png (Smart Topology); each tier's 01-04 to texturing/views_<tier>/.
Writes texturing/prep_uploads.json (source sha256, pixels cleared). Usage: prep_uploads.py"""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REF = HERE / 'references_hd'
OUT = HERE / 'texturing'
report = {}


def clean(src, dst):
    im = np.array(Image.open(src).convert('RGBA'))
    a = im[..., 3]
    haze = int(((a > 0) & (a < 16)).sum())
    a[a < 16] = 0
    clear = a == 0
    im[clear, :3] = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(im).save(dst)
    report[str(dst.relative_to(HERE))] = {'source': str(src.relative_to(HERE)),
                                          'source_sha256': hashlib.sha256(src.read_bytes()).hexdigest(),
                                          'haze_px_cleared': haze, 'opaque_px': int((a > 0).sum())}


clean(REF / '00_three_quarter.png', OUT / 'st_00.png')
for tier, d in (('a', REF), ('b', REF / 'tier_b'), ('c', REF / 'tier_c')):
    for v in ('01_front', '02_back', '03_left', '04_right'):
        clean(d / f'{v}.png', OUT / f'views_{tier}' / f'{v}.png')
(OUT / 'prep_uploads.json').write_text(json.dumps(report, indent=1))
for k, v in report.items():
    print(k, v['haze_px_cleared'], v['opaque_px'])
