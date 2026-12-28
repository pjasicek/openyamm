"""Measures of the body in the bind pose: the stick skeleton's joints (proxy.py) and the added ones. Metres, z up, facing -y, x > 0 his left; everything is given for his left side.
One native pixel is 5.66 mm (273 px standing = 1.546 m)."""
import numpy as np
from proxy import POS, IX, LEN, ANK, FA0, UA0, BLADE0, u
PX = 1.546 / 273
g = lambda n: POS[IX[n]].copy()
SH, EL, WR, HI, KN, AN, TO = (g('Left' + n) for n in ('Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase'))
def fr(a, b, front):
    """frame along a bone: z from a to b, y towards `front`, x = y cross z; returns origin and matrix with columns x, y, z"""
    z = u(b - a); y = u(np.asarray(front, float) - z * (z @ np.asarray(front, float))); return np.asarray(a, float), np.stack([np.cross(y, z), y, z], 1)
hinge = lambda a, b, c: u(np.cross(b - a, c - b))
ELH = hinge(SH, EL, WR); KNH = hinge(HI, KN, AN)                       # bend axes of elbow and knee
# hand frame of the bind pose: f along the fingers, t towards the thumb, p out of the palm
HF, HT = FA0(1), BLADE0(1); HP = np.cross(HF, HT)                      # left hand: points to -x, towards the body: the palm
def hand(a, b, c): return WR + HF * a + HT * b + HP * c                # a along, b to the thumb, c out of the palm
MC = {'Index': ((.018, .011, 0), (.066, .0205, -.002)), 'Middle': ((.020, .004, -.001), (.069, .0065, -.004)), 'Ring': ((.019, -.004, -.001), (.065, -.0072, -.003)), 'Pinky': ((.016, -.011, 0), (.059, -.0200, 0))}
PH = {'Index': (.036, .022, .0165), 'Middle': (.040, .025, .0175), 'Ring': (.037, .023, .017), 'Pinky': (.029, .018, .0150)}; FAN = {'Index': 5., 'Middle': 1., 'Ring': -4., 'Pinky': -10.}
TH = (np.array([.011, .013, .003]), (.035, .028, .021), u([.70, .62, .36]))
def fingers():
    """bind pose of the bones: straight fingers, a little spread; thumb out to the side. -> name -> four points (hand coordinates)"""
    o = {}
    for n, (a, b) in MC.items():
        r = np.radians(FAN[n]); d = np.array([np.cos(r), np.sin(r), 0]); q = [np.array(b, float)]
        for l in PH[n]: q.append(q[-1] + d * l)
        o[n] = np.array(q)
    q = [TH[0]]; d = TH[2]
    for l, k in zip(TH[1], (0, -.10, -.10)): d = u(d + np.array([-k * .4, k, 0])); q.append(q[-1] + d * l)
    o['Thumb'] = np.array(q); return o
SKO = np.array([0, -.103, 1.4695]); PITCH = 10.                          # middle between the ear holes; how far the sprite's skull looks down
