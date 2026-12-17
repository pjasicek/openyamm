"""Hem probe: per 30-degree sector around the torso axis, the lowest torso-shell (fpart 0 and z > -0.3, |x| < 0.33,
not arm/hand) vertex height, and the highest leg-shell vertex inside the torso. Args: <blend>"""
import bpy, sys
import numpy as np
SRC = sys.argv[sys.argv.index('--') + 1:][0]
bpy.ops.wm.open_mainfile(filepath=SRC)
me = bpy.data.objects['Body'].data
P = np.array([v.co[:] for v in me.vertices])
vp = np.zeros(len(P), int); me.attributes['vpart'].data.foreach_get('value', vp) if 'vpart' in me.attributes else None
print('HEMATTR', [a.name for a in me.attributes])
an = np.degrees(np.arctan2(P[:, 1] - 0.05, P[:, 0]))
tor = (vp == 1) & (np.abs(P[:, 0]) < 0.33) & (P[:, 2] < 0.4) & (P[:, 2] > -0.3)
leg = (vp == 2) & (P[:, 2] > -0.1)
for a0 in range(-180, 180, 30):
    s = (an >= a0) & (an < a0 + 30)
    t = P[tor & s]; l = P[leg & s]
    print('HEM sector %d torso zmin %.3f leg zmax %.3f n %d' % (a0, t[:, 2].min() if len(t) else 9, l[:, 2].max() if len(l) else -9, len(l)))
