"""Face colour classes per height band of the base LOD0 (no Blender): base colour sampled at each face's UV centroid,
classed as green (kilt), gold, leather (dark brown), steel (grey), skin, wing (white). glTF coordinates (Y up, +Z
front). Usage: probe_slices.py <regions npz> <lo> <hi> <step>"""
import sys
import io
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

d = np.load(sys.argv[1])
lo, hi, step = map(float, sys.argv[2:5])
P, UV, idx = d['P'], d['UV'], d['idx']
g = Glb(sys.argv[5]) if len(sys.argv) > 5 else None
col_v = d['col'][:, :3]
c = col_v[idx].mean(1)
cen = P[idx].mean(1)
r, gg, b = c[:, 0], c[:, 1], c[:, 2]
mx = c.max(1)
mn = c.min(1)
sat = (mx - mn) / np.maximum(mx, 1e-6)
cls = np.full(len(c), 'other', dtype=object)
cls[(gg > r) & (gg > b) & (sat > 0.2)] = 'green'
cls[(r > 0.5) & (gg > 0.4) & (b < 0.3) & (sat > 0.45)] = 'gold'
cls[(mx < 0.35) & (r >= b) & (sat > 0.25)] = 'leather'
cls[(sat < 0.18) & (mx < 0.6)] = 'steel'
cls[(sat < 0.15) & (mx >= 0.6)] = 'white'
cls[(r > gg) & (gg > b) & (sat > 0.25) & (sat <= 0.6) & (mx > 0.35)] = 'skin'
names = ['green', 'gold', 'leather', 'steel', 'white', 'skin', 'other']
body = np.abs(cen[:, 0]) < 0.42
for y in np.arange(lo, hi, step):
    s = body & (cen[:, 1] >= y) & (cen[:, 1] < y + step)
    cnt = {n: int((cls[s] == n).sum()) for n in names}
    ext = ''
    if s.any():
        ext = f'x {cen[s,0].min():+.3f}..{cen[s,0].max():+.3f} z {cen[s,2].min():+.3f}..{cen[s,2].max():+.3f}'
    print(f'y {y:.3f} ' + ' '.join(f'{n[:4]} {cnt[n]:3d}' for n in names) + ' ' + ext)
np.save(sys.argv[1].replace('.npz', '_faceclass.npy'), cls.astype(str))
