#!/usr/bin/env python3
"""Per single-side source face: the most directions it is seen from over all poses (and both sides for the mirrored
pairs) -> work/vis_<part>.npy (int, 0..96). Prints the share per visibility bucket."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work/vis_counts.npz')
parts = json.loads(str(np.load(HERE / 'work/vis_scene.npz')['parts']))
counts = np.stack([d[k] for k in sorted((k for k in d.files if k.startswith('counts')), key=lambda s: int(s[6:]))])
best = counts.max(0)
owner, face = d['owner'], d['face']
for src in ('horns', 'pauldron', 'bracer', 'greave', 'scythe'):
    ids = [i for i, p in enumerate(parts) if p.split('_')[0] == src]
    n = int(face[owner == ids[0]].max()) + 1
    v = np.zeros(n, int)
    for i in ids:
        sel = owner == i
        np.maximum.at(v, face[sel], best[sel])
    np.save(HERE / f'work/vis_{src}.npy', v)
    b = [(v == 0).sum(), ((v >= 1) & (v <= 3)).sum(), ((v >= 4) & (v <= 10)).sum(), (v > 10).sum()]
    print(src, n, 'hidden', b[0], '1-3', b[1], '4-10', b[2], '>10', b[3])
