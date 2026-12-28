"""closeups.py <out.png> [shoulder|foot ...]: clay close-ups of the worst frames (shoulders and armpits front and back, rear foot from every side)"""
import sys
from kit import *
from strip import *
o = np.load(P / 'work/clips.npz'); C = []; res = 520
def lab(a, s): im = Image.fromarray((np.clip(a[:, :, :3], 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((6, 4), s, fill=(255, 255, 0)); return np.asarray(im) / 255.
def shot(c, f, at, size, vs):
    R = o[c + '|R']; p = o[c + '|p']; root = p[:, 0]; a = p[f, ix[at]] if isinstance(at, str) else np.asarray(at, float)
    for az, el in vs: C.append(lab(cells(r, R, root, [f], az, el, at=tuple(a), size=size, res=res, wh=1., floor=False)[0], f'{c} {f} {az} {el}'))
s = sys.argv[2:] or ['shoulder']
if 'shoulder' in s:
    for c, f in (('Standing', 0), ('Attack', 14), ('Attack', 20), ('Cast', 14), ('Cast', 24)): shot(c, f, 'B_Spine2', .95, ((0, 0), (-50, 5), (-125, 5), (180, 5), (125, 5)))
if 'foot' in s:
    for c, f in (('Standing', 0), ('Attack', 24)): shot(c, f, 'B_R_Foot', .5, ((0, 5), (-45, 5), (-90, 5), (-135, 10), (180, 15)))
    shot('Standing', 0, 'B_L_Foot', .5, ((0, 5), (-45, 5), (-90, 5), (90, 5), (180, 15)))
if 'knee' in s:
    for c, f in (('Standing', 0), ('Walking', 6)): shot(c, f, 'B_L_Calf', .55, ((0, 0), (-45, 0), (45, 0), (90, 0), (-90, 0)))
if 'cast' in s:
    for f in (10, 16, 20, 22, 24, 30): shot('Cast', f, 'B_Head', 1.3, ((0, 0), (-60, 5)))
rast.sheet(C, 4 if 'cast' in s else 5, sys.argv[1])
