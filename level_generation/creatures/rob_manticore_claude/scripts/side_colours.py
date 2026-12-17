"""Which wing is which in a pose: renders a clip frame (LOD0) from the front, the side and above with the body grey,
the left wing (+X in bind space) red and the right wing blue, painter-sorted flat triangles, the floor as a line.
Usage: side_colours.py <glb> <clip> <t> <out png> [overrides json: candidates as tune_wings.py, the first one used]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import extra_clip_gates as ecg  # noqa: E402
import wing_motion as wm  # noqa: E402

body = ecg.Body(sys.argv[1])
clip, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
m = body.model
gd = m.glb.json
nb = len(m.primitives[0]['positions'])
nw = len(m.primitives[1]['positions'])
T = body.tris
names = body.names
local = m.sample(clip, t)
if len(sys.argv) > 5:
    cand = next(iter(json.load(open(sys.argv[5])).values()))
    for k, v in cand.items():
        setattr(wm, k, [tuple(x) for x in v] if k in ('ATTACK', 'DEATH') else v)
    times = np.array(m.clip_times(clip))
    idx = int(np.argmin(np.abs(times - t)))
    keys = wm.clip_keys(clip, times, gd, None, wm.rest_world(gd))
    for s in 'LR':
        for k in (1, 2, 3):
            node = names.index(f'Wing_{s}_{k}')
            trs = local.setdefault(node, [p.copy() for p in m.rest[node]])
            trs[1] = keys[f'Wing_{s}_{k}'][idx]
V = np.concatenate([p for p, _ in m.skinned_positions(m.world(local))])
bx = m.primitives[1]['positions'][:, 0]
col = np.zeros((len(V), 3), int) + 170
col[nb:nb + nw][bx >= 0] = (220, 40, 40)
col[nb:nb + nw][bx < 0] = (40, 80, 230)
VIEWS = [('front', ecg.view_matrix(0.0, 0.0)), ('side', ecg.view_matrix(np.pi / 2, 0.0)),
         ('above', np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float))]
cell = 420
img = Image.new('RGB', (cell * 3, cell), (250, 250, 250))
for c, (vn, R) in enumerate(VIEWS):
    P = V @ R.T
    lo, hi = P.min(0), P.max(0)
    sc = (cell - 40) / max(hi[0] - lo[0], hi[1] - lo[1])
    xy = np.stack([(P[:, 0] - (lo[0] + hi[0]) / 2) * sc + cell / 2 + c * cell, cell - 20 - (P[:, 1] - lo[1]) * sc], 1)
    d = ImageDraw.Draw(img)
    order = np.argsort(P[T].mean(1)[:, 2])
    nrm = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    shade = 0.55 + 0.45 * np.abs(nrm[:, 2]) / np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)
    for i in order:
        cc = tuple(int(x) for x in col[T[i, 0]] * shade[i])
        d.polygon([tuple(xy[k]) for k in T[i]], fill=cc)
    if vn != 'above':
        fy = cell - 20 - (0 - lo[1]) * sc
        d.line([(c * cell, fy), ((c + 1) * cell, fy)], fill=(200, 80, 40), width=2)
    d.text((c * cell + 6, 6), f'{clip} {t:.2f}s {vn}', fill=(0, 0, 0))
img.save(out)
