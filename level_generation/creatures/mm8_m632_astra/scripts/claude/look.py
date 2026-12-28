"""Quick look at poses straight from pose.py (no export): look.py <out.png> <clip> <t,t,..> <az,az,..> [el] [size] [cx,cy,cz mm] [res]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import *
from rast import view
from PIL import Image, ImageDraw
import os; CODE = os.environ.get('SHOT', 'D')
A = sys.argv[1:]; ts = [float(x) for x in A[2].split(',')]; azs = [float(x) for x in A[3].split(',')]; el = float(A[4]) if len(A) > 4 else 0; size = float(A[5]) if len(A) > 5 else 1700; at_ = a([float(x) for x in A[6].split(',')]) if len(A) > 6 else a([0, 60, 700.]); res = int(A[7]) if len(A) > 7 else 420
f = np.vstack([F, bf + len(V)]); vc = np.zeros((len(V) + len(bow), 3))
vc[f] = a([list(bytes.fromhex(c)) for c in np.r_[colors, bc]])[:, None, :] / 255.
xyz = lambda v: v * [1, -1, 1]; rows = []
for az in azs:
    row = []
    for t in ts:
        m = pose(A[1], t, CODE); v = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]])
        im = Image.fromarray((np.clip(view(xyz(v), f, vc, az, el, xyz(at_), size, res, ss=2, bg=(.44, .45, .46)), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 2), f'{A[1]} {t:.2f} az{az:.0f}', fill=(255, 255, 0)); row.append(np.asarray(im))
    rows.append(np.hstack(row))
Image.fromarray(np.vstack(rows)).save(A[0])
