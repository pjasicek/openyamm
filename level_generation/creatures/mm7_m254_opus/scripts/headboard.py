"""Head and shoulders from 1 m, detailed and game mesh, in clay: headboard.py out.png [game|detail|both]"""
import sys
from posed import *
from nb import load, tris
mode = sys.argv[2] if len(sys.argv) > 2 else 'both'; VS = ('front', 'q', 'left', 'right', 'back', 'qb', 'top'); kw = dict(center=(0, -.03, 1.50), wide=.62, h=1000, ao=8); rows = []
if mode != 'game':
    ms = []
    for n in PARTS: p = load(n); ms.append((p.v, p.f, p.m))
    rows.append(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], **kw)) for d in VS]))
if mode != 'detail': v = pose('rest'); rows.append(shot.hcat([shot.small(shot.view([(v, FC, MATS)], shot.DIR[d], **kw)) for d in VS]))
im = [np.asarray(r) for r in rows]; w = min(r.shape[1] for r in im); shot.save(np.vstack([r[:, :w] for r in im]), sys.argv[1])
