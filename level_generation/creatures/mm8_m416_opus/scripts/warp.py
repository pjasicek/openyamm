"""The figure's outline after the sprite: waist, hips and thighs narrower than the form (one function of the height for everything on trunk and legs). Applied to the game mesh (low.py), the quiver (quiver.py), the leg joints (skel.py), the body the weights come from (rig_mesh.py) and later to the detailed mesh of the bakes."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
YC = -.005
AX = PC(*np.array([(.0, 0), (.40, 0), (.56, .005), (.66, .040), (.75, .085), (.85, .115), (.93, .120), (1.0, .125), (1.06, .155), (1.12, .180), (1.18, .125), (1.24, .045), (1.30, 0), (1.9, 0)]).T)     # share taken off the width
AF = PC(*np.array([(.0, 0), (.95, 0), (1.02, .04), (1.12, .085), (1.20, .04), (1.28, 0), (1.9, 0)]).T)                                                         # off the depth in front
AB = PC(*np.array([(.0, 0), (.72, 0), (.82, .05), (.93, .085), (1.02, .085), (1.12, .10), (1.20, .04), (1.28, 0), (1.9, 0)]).T)                               # and behind
def warp(p):
    """points (n, 3); arms and hands are not to be sent here"""
    p = np.asarray(p, float); z = np.clip(p[:, 2], 0, 1.9); y = p[:, 1] - YC; return np.c_[p[:, 0] * (1 - AX(z)), YC + y * (1 - np.where(y < 0, AF(z), AB(z))), p[:, 2]]
def rigid(p):
    """small hard things keep their shape: moved with their middle"""
    c = (p.min(0) + p.max(0))[None] / 2; return p + warp(c) - c
SOFT = ('Vest', 'Placket', 'Lapel', 'Midriff', 'Sash', 'Belt', 'Trousers', 'Suit', 'Head', 'Skin', 'Tail'); HARD = ('Button', 'Buckle', 'Knot')
def part(name, v):
    b = name.split('.')[0]; return warp(v) if b in SOFT else rigid(v) if b.startswith(HARD) and not b.startswith(('ShoeBuckle', 'ScarfTail', 'ScarfKnot')) else v
_part = part
def part(name, v):
    """the skin of the upper arm that runs down under the vest goes in with the vest"""
    if name.split('.')[0] != 'Arm': return _part(name, v)
    v = np.asarray(v, float); t = np.clip((.172 - np.abs(v[:, 0])) / .022, 0, 1) * np.clip((1.32 - v[:, 2]) / .04, 0, 1); return v + (warp(v) - v) * (t * t * (3 - 2 * t))[:, None]
