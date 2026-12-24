"""Pictures of both hands on the crossbow: grip_view.py out.png"""
import sys
from grip import *
cells = []
if 'flat' not in sys.argv: import hollow as HO_; r.V = HO_.hollow(r.V); r.__dict__.pop('H4', None)
for s in 'RL':
    h = hand(s); g = J[s]; X = r.BR; M, p = np.array(g['R']), np.array(g['p']); hp = h['p']; R = h['R']
    Y = pose_all = None
    ang = np.array(g['curl']); sel = h['k']; m = {v: i for i, v in enumerate(sel)}; f = np.array([[m[x] for x in t] for t in h['f']]); v = (pose(h, ang, g['thumb']) - p) @ M          # hand in the crossbow's axes
    A = np.r_[np.repeat([[.80, .60, .50]] if s == 'R' else [[.45, .28, .17]], len(f), 0), np.repeat([[.30, .30, .34]], len(cf), 0)]; V_, F_ = np.vstack([v, cv]), np.vstack([f, cf + len(v)]); c = np.array([0, .03, .0]) if s == 'R' else np.array([0, -.03, .245])
    for az, el in ((0, 0), (90, 0), (180, 0), (-90, 0), (45, 30), (-45, 30), (150, -30)): cells.append(view(V_, F_, A, az, el, c, .24, 460, wh=1))
sheet(cells, 7, P / sys.argv[1]) if len(sys.argv) > 1 else None
