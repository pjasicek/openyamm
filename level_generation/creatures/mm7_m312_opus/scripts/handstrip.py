"""handstrip.py out.png frames...: the right hand close during the attack, seen from the palm, back and tip side"""
from mot import *
import sys
from rast import gview
d = np.load(P / 'work/clips.npz'); R, p = d['Attack|R'], d['Attack|p']; o = []; fr = [int(x) for x in sys.argv[2:]]; h = ix['B_R_Hand']; X = skin(R[fr], p[fr]); NN = skinn(R[fr])
for az, el in ((0, 5), (-90, 10), (90, 10)):
    for x, f, n_ in zip(X, fr, NN): o.append(gview(x, F_, g['col'], az, el, p[f, h] + R[f, h] @ BR[h].T @ np.array([0, 0, -.05]), .34, 400, n=n_))
sheet(o, len(fr), sys.argv[1])
