#!/usr/bin/env python3
"""Hair-part faces that are really forehead and temples (Meshy split the hair shell low over the brow and painted it
skin: body-paint hue 16-22 deg against the hair's 30-40): front of the head (y < 0.065, |x| < 0.07, z 0.90-1.04) and facing
the front (see below). Their polygon indices go to work/forehead_faces.json for
head_uv_ap.py, so the head set covers the whole visible forehead (the hard brow-line edge of the first projection).
Reads work/head_tris.npz (one triangle per polygon: the mesh is triangulated). Args: none"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work' / 'head_tris.npz')
P, BU, PT = D['p'], D['bu'], D['part']
body = np.asarray(Image.open(HERE / 'textures' / 'ap_basecolor.png').convert('RGB')).astype(float) / 255
c = P.mean(1); u = BU.mean(1); h, w = body.shape[:2]
col = body[np.clip(((1 - u[:, 1]) * h).astype(int), 0, h - 1), np.clip((u[:, 0] * w).astype(int), 0, w - 1)]
mx, mn = col.max(1), col.min(1); sat = (mx - mn) / np.maximum(mx, 1e-6)
hue = np.degrees(np.arctan2(np.sqrt(3) * (col[:, 1] - col[:, 2]), 2 * col[:, 0] - col[:, 1] - col[:, 2])) % 360
fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
# second pass: every front-facing hair-shell face round the face, whatever its paint (the skin-hued selection left
# flat tan wedges at the temples); the front master decides skin or hair there
m = (PT == 2) & (c[:, 1] < 0.075) & (np.abs(c[:, 0]) < 0.095) & (c[:, 2] > 0.9) & (c[:, 2] < 1.07) & (fn[:, 1] < -0.3)
# third pass (2026-12-11): the crown in front of the ears, front- or top-facing. Meshy painted the parting there dark
# brown (body-paint luminance 0.2-0.3 against the hair's 0.42), which showed as a dark star above the head set; in the
# head set the front master's parted strands paint it (coordinator: paint the parting to the surrounding hair)
m |= (PT == 2) & (c[:, 1] < 0.14) & (np.abs(c[:, 0]) < 0.1) & (c[:, 2] > 0.98) & (fn[:, 1] < 0.1)
json.dump(np.nonzero(m)[0].tolist(), open(HERE / 'work' / 'forehead_faces.json', 'w'))
print('FOREHEAD faces', int(m.sum()))
