"""The sets that are painted over and the views of each: name -> (parts, UV set, centre or None, size or None, {view: outward direction}). Shared by repaint_views.py (Blender) and project.py."""
import numpy as np
from pathlib import Path
P_ = Path(__file__).resolve().parents[1]
def _hand(s):
    g = np.load(P_ / 'work/frozen/rig.npz'); R = g['R'][[str(x) for x in g['names']].index(f'B_{s}_Hand')]; k = 1 if s == 'L' else -1; N, T = R[:, 2], -k * R[:, 1]; return dict(back=(-N).tolist(), palm=N.tolist(), thumb=T.tolist(), little=(-T).tolist())
ROUND = dict(front=[0, -1, 0], left=[1, 0, 0], back=[0, 1, 0], right=[-1, 0, 0]); U = np.array([0, -.42, .91]); U = (U / np.linalg.norm(U)).tolist()
SETS = dict(face=(['Skin', 'Eye', 'Brow', 'Hair'], 'Head', (0, -.055, 1.565), .33, dict(front=[0, -1, 0], left=[.94, -.34, 0], right=[-.94, -.34, 0])),
            hair=(['Hair'], 'Head', None, None, dict(ROUND, top=U)),
            plate=(['Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'], 'Body', None, None, ROUND),
            skulls=(['SkullL', 'SkullR'], 'Body', None, None, ROUND),
            handl=(['Hand.L'], 'Body', None, None, _hand('L')), handr=(['Hand.R'], 'Body', None, None, _hand('R')))
def frame(d):
    """right and up of the picture for a view from direction d"""
    d = np.asarray(d, float); d /= np.linalg.norm(d); z = np.array([0, 0, 1.]) if abs(d[2]) < .95 else np.array([0, 1., 0]); r = np.cross(z, d); r /= np.linalg.norm(r); return d, r, np.cross(d, r)
