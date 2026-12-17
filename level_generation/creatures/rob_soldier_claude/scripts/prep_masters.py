"""Copy one tier's five masters into requests/masters_<tier>/ with the RGB of fully transparent pixels zeroed, and write
requests/retexture_body_<tier>.json (the same request as tier C's, other masters).

Usage: prep_masters.py <project dir> <tier> <masters dir>"""
import json
import os
import sys

import numpy as np
from PIL import Image

PROJ, TIER, SRC = sys.argv[1:4]
out = f'{PROJ}/requests/masters_{TIER}'
os.makedirs(out, exist_ok=True)
for name in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = np.array(Image.open(f'{SRC}/{name}.png').convert('RGBA'))
    zero = im[..., 3] == 0
    im[zero, :3] = 0
    Image.fromarray(im).save(f'{out}/{name}.png')
    print(name, im.shape[1], 'x', im.shape[0], 'transparent px zeroed', int(zero.sum()))
req = json.load(open(f'{PROJ}/requests/retexture_body_c.json'))
req['multiview_image_urls'] = [f'@file:requests/masters_{TIER}/{n}.png'
                               for n in ('01_front', '03_left', '02_back', '04_right')]
with open(f'{PROJ}/requests/retexture_body_{TIER}.json', 'w') as f:
    json.dump(req, f, indent=1)
    f.write('\n')
print('request', f'requests/retexture_body_{TIER}.json')
