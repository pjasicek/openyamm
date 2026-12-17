"""Clay view of an npz (Blender frame) with marked points. Args: <npz> <out> <points json: {name: [x,y,z]}> [yaw] [crop x0,z0,x1,z1] [size] [hide labels a,b]"""
import sys, json
import numpy as np
from PIL import ImageDraw
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from raster import render, view_matrix
D = np.load(sys.argv[1]); co = D['co']; tri = D['tri']; lab = D['lab'][tri[:, 0]] if 'lab' in D else None
pts = json.load(open(sys.argv[3])); yaw = float(sys.argv[4]) if len(sys.argv) > 4 else 0
cr = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
S = int(sys.argv[6]) if len(sys.argv) > 6 else 800
if len(sys.argv) > 7 and 'lab' in D:
    hide = [int(v) for v in sys.argv[7].split(',')]; keep = ~np.isin(D['lab'][tri[:, 0]], hide); tri = tri[keep]; lab = lab[keep]
Y = lambda p: np.c_[p[:, 0], p[:, 2], p[:, 1]]
c = Y(co)
fr = ((cr[0] + cr[2]) / 2, (cr[1] + cr[3]) / 2, max(cr[2] - cr[0], cr[3] - cr[1])) if cr else None
im = render(c, tri, lab, yaw, S, 0, fr)
if fr is None:
    from raster import fit_frame; fr = fit_frame([c], yaw)
d = ImageDraw.Draw(im)
for k, p in pts.items():
    v = Y(np.array([p]))[0] @ view_matrix(yaw).T
    x = (v[0] - fr[0]) / fr[2] * S + S / 2; y = S / 2 - (v[1] - fr[1]) / fr[2] * S
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 0, 0)); d.text((x + 5, y - 5), k.replace('Bip01 ', ''), fill=(255, 255, 0))
im.save(sys.argv[2])
