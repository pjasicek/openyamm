"""Tail centreline probe: per height band, the y clusters of all vertices with |x| < 0.07 (gaps > 4 cm split
clusters); the last cluster behind the body is the tail. Args: <blend>"""
import bpy, sys
import numpy as np
SRC = sys.argv[sys.argv.index('--') + 1:][0]
bpy.ops.wm.open_mainfile(filepath=SRC)
me = bpy.data.objects['Body'].data
P = np.array([v.co[:] for v in me.vertices])
for z in np.arange(0.3, -1.3, -0.05):
    m = (np.abs(P[:, 2] - z) < 0.02) & (np.abs(P[:, 0]) < 0.07)
    y = np.sort(P[m, 1])
    if len(y) == 0: continue
    cuts = np.nonzero(np.diff(y) > 0.04)[0]
    cl = np.split(y, cuts + 1)
    print('TL z %.2f ' % z + ' | '.join('%.3f..%.3f' % (c.min(), c.max()) for c in cl))
