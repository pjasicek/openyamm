#!/usr/bin/env python3
"""Per-finger cross-sections of one frame, large: grip_audit_slices.py <body> <prop> <clip> <t> <out png>
Each panel: the plane perpendicular to the shaft at that finger's proximal / middle / distal segment centre
(three rows), back of the hand up, 8 cm across; the shaft cut white, fitted shaft radius grey, palm beige, the
finger in its colour, thumb red, other fingers dim."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import grip_audit_lib as G

rig = G.Rig(sys.argv[1], sys.argv[2])
o = G.metrics(rig, sys.argv[3], float(sys.argv[4]), np.array([0.0, 0.0, -1.0]))
F, L = o['_frame'], o['_L']
u, c0, nd, R = F['u'], F['c0'], F['nd'], F['R']
ndp = nd - (nd @ u) * u
ndp /= np.linalg.norm(ndp)
w = np.cross(u, ndp)
COL = {'palm': (214, 178, 146), 'Index': (80, 150, 235), 'Middle': (90, 200, 120), 'Ring': (235, 205, 70),
       'Pinky': (195, 120, 225), 'Thumb': (235, 80, 60), 'forearm': (150, 150, 150)}
part_of = np.full(len(rig.sub), 'forearm', dtype=object)
for p in ('palm',) + G.FINGERS + ('Thumb',):
    part_of[np.searchsorted(rig.sub, rig.parts[p])] = p
partT = np.array([max(set(part_of[t]), key=list(part_of[t]).count) for t in rig.sub_tris])
bodyT = L[rig.sub_tris]
propT = rig.prop_pos[rig.prop_tris]
P = 360
S = P / 0.08
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)


def cut(T3, a0):
    a = (T3 - c0) @ u - a0
    k = (a.min(1) < 0) & (a.max(1) >= 0)
    out = []
    for tri, s in zip(T3[k], a[k]):
        pts = [tri[i] + s[i] / (s[i] - s[(i + 1) % 3]) * (tri[(i + 1) % 3] - tri[i])
               for i in range(3) if (s[i] < 0) != (s[(i + 1) % 3] < 0)]
        if len(pts) == 2:
            out.append(pts)
    return out


sheet = Image.new('RGB', (4 * P, 3 * P), (30, 30, 36))
for col, f in enumerate(G.FINGERS):
    for row, seg in enumerate((1, 2, 3)):
        a0 = float(np.median((L[np.searchsorted(rig.sub, rig.parts[f'{f}{seg}'])] - c0) @ u))
        img = Image.new('RGB', (P, P), (40, 44, 52))
        dr = ImageDraw.Draw(img)

        def xy(p):
            r = p - c0 - (a0 * u)
            return (P / 2 + (r @ w) * S, P / 2 - (r @ ndp) * S)
        dr.ellipse([P / 2 - R * S, P / 2 - R * S, P / 2 + R * S, P / 2 + R * S], outline=(110, 110, 110))
        for p, q in cut(propT, a0):
            dr.line([xy(p), xy(q)], fill=(255, 255, 255), width=2)
        for part in ('palm', 'Thumb', 'forearm') + G.FINGERS:
            c = COL[part] if part in (f, 'palm', 'Thumb') else tuple(int(v * 0.4) for v in COL[part])
            for p, q in cut(bodyT[partT == part], a0):
                dr.line([xy(p), xy(q)], fill=c, width=3 if part == f else 1)
        dr.text((4, 4), f'{f}{seg} a={a0 * 1000:.0f} mm  (back of hand up, thumb side {"right"})', font=font, fill=(255, 255, 255))
        sheet.paste(img, (col * P, row * P))
sheet.save(sys.argv[5])
print('thumb mean lateral (w) mm', float(((L[np.searchsorted(rig.sub, rig.parts['Thumb'])] - c0) @ w).mean() * 1000))
