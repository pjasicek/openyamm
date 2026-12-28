"""Close-up of a pose straight from pose.py: close.py <out.png> <clip> <t,..> <bone or x,y,z> <size mm> <az:el,..> [res] [detailed]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import *
from rast import portrait, sheet
A = sys.argv[1:]; res = int(A[6]) if len(A) > 6 else 600; import os; hide = np.isin(N[F[:, 0]], os.environ.get('HIDE', '').split(',')); F_ = F[~hide]; f = np.vstack([F_, bf + len(V)]); vc = a([list(bytes.fromhex(c)) for c in np.r_[colors[~hide], bc]]) / 255.; cells = []
for t in map(float, A[2].split(',')):
    m = pose(A[1], t); v = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]); at_ = m[A[3]][:3, 3] if A[3] in m else a([float(x) for x in A[3].split(',')])
    for q in A[5].split(','): az, el = map(float, q.split(':')); cells.append(portrait(v * [.001, -.001, .001], f, vc, az, el, at_ * [.001, -.001, .001], float(A[4]) / 1000, res, ss=2))
sheet(cells, len(A[5].split(',')) if len(A[5].split(',')) < 6 else 4, A[0])
