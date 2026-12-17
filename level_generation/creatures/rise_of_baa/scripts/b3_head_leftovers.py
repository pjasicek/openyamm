#!/usr/bin/env python3
"""Lane B3: LOD0 pieces with head-bone weight that the head split leaves on the body (l6_head_split.head_selection):
piece id, triangles, how many of them are head-weighted (> 0.5), y range. Usage: b3_head_leftovers.py <family>"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('l6hs', S / 'l6_head_split.py')
hs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hs)
fam = sys.argv[1]
P = hs.project(fam)
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
head, report, cfg = hs.head_selection(fam, d)
tl = hs.dump_pieces(d)
names = [str(x) for x in d['joint_names']]
bones = [names.index(b) for b in cfg.get('bones', ['B_Head'])]
hw = np.where(np.isin(d['joints'], bones), d['weights'], 0).sum(1)
tw = hw[d['tri']].mean(1)
y = d['pos'][d['tri']][:, :, 1].mean(1)
out = []
for p in np.unique(tl[(tw > 0.5) & ~head]):
    sel = tl == p
    out.append({'piece': int(p), 'tris': int(sel.sum()), 'head_weighted_left': int((sel & (tw > 0.5) & ~head).sum()),
                'y': [round(float(y[sel].min()), 3), round(float(y[sel].max()), 3)]})
print(json.dumps(out, indent=1))
