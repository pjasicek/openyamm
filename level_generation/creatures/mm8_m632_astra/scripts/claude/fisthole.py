"""See-through holes of the closed left fist: background inside the outline of the hand from 92 directions, Standing. fisthole.py [out.png]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
from scipy import ndimage
from PIL import Image
nm = N[F[:, 0]]; v = skin_pose(pose('Standing', 0)); f = F[nm == 'PalmL'][:, ::-1]; x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; o = x[N == 'PalmL'].mean(0); R = []
for el in (-60, -40, -20, 0, 20, 40, 60):
    for az in range(0, 360, 30 if abs(el) > 40 else 24):
        im, tri = view(x, f, (.62, .42, .32), az=az, el=el, at=o, size=300, res=600, ss=1, buffers=True)[:2]; h = ndimage.binary_fill_holes(tri >= 0) & (tri < 0); R.append((h.sum() * .25, az, el, im))
R.sort(key=lambda r: -r[0]); print('largest holes mm2 (azimuth, elevation):', [(round(float(r[0]), 1), r[1], r[2]) for r in R[:6]], 'directions with any hole', sum(r[0] > .5 for r in R), 'of', len(R))
if len(sys.argv) > 1: Image.fromarray((np.clip(np.hstack([r[3] for r in R[:4]]), 0, 1) * 255).astype('u1')).save(sys.argv[1])
