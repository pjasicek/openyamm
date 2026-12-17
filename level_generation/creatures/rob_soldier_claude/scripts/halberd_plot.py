"""Halberd head drawn in its blade plane (triangles, axis up, +blade direction to the right) so the axe side can be
read. Usage: halberd_plot.py <halberd.glb> <out.png>"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from fit_spear import shaft_frame
from glb import Glb

g = Glb(sys.argv[1])
pr = g.doc['meshes'][0]['primitives'][0]
p = g.accessor(pr['attributes']['POSITION']).astype(float)
tri = g.accessor(pr['indices']).reshape(-1, 3)
H = shaft_frame(p)
t = (p - H['centre']) @ H['axis']; s = (p - H['centre']) @ H['blade']
S = 900
im = Image.new('RGB', (S, S), (255, 255, 255)); d = ImageDraw.Draw(im)
X = S / 2 + s * 1200; Y = S - 40 - (t - 0.05) * 1200
for a, b, c in tri:
    d.polygon([(X[a], Y[a]), (X[b], Y[b]), (X[c], Y[c])], outline=(0, 0, 0), fill=(200, 200, 230))
d.text((S - 150, 20), '+blade dir ->', fill=(255, 0, 0))
im.save(sys.argv[2])
