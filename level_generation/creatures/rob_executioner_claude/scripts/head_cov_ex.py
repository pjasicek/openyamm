#!/usr/bin/env python3
"""Head set coverage (HeadUV islands of the head faces, as compose_head_ex.py rasters them) -> work/ex_head_cov.png,
the coverage input of rise_of_baa/scripts/detail_ratio.py. Run from the project folder (scripts/tex.sh)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
D = np.load('work/uv_ex_uv.npz'); S = 1024
head = D['head'].copy(); HU = D['HU']
rim = np.load('work/ex_head_rim_faces.npy') if Path('work/ex_head_rim_faces.npy').exists() else np.zeros(0, int)
head[rim] = False
im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
for f in np.nonzero(head)[0]:
    d.polygon([(float(u * S), float((1 - w) * S)) for u, w in HU[f]], fill=255)
im.save('work/ex_head_cov.png')
print('HEADCOV', round(float((np.asarray(im) > 0).mean()) * 100, 1), '%')
