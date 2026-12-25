"""half widths and depths of trunk and legs of work/body.npz at some heights"""
from geo import *
B = Mesh.load(P / 'work/body.npz').p['Body']; r = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r['bn']]; W = r['W']; v = B[0]
a = W[:, [i for i, n in enumerate(bn) if any(k in n for k in ('shoulder', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metac'))]].sum(1)
for z in np.arange(.05, 1.6, .05): m = (abs(v[:, 2] - z) < .014) & (a < .4); q = v[m]; print(round(z, 2), 'hw', *(q[:, 0].max().round(3), 'inner', np.abs(q[:, 0]).min().round(3), 'y', q[:, 1].min().round(3), q[:, 1].max().round(3)) if len(q) else ())
