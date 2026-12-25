"""Pictures of the head at the corners of the look limits: lookpics.py <out.png> <clip:frame:yaw:pitch:dir ...>"""
import sys
from headhits import *
c = dict(np.load(P / 'work/clips.npz')); L = []
for a in sys.argv[2:]:
    n, f, y, q, d = a.split(':'); f = int(f); R, p = turned(c[n + '|R'][f], c[n + '|p'][f], *np.radians([float(y), float(q)])); h = p[ix['B_Neck']]; L.append(shot.small(view(R, p, d, center=(-h[0], h[1], h[2] + .06), wide=.62, h=1300)))
shot.save(shot.hcat(L), sys.argv[1])
