"""spot_cap.py <out>: the cap beside its tail from both rear quarters: lit, colour only, light only"""
from stop_b import *
import numpy as np
g = cand(); r = []
for a in (135, -135):
    c = headc(g, a, 4, .24, 1., .10); s = (620, 560); r.append([label(g.shot('Standing', 0, c, s), f'{a} lit'), label(g.shot('Standing', 0, c, s, lit=(1., 0., 0.)), 'colour only')])
q = np.load(WD / 'frozen/geo_Head.npz') if 'WD' in globals() else None
sheet(r, Path(sys.argv[1]))
