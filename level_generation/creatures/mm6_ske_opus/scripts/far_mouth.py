"""far_mouth.py [paint] [levels]: the mouth close up, LOD0 above the far levels, plain colours or the paint: jaw at rest and 23.6 degrees open, five sides -> work/reduce/mouth.png"""
import sys
from far_view import *
from far_face import jaw
PAINT = 'paint' in sys.argv; Ls = [int(a) for a in sys.argv[1:] if a.isdigit()] or [0, 1]; rows = []
for deg in (0, 23.6):
    for l in Ls:
        ms = level(l) if PAINT else flat(l); rows.append(np.hstack([picture(*jaw(ms, deg), az, el, np.array([0, -.13, 1.43 - (.012 if deg else 0)]), .13, 340, 2)[0] for az, el in ((0, 0), (30, 5), (-30, 5), (55, 5), (0, 15))]))
Image.fromarray((enc(np.clip(np.vstack(rows), 0, 1)) * 255).astype('u1')).save(O / 'mouth.png')
