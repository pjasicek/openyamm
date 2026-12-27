"""The right fist, one colour per finger, for several bends of finger 5 (and 4): dbg_grip.py a1,a2[,b1,b2] ..."""
import sys
import grip as GR
from grip import *
from rast import sheet, view
COL = np.array([[.8, .6, .45], [.9, .3, .3], [.3, .8, .3], [.3, .5, .95], [.9, .8, .2], [.6, .6, .6]]); inv = {s_: i for i, s_ in enumerate(sel)}; ff = np.vectorize(inv.get)(ALLF); wf = np.stack([FW[q] for q in range(1, 6)], 1); lab_ = np.where(wf.max(1) > .5, wf.argmax(1) + 1, 0); rows = []; d_ = np.load(P / 'work/clips.npz'); RW = [d_['Standing|R'][0][ih], d_['Cast|R'][15][ih], d_['Attack|R'][13][ih]]
"""arguments: a1,a2,spread5,b1,b2,spread4"""
for a in sys.argv[1:] or ['60,38,0,40,62,0']:
    q = [float(x) for x in a.split(',')]; ang = np.array(g['ang']); ang[4, :2] = q[:2]; ang[3, :2] = q[3:5]; GR.SPREAD.clear(); GR.SPREAD.update({5: q[2], 4: q[5]}); X, _ = pose(ang)
    for k in (4, 5): m = FW[k] > .6; dd_ = sd(X[m], np.array(g['M']), np.array(g['p'])); print(a, 'finger', k, 'nearest', round(1e3 * dd_.min(), 1), 'median', round(1e3 * np.median(dd_), 1), 'into palm', round(1e3 * into(X, k), 1))
    V_, F_, C_ = [X], [ff], [COL[lab_]]; o = len(X)
    for k, v, f, c in SW.PARTS: v = v @ np.array(g['M']).T + g['p']; f = tri(f); V_.append(v); F_.append(f + o); C_.append(np.tile([.45, .3, .15], (len(v), 1))); o += len(v)
    V_ = np.vstack(V_)
    for Rw, az in ((RW[0], 120), (RW[0], 160), (RW[0], 90), (RW[1], 120), (RW[2], 120), (RW[0], -60)): U = V_ @ Rw.T; rows.append(view(U, np.vstack(F_), np.vstack(C_), az, 10, at=U[:len(X)].mean(0), size=.2, res=480))
sheet(rows, 6, P / 'work/tmp/dgrip.png')
