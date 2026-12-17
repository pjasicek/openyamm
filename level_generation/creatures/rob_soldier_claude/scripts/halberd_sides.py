"""Which side of the halberd's blade plane is the axe (the chop's leading side)? Prints per side of the blade
direction: radial reach and axial span of the head points. Usage: halberd_sides.py <halberd.glb>"""
import sys

import numpy as np

from fit_spear import mesh_points, shaft_frame
from glb import Glb

p = mesh_points(Glb(sys.argv[1]))
H = shaft_frame(p)
t = (p - H['centre']) @ H['axis']
side = (p - H['centre']) @ H['blade']
for s in (1, -1):
    sel = s * side > 0.03
    print('blade dir' if s > 0 else '-blade dir', np.round(s * H['blade'], 3), 'reach', round(float((s * side[sel]).max()), 3),
          'axial span', round(float(t[sel].min()), 3), round(float(t[sel].max()), 3), 'points', int(sel.sum()))
print('axis', np.round(H['axis'], 3), 'butt', round(H['butt'], 3), 'head', round(H['head'], 3), 'centre', np.round(H['centre'], 3),
      'shaft r', round(H['shaft_radius'], 4))
