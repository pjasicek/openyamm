"""One frame from several sides next to each other: sheet.py <clip> <frame> <dirs> <out.png> [h=700] [wide=2.3] [z=1.0]"""
import sys
from posed import *
a = sys.argv[1:]; kw = dict(x.split('=') for x in a[4:]); c = np.load(P / 'work/clips.npz'); R, p, f = c[a[0] + '|R'], c[a[0] + '|p'], int(a[1]); h = int(kw.get('h', 700))
shot.save(shot.hcat([shot.small(view(R[f], p[f], d, center=(float(kw.get('x', 0)), float(kw.get('y', 0)), float(kw.get('z', 1.0))), wide=float(kw.get('wide', 2.3)), h=h * 2, ao=6)) for d in a[2].split(',')], 4), a[3])
