"""Lane B2: bind-pose centre and extent of the LOD0 vertices weighted mostly to bones whose names contain any of the
given substrings (the close-up camera targets: roc wings and tail, hydra heads). Prints x y z and the largest extent.
Usage: part_centres.py <family> <name=sub+sub> [...]"""
import sys
from pathlib import Path

import numpy as np

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family = sys.argv[1]
d = np.load(CREATURES / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
names = [str(n) for n in d['joint_names']]
dom = d['joints'][np.arange(len(d['joints'])), np.argmax(d['weights'], 1)]
for spec in sys.argv[2:]:
    name, subs = spec.split('=', 1)
    ok = np.array([any(s in n for s in subs.split('+')) for n in names])
    pts = d['pos'][ok[dom]]
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2
    print(f'{name}: centre {c[0]:.3f} {c[1]:.3f} {c[2]:.3f} extent {float((hi - lo).max()):.3f} verts {len(pts)}')
