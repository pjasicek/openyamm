"""Clay pictures of flesh.npz: fleshview.py <out.png> <h or low prefix ''>"""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from rast import *
d = np.load(Path(__file__).resolve().parents[2] / 'work/claude/flesh.npz'); c = []; X = [1, -1, 1]
for pre in ('h', ''):
    for n, at, size, views in (('PalmR', (0, 40, 0), 270, ((90, 0), (-90, 0), (180, 0), (0, 0), (0, 60))), ('ArmR', (-237, -35, 750), 420, ((0, 0), (-90, 0), (180, 0), (90, 0), (-45, 0))), ('LegR', (-113, 0, 340), 420, ((0, 0), (-90, 0), (180, 0), (90, 0), (-45, 0)))):
        f = d[f'{n}|{pre}f'][:, ::-1]
        for az, el in views: c.append(portrait(d[f'{n}|{pre}v'].astype(float) * X, f, np.tile([.72, .47, .36], (len(f), 1)), az, el, at, size, 420, persp=2500))
sheet([c[i] for r in range(0, 30, 15) for i in range(r, r + 15)], 10 if len(c) == 0 else 5, sys.argv[1])
