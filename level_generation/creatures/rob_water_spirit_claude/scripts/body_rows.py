"""Front-view row extents of the posed LOD0 (glTF x per 2 cm slice of height), to read the crown, the shoulder width
and the waist on the model as on Maestro's frames (maestro_rows.py). Only vertices within 0.35 m of the body axis in
z (the tail lies behind). Usage: body_rows.py <glb> <clip> <t> <y0> <y1>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
clip, t, y0, y1 = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
V = body.posed(clip, t)[0]
head = V[V[:, 1] > 1.3]
zc = float(np.median(head[:, 2]))
print('top', round(float(V[:, 1].max()), 3), 'z centre', round(zc, 3))
for y in np.arange(y1, y0, -0.02):
    s = V[(V[:, 1] >= y - 0.01) & (V[:, 1] < y + 0.01) & (np.abs(V[:, 2] - zc) < 0.35)]
    if len(s):
        xs = np.sort(s[:, 0])
        gaps = np.nonzero(np.diff(xs) > 0.07)[0]
        runs = np.split(xs, gaps + 1)
        print(f'{y:.2f}', ' '.join(f'{r[0]:+.3f}..{r[-1]:+.3f}' for r in runs))
