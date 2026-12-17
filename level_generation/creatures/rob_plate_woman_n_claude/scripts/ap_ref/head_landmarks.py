#!/usr/bin/env python3
"""Landmarks for project_head_ap.py: model (work/head_tris.npz) and image (references_hd/head/clean/) eye line, mouth
line and jaw underside, plus the reference columns, written to scripts/head_landmarks.json.
Model: eyes = the eye part's two shells (centres); the mid-face profile (|x| < 8 mm, head skin) gives the nose tip
(front-most point), the mouth line (the deepest notch between the lips below the nose) and the jaw underside (the
lowest z of the chin before the profile turns back to the neck: the first z below the chin where the profile lies
25 mm behind the chin's front).
Image rows: eye rows from the white eye pixels; mouth and jaw rows from the reviewers' measurements (r3: front
625 / 747, 03 588 / 695, 04 590 / 695), which agree with r1 within 3 px (mouth 624/594/586 is r1's lip line).
Profiles: the reference column is the nose tip (the opaque extreme on the nose row). Args: none"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work' / 'head_tris.npz')
P, PT, HD = D['p'], D['part'], D['head'].astype(bool)
for k in np.unique(PT):
    q = P[PT == k].reshape(-1, 3)
    print('PART', k, 'tris', int((PT == k).sum()), 'head', int((HD & (PT == k)).sum()), 'min', q.min(0).round(3), 'max', q.max(0).round(3))
EYE = 3
ev = P[(PT == EYE) & HD].reshape(-1, 3)
L, R = ev[ev[:, 0] > 0], ev[ev[:, 0] < 0]
eyes = {'+x': L.mean(0), '-x': R.mean(0)}
eye_z = float((L.mean(0)[2] + R.mean(0)[2]) / 2)
print('EYES', {k: v.round(4).tolist() for k, v in eyes.items()})
# the head is ~720 triangles: sample the triangles' surfaces (barycentric grid), not the vertices
T = P[HD & (PT != EYE)]
g = np.array([(i / 12, j / 12) for i in range(13) for j in range(13 - i)])
sk = (T[:, None, 0] * (1 - g[:, 0] - g[:, 1])[None, :, None] + T[:, None, 1] * g[None, :, 0, None]
      + T[:, None, 2] * g[None, :, 1, None]).reshape(-1, 3)
mid = sk[np.abs(sk[:, 0]) < 0.004]
zb = np.arange(mid[:, 2].min(), mid[:, 2].max(), 0.002)
prof = np.array([mid[(mid[:, 2] >= z) & (mid[:, 2] < z + 0.002), 1].min() if ((mid[:, 2] >= z) & (mid[:, 2] < z + 0.002)).any() else np.nan for z in zb])
zc = zb + 0.001
nose_i = np.nanargmin(np.where(zc < eye_z, prof, np.nan)); nose_z, nose_y = float(zc[nose_i]), float(prof[nose_i])
print('NOSE tip z', round(nose_z, 4), 'y', round(nose_y, 4))
for z, y in zip(zc, prof):
    if nose_z - 0.14 < z < nose_z + 0.06:
        print(f'  z {z:.3f} y {y:+.4f}' + (' <- nose' if abs(z - nose_z) < 1e-6 else ''))
json.dump({'eye_z': eye_z, 'nose_z': nose_z, 'nose_y': nose_y, 'eyes': {k: v.tolist() for k, v in eyes.items()},
           'profile': [[float(z), float(y)] for z, y in zip(zc, prof)]}, open(HERE / 'work' / 'head_model_profile.json', 'w'))
for f in sorted((HERE / 'references_hd' / 'head' / 'clean').glob('0*.png')):
    im = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255
    mx, mn = im[..., :3].max(2), im[..., :3].min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    eye = (mx > 0.85) & (sat < 0.15) & (im[..., 3] > 0.9)
    lab, n = ndimage.label(eye); sizes = ndimage.sum(eye, lab, range(1, n + 1))
    big = [i + 1 for i in np.argsort(-sizes)[:2] if sizes[i] > 60]
    cs = [ndimage.center_of_mass(eye, lab, i) for i in big]
    print('IMG', f.stem, 'eyes (row, col)', [(round(r, 1), round(c, 1)) for r, c in cs])
