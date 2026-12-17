#!/usr/bin/env python3
"""T -> R phase, lane B1: the islands l6_head_split.py fills into the head for each weight part (pieces of the part
outside its head region, other than the largest): size, height range and x range of each, to set "fill_max_tris"
in scripts/head_split.json. Prints the head selection report too.
Usage: t2r_head_islands.py <family>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_head_split as HS  # noqa: E402

family = sys.argv[1]
P = HS.project(family)
cfg = json.loads((P / 'scripts' / 'head_split.json').read_text())
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
tl = HS.dump_pieces(d)
names = [str(x) for x in d['joint_names']]
bones = [names.index(b) for b in cfg.get('bones', ['B_Head'])]
hw = np.where(np.isin(d['joints'], bones), d['weights'], 0).sum(1)
tw = hw[d['tri']].mean(1)
thr = float(cfg.get('threshold', 0.5))
adj = HS.face_adjacency(d['weld'][d['tri']])
cen = d['pos'][d['tri']].mean(1)
for p in cfg.get('weight_parts', []):
    piece = tl == p
    idx, lab = HS.components_within(adj, piece & (tw > thr))
    keep = np.zeros(len(tl), bool)
    if len(idx):
        keep[idx[lab == np.argmax(np.bincount(lab))]] = True
    idx2, lab2 = HS.components_within(adj, piece & ~keep)
    sizes = np.bincount(lab2)
    big = np.argmax(sizes)
    print('weight part', p, 'head region', int(keep.sum()), 'rest', int((piece & ~keep).sum()), 'largest rest', int(sizes[big]))
    for k in np.argsort(-sizes):
        if k == big:
            continue
        f = idx2[lab2 == k]
        c = cen[f]
        print(f'  island {int(sizes[k]):4d} tris  y {c[:, 1].min():.2f}-{c[:, 1].max():.2f}  x {c[:, 0].min():+.2f}..{c[:, 0].max():+.2f}')
head, report, _ = HS.head_selection(family, d)
print('selection', json.dumps(report))
