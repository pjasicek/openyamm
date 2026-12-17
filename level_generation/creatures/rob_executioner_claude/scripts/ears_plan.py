#!/usr/bin/env python3
"""Preview of the pointed ears (ears_lib.py) on a head dump (dump_head_ex.py): shaded rasters before / after from the
front, three-quarter and both sides, the moved vertices tinted. Args: <head dump npz> <out png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from head_raster import render
from ears_lib import pointed_ears
d = np.load(sys.argv[1]); P, T = d['P'], d['T']
N, W, rep = pointed_ears(P, T)
print('EARS', rep)
mv = np.nonzero(W > 0.02)[0]
used = np.unique(T); S = np.r_[P[used], N[used]]
rows = []
for PP, hl in ((P, None), (N, mv)):
    ims = [render(PP, T, v, hl, 420) for v in ('front', 'yaw:-40', 'left', 'right', 'back')]
    W_ = sum(i.size[0] for i in ims); H_ = max(i.size[1] for i in ims)
    r = Image.new('RGB', (W_, H_)); x = 0
    for i in ims: r.paste(i, (x, 0)); x += i.size[0]
    rows.append(r)
out = Image.new('RGB', (max(r.size[0] for r in rows), sum(r.size[1] for r in rows)))
y = 0
for r in rows: out.paste(r, (0, y)); y += r.size[1]
out.save(sys.argv[2]); print('PLAN', sys.argv[2], out.size)
