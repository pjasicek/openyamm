"""T2R face graft: clay renders of the monk's head-set geometry (hood + face plate + grafted face, bind pose) for lane
M1's A and C head masters, into references_hd/head_renders/ (1254 x 1254 RGBA, transparent background,
orthographic, smooth-shaded clay, 2x supersampled):
  01_front, 02_back, 03_left (faces IMAGE LEFT), 04_right (faces IMAGE RIGHT), 00_three_quarter (front turned to
  image left, as the body masters), all at one scale and centre (the head set's box);
  interior_front, interior_three_quarter, interior_profile: the hood opening close up (the face filling the frame);
  cutaway_front, cutaway_three_quarter, cutaway_profile: the same close-up cameras with the hood left out (the face and
  plate alone, for the paint of the cheeks the hood hides).
Hood and plate mid grey, face light grey. views.json records each camera (yaw, pitch, centre, span in metres).
Usage: face_renders.py <source glb> <out dir> [size 1254]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import softrender as sr  # noqa: E402
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
src, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
size = int(sys.argv[3]) if len(sys.argv) > 3 else 1254
out_dir.mkdir(parents=True, exist_ok=True)
g = Glb(src)
pr = g.doc['meshes'][0]['primitives'][0]
V = g.accessor(pr['attributes']['POSITION']).astype(float)
T = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
pl = np.load(HERE / 'work' / 'face_piece_labels.npy')
n0 = len(pl)
hood_T, plate_T, face_T = T[:n0][pl == 7], T[:n0][pl == 8], T[n0:]
HOOD, FACE = (0.50, 0.50, 0.52), (0.80, 0.79, 0.77)
allv = V[np.unique(np.concatenate([hood_T, plate_T, face_T]))]
c_all = (allv.min(0) + allv.max(0)) / 2
span_all = float(max(allv.max(0) - allv.min(0))) * 1.25
fv = V[np.unique(face_T)]
c_face = (fv.min(0) + fv.max(0)) / 2
c_face[2] = c_face[2] + 0.02
span_face = 0.24
views = {
    '00_three_quarter': (35, 0, c_all, span_all, True), '01_front': (0, 0, c_all, span_all, True),
    '02_back': (180, 0, c_all, span_all, True), '03_left': (90, 0, c_all, span_all, True),
    '04_right': (-90, 0, c_all, span_all, True),
    'interior_front': (0, -8, c_face, span_face, True), 'interior_three_quarter': (35, -8, c_face, span_face, True),
    'interior_profile': (90, -8, c_face, span_face, True),
    'cutaway_front': (0, -8, c_face, span_face, False), 'cutaway_three_quarter': (35, -8, c_face, span_face, False),
    'cutaway_profile': (90, -8, c_face, span_face, False)}
rec = {}
ss = 2
for name, (yaw, pitch, c, span, with_hood) in views.items():
    S = size * ss
    img = np.zeros((S, S, 3))
    zb = np.full((S, S), -np.inf)
    kw = dict(pitch=pitch, smooth=True, out=img, zbuf=zb, light=(0.3, 0.45, 0.85), ambient=0.30)
    if with_hood:
        sr.render(V, hood_T, yaw, c, span, S, colour=HOOD, **kw)
    sr.render(V, plate_T, yaw, c, span, S, colour=HOOD, **kw)
    sr.render(V, face_T, yaw, c, span, S, colour=FACE, **kw)
    alpha = np.isfinite(zb).astype(float)
    rgba = np.dstack([img, alpha])
    rgba = rgba.reshape(size, ss, size, ss, 4).mean((1, 3))
    rgb = rgba[..., :3] / np.maximum(rgba[..., 3:], 1e-6)
    out = np.dstack([sr.to_u8(rgb), (rgba[..., 3] * 255).round().astype(np.uint8)])
    Image.fromarray(out, 'RGBA').save(out_dir / f'{name}.png')
    rec[name] = {'yaw_deg': yaw, 'pitch_deg': pitch, 'centre_m': np.round(c, 4).tolist(), 'span_m': round(span, 4),
                 'hood': with_hood, 'size_px': size}
    print('wrote', out_dir / f'{name}.png', flush=True)
(out_dir / 'views.json').write_text(json.dumps({
    'source': str(src.relative_to(HERE.parents[2])), 'camera': 'orthographic; model +z forward, +y up; yaw turns '
    'the model so its front faces image left for positive yaw; pitch < 0 looks up from below',
    'colours': {'hood_and_plate': HOOD, 'face': FACE}, 'views': rec}, indent=1))
