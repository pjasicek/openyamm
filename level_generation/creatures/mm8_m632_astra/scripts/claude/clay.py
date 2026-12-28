"""Pictures of the detailed mesh (or the game mesh with 'low'), clay grey or plain colours: clay.py <out.png> <low|high> <grey|col> <clip> <t> <bone or x,y,z> <size mm> <az:el,..> <res> [cols] [persp m]"""
import sys
from sculpt import *
A = sys.argv[1:]; m = pose(A[3], float(A[4])); at_ = m[A[5]][:3, 3] if A[5] in m else a([float(x) for x in A[5].split(',')])
if A[1] == 'low': v = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]); f = np.vstack([F, bf + len(V)]); c = a([list(bytes.fromhex(x)) for x in np.r_[colors, bc]]) / 255.
else: d = np.load(P / 'work/claude/sculpt.npz'); v = posed(m, d['v'].astype(float), d['prop'], d['idx'], d['share'].astype(float)); f = d['f']; c = a([list(bytes.fromhex(x)) for x in d['cols']])[d['part']] / 255.
if A[2] == 'grey': l = c.mean(1, keepdims=True); c = np.repeat((.50 + .42 * (l - .42)).clip(.30, .72), 3, 1)
v = v * [.001, -.001, .001]; f = f[:, ::-1]; n = vnorm(v, f); res = int(A[8]); cols = int(A[9]) if len(A) > 9 else 4; cells = []
for q in A[7].split(','): az, el = map(float, q.split(':')); cells.append(portrait(v, f, c, az, el, at_ * [.001, -.001, .001], float(A[6]) / 1000, res, ss=2, n=n, persp=float(A[10]) if len(A) > 10 else 6))
from rast import sheet
sheet(cells, cols, A[0])
