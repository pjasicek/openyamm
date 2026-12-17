#!/usr/bin/env python3
"""Cameras of the base masters (coordinator 2026-12-11, step 1 of the cloak removal). The base masters
(mm6_thf_rebuild_claude/references_hd/, 1024 x 1536 RGBA; L1's A/B/C masters are edits of them on the same canvas,
outline-fitted to them) are Codex images the base mesh was generated from: no camera was ever recorded. So each view's
orthographic camera is fitted here: the bind-pose LOD0 colour mesh (body and head set, built-in daggers dropped, the
cloak kept) is rasterised as a silhouette for a view at azimuth phi (camera position direction
(sin phi, 0, cos phi) in glTF axes; the model faces +z, so phi 0 is the front and the figure's right hand is on the
image left), then one uniform scale and offset (rise_of_baa/scripts/outline_fit.py fit_transform: the L1 gate's own
fit) puts it on the base master's alpha; the scale and offset become the camera's pixel size and centre.
Default (canonical, the deliverable): 01_front 0, 02_back 180, 03_left +90 (camera on the figure's left, +x),
04_right -90, all level; 00_three_quarter's azimuth searched (-60..60, 5 deg then 1 deg), level.
--free (diagnostic): every view's azimuth searched (01 -20..20, 02 160..200, 03 60..120, 04 -120..-60), then the
elevation (-6 to 10 deg, camera above the figure when positive; position direction (cos el sin phi, sin el,
cos el cos phi)).
Writes work/nocloak/cameras.json (--free: cameras_free.json): per view phi, elevation, centre (glTF, m), pixel size
(m), IoU of the fitted silhouette.
Usage (project folder): nocloak_fit.py <glb> [base masters dir] [--free]"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
from glb import Glb  # noqa: E402
import outline_fit as OF  # noqa: E402
import nocloak_cam as C  # noqa: E402

W, H = 1024, 1536
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
g = Glb(ARGS[0])
MD = Path(ARGS[1]) if len(ARGS) > 1 else HERE.parent / 'mm6_thf_rebuild_claude' / 'references_hd'
tris = []
for pr in g.doc['meshes'][0]['primitives']:
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    tris.append(P[g.accessor(pr['indices']).reshape(-1, 3)])
TRI = np.concatenate(tris)


def raster(phi, centre, pix, el=0.0):
    return C.raster(TRI, phi, centre, pix, el, (W, H))


def initial(phi):
    pts = TRI.reshape(-1, 3)
    lo, hi = pts.min(0), pts.max(0)
    centre = (lo + hi) / 2
    pix = (hi[1] - lo[1]) * 1.15 / H
    return centre, pix


def fit(phi, master, el=0.0):
    centre, pix = initial(phi)
    m = raster(phi, centre, pix, el)
    s, dx, dy = OF.fit_transform(m, master)
    _, _, r, up = C.frame(phi, el)
    pix2 = pix / s
    # image point x' = s*x + dx: the canvas centre of the fitted image shows the mesh point at image x = (W/2 - dx) / s
    du = ((W / 2 - dx) / s - W / 2) * pix
    dv = -((H / 2 - dy) / s - H / 2) * pix
    c2 = centre + du * r + dv * up
    m2 = raster(phi, c2, pix2, el)
    return OF.iou(m2, master), c2, pix2


# canonical (default): the four multiview masters at their true directions (front 0, back 180, the figure's left +90,
# its right -90) and level, as Meshy's multiview retexture reads them; only the scale and offset are fitted. --free
# also searches the azimuth and elevation per view (a diagnostic: how far the Codex masters are from true views).
FREE = '--free' in sys.argv
RANGES = {'01_front': (-20, 20), '02_back': (160, 200), '03_left': (60, 120), '04_right': (-120, -60)}
FIXED = {'01_front': 0, '02_back': 180, '03_left': 90, '04_right': -90}
cams = {}
for view in ('01_front', '02_back', '03_left', '04_right', '00_three_quarter'):
    master = OF.mask(MD / f'{view}.png')
    if view == '00_three_quarter' or FREE:
        lo, hi = RANGES.get(view, (-60, 60))
        best = max((fit(p, master) + (p, 0) for p in range(lo, hi + 1, 5)), key=lambda x: x[0])
        best = max([best] + [fit(p, master) + (p, 0) for p in range(best[3] - 2, best[3] + 3) if p != best[3]],
                   key=lambda x: x[0])
    else:
        best = fit(FIXED[view], master) + (FIXED[view], 0)
    if FREE:
        best = max([best] + [fit(best[3], master, el) + (best[3], el) for el in (-6, -3, 3, 6, 10)],
                   key=lambda x: x[0])
    iou, c, pix, phi, el = best
    cams[view] = {'phi': phi, 'elevation': el, 'centre': np.round(c, 6).tolist(), 'pixel_m': round(float(pix), 8),
                  'iou_uncut': round(iou, 4), 'canvas': [W, H]}
    print(view, cams[view])
out = HERE / 'work' / 'nocloak' / ('cameras_free.json' if FREE else 'cameras.json')
json.dump({'source': f'fitted to {MD}' + (' (free azimuth and elevation)' if FREE else ' (canonical directions)'),
           'masters_dir': str(MD), 'views': cams}, open(out, 'w'), indent=1)
print('WROTE', out)
