#!/usr/bin/env python3
"""Front-view widths of the Executioner mesh (warped clean, skin part 1) against the 01_front master's silhouette, per
limb slice: the master is scaled so its sole-to-horn-tip height equals the mesh's (front view, x right = figure's
left at image right); widths of the alpha run around each limb's centre at that height. Args: <npz> <01_front png>"""
import sys
import numpy as np
from PIL import Image
d = np.load(sys.argv[1]); P = d['P']; vp = d['vp']
A = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 128
ys, xs = np.nonzero(A); top, bot = ys.min(), ys.max()
z0, z1 = P[:, 2].min(), P[:, 2].max()
k = (bot - top) / (z1 - z0)                     # px per unit
cx = 0.5 * (xs.min() + xs.max())
S = P[vp == 1]


def mesh_width(z, side, xlo, xhi):
    m = (np.abs(S[:, 2] - z) < 0.01) & (side * S[:, 0] > xlo) & (side * S[:, 0] < xhi)
    if m.sum() < 4:
        return None, None
    x = side * S[m, 0]
    return x.max() - x.min(), 0.5 * (x.max() + x.min())


def master_width(z, xc_units, side):
    row = int(round(bot - (z - z0) * k)); col = int(round(cx + side * xc_units * k))
    r = A[row]
    if not r[col]:
        return None
    l = col
    while l > 0 and r[l - 1]: l -= 1
    rr = col
    while rr < len(r) - 1 and r[rr + 1]: rr += 1
    return (rr - l) / k


print(f'px per unit {k:.1f}')
for name, z, lo, hi in (('upper arm', 0.25, 0.27, 0.6), ('upper arm', 0.15, 0.27, 0.6), ('forearm', -0.05, 0.3, 0.7),
                        ('forearm', -0.15, 0.35, 0.7), ('thigh', -0.45, 0.0, 0.4), ('thigh', -0.6, 0.0, 0.4),
                        ('calf', -0.95, 0.0, 0.4), ('torso', 0.2, -0.27, 0.27), ('waist', -0.05, -0.27, 0.27)):
    for side in (1,):
        if name in ('torso', 'waist'):
            m = (np.abs(S[:, 2] - z) < 0.01) & (np.abs(S[:, 0]) < hi)
            w = S[m, 0].max() - S[m, 0].min(); xc = 0.0
        else:
            w, xc = mesh_width(z, side, lo, hi)
        mw = master_width(z, xc, side) if w is not None else None
        print(f'{name:9s} z {z:+.2f}: mesh {w * 100 if w else 0:5.1f} cm  master {mw * 100 if mw else 0:5.1f} cm  '
              f'diff {((mw or 0) - (w or 0)) * 100:+.1f} cm')
