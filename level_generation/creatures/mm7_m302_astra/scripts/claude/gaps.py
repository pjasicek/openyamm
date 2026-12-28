"""gaps.py <glb> <out.jpg>: close pictures of ears, cap edge and side locks on a magenta ground, so that daylight between parts shows at once"""
import ren
from ren import *
ren.BG[:] = (255, 0, 255); fig = Fig(sys.argv[1]); M = fig.at('Standing', 0); X, N = fig.pose(M); q = M['B_Head'][:3, 3]; R = []
for r in (((0, 0, 0), (30, 15, .0), (-30, 15, 0), (30, -15, 0), (-30, -15, 0)), ((20, 0, 0), (-20, 0, 0), (60, 5, 0), (-60, 5, 0), (180, 5, 0))): R.append([label(shot(X, N, fig.F, fig.col, cam(a, e, q + [0, -.05, 0], .42, 1.), (560, 640)), f'{a} / {e}') for a, e, _ in r])
sheet(R, sys.argv[2])
