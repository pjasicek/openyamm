"""After STOP B: moves single points of the finished mesh (work/rig.npz and work/frozen/final.npz together); faces, UVs and weights stay. Absolute targets, so it can run again at any time;
run it after rig_mesh.py. The two thin corner points of the shoulder piece come in, the upper edge of the boots' legging goes under the gold band where it stood above it (one saw through the leg)."""
from geo import *
TO = {4508: (.2165, -.002, 1.3560), 4520: (-.2115, -.007, 1.3660),
      3130: (.1722, -.0124, .5790), 3027: (.1543, .0123, .5780), 3196: (.1444, .0183, .5780), 3188: (.0954, .0104, .5780),
      3002: (-.0926, .0066, .5780), 3075: (-.1400, .0194, .5780), 3219: (-.1622, .0053, .5780), 3080: (-.1739, -.0142, .5790)}
for f in ('work/rig.npz', 'work/frozen/final.npz'):
    z = dict(np.load(P / f)); v = z['v'].copy()
    for i, p in TO.items(): print(f, i, str(z['parts'][z['part'][i]]), v[i].round(4), '->', p); v[i] = p
    z['v'] = v; np.savez_compressed(P / f, **z)
