#!/usr/bin/env python3
"""Spear prop paint to Maestro's (2026-12-11): the Xeen orc spear's strip texture (1024 x 64: butt cap, yellow-ochre
shaft, brown leather grip, shaft, socket, blade) reads as a pale yellow pole beside the troglodyte; Maestro's xm1214-16
spear has a dark brown shaft with a red binding under the blade. The ochre wood texels (hue 25-60, saturation > 0.35)
are recoloured to a dark brown keeping their grain (luminance ratio to the wood's median), and a red binding band is
painted on the shaft just below the blade's socket. Grip leather, metal and blade stay as painted. In place on the
prop GLB (every LOD shares the one image).
Usage (project folder): spear_paint.py <spear glb>"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

BROWN = np.array([62, 40, 26], np.float64)      # Maestro's shaft, sRGB
RED = np.array([150, 28, 22], np.float64)       # Maestro's binding, sRGB
BAND = (0.745, 0.80)                            # binding band, fraction of the strip width (socket starts at 0.815)

path = sys.argv[1]
g = Glb(path)
img = g.image(0).convert('RGB')
a = np.asarray(img, np.float64)
hsv = np.asarray(img.convert('HSV'), np.float64)
H, S = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255
wood = (H >= 25) & (H <= 60) & (S > 0.35)
lum = a @ [0.2126, 0.7152, 0.0722]
ratio = np.clip(lum / max(np.median(lum[wood]), 1), 0.5, 1.5)[..., None]
out = a.copy()
out[wood] = (BROWN * ratio)[wood]
w = a.shape[1]
x = np.arange(w) / w
band = wood & ((x >= BAND[0]) & (x <= BAND[1]))[None, :]
out[band] = (RED * ratio)[band]
buf = io.BytesIO()
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(buf, 'PNG')
g.set_image(0, buf.getvalue(), name=g.doc['images'][0].get('name'))
g.save(path)
print(f'SPEAR PAINT {path}: wood texels {int(wood.sum())}, binding {int(band.sum())}')
