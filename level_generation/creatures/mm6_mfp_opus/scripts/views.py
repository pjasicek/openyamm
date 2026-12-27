"""The sets that are painted over and their views: name -> (part families or parts, UV set, centre or None, size or None, {view: outward direction}). For repaint_views.py and the projection.
A set never holds parts that hide each other; linings and gold are coloured without a picture. The sari's pattern is laid by its own cloth coordinates (weave.py), so that it runs on over seams:
the painted pictures of `sari` give only cloth, wear and shade."""
import numpy as np
from uvsets import P
def hand(s):
    g = np.load(P / 'work/rig.npz'); R = g['R'][[str(x) for x in g['names']].index(f'B_{s}_Hand')]; k = 1 if s == 'L' else -1; N, T = R[:, 2], -k * R[:, 1]; return dict(back=(-N).tolist(), palm=N.tolist(), thumb=T.tolist(), little=(-T).tolist())
ROUND = dict(front=[0, -1, 0], left=[1, 0, 0], back=[0, 1, 0], right=[-1, 0, 0])
SETS = dict(face=(['Head', 'Eye'], 'Head', (0, -.045, 1.440), .25, dict(front=[0, -1, 0], left=[.94, -.34, 0], right=[-.94, -.34, 0])), hair=(['Hair'], 'Head', None, None, dict(ROUND, top=[0, -.42, .91])), braid=(['Braid'], 'Body', None, None, ROUND),
            blouse=(['Blouse'], 'Body', None, None, ROUND), skin=(['Belly', 'Leg'], 'Body', None, None, ROUND), sari=(['Skirt', 'Waistband'], 'Body', None, None, ROUND), sash=(['Sash'], 'Body', None, None, ROUND),
            arml=(['Arm.L'], 'Body', None, None, hand('L')), armr=(['Arm.R'], 'Body', None, None, hand('R')))
def frame(d):
    """right and up of the picture for a view from direction d"""
    d = np.asarray(d, float); d /= np.linalg.norm(d); z = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([0, 1., 0]); r = np.cross(z, d); r /= np.linalg.norm(r); return d, r, np.cross(d, r)
