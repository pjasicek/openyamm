"""Visible width of the front skirt (mail with its folded lining) on the model, front and half view, at the belt (z 557) and at mid-thigh (z 473), as measured on the native bitmaps aa0 and aa1."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'paint')]
from mesh import *
from rast import view
for c, t in (('Standing', 0), ('Attack', .1)):
    m = pose(c, t); q = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]) * M
    for az in (0, -45, 45):
        i = view(q, f, (1, 1, 1), az, 0, np.array([0, 0, .5]), 1., 1000, ss=1, buffers=True)[1].reshape(1000, 1000); nm = np.where(i >= 0, name[np.maximum(i, 0)], '-')
        for z in (557, 540, 473, 450):
            r = nm[int(1000 - z / 1 - 0)]; a, b = (np.flatnonzero(np.isin(r, k)) for k in (['Scales'], ['Scales', 'Apron'])); print(c, 'az', az, 'z', z, 'mail', len(a), 'with lining', len(b), 'spread', b.max() - b.min() if len(b) else 0)
