"""The sets that are painted over: name -> dict(show parts or families, own = parts whose texels are taken from it, uv set, centre, size, views {name: outward direction}). For repaint_views.py and project.py.
A picture of the bare figure is never made: `body` shows her in armour, belt and scale pieces, and only skin is taken from it. The right boot takes the left one's paint, mirrored (compose.py)."""
import numpy as np
from uvsets import P
def hand(s):
    g = np.load(P / 'work/rig.npz'); R = g['R'][[str(x) for x in g['names']].index(f'B_{s}_Hand')]; k = 1 if s == 'L' else -1; N, T = R[:, 2], -k * R[:, 1]; return dict(back=(-N).tolist(), palm=N.tolist(), thumb=T.tolist(), little=(-T).tolist())
ROUND = dict(front=[0, -1, 0], left=[1, 0, 0], back=[0, 1, 0], right=[-1, 0, 0]); DRESS = ['Cuirass', 'Cuirass.lining', 'Stud', 'StrapF', 'StrapB', 'Belt', 'Buckle', 'FlapF', 'FlapB']
SETS = dict(face=dict(show=['Head', 'Eye'], uv='Head', centre=(0, -.045, 1.535), size=.29, views=dict(front=[0, -1, 0], left=[.94, -.34, 0], right=[-.94, -.34, 0])),
            hair=dict(show=['Hair', 'Locks'], uv='Head', views=dict(ROUND, top=[0, -.42, .91])),
            body=dict(show=['Body', *DRESS], own=['Body'], uv='Body', views=ROUND),
            armour=dict(show=['Cuirass', 'Pad', 'Stud', 'StrapF', 'StrapB'], own=['Cuirass', 'Pad'], uv='Body', views=dict(ROUND, top=[0, -.30, .954])),
            flapf=dict(show=['FlapF'], uv='Body', views=dict(front=[0, -1, 0])), flapb=dict(show=['FlapB'], uv='Body', views=dict(back=[0, 1, 0], left=[.90, .44, 0], right=[-.90, .44, 0])),
            glovel=dict(show=['Glove.L'], uv='Body', views=hand('L')), glover=dict(show=['Glove.R'], uv='Body', views=hand('R')), boot=dict(show=['Boot.L', 'Fur.L'], uv='Body', views=ROUND))
for s in SETS.values(): s.setdefault('own', s['show']); s.setdefault('centre', None); s.setdefault('size', None)
def isin(names, want): return np.array([n in want or (n.split('.')[0] in want and 'lining' not in n) for n in names])
def frame(d):
    """right and up of the picture for a view from direction d"""
    d = np.asarray(d, float); d /= np.linalg.norm(d); z = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([0, 1., 0]); r = np.cross(z, d); r /= np.linalg.norm(r); return d, r, np.cross(d, r)
