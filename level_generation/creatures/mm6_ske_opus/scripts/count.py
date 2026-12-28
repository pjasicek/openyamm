"""game triangles by part and in all (both sides), long thin triangles on broad faces"""
from geo import *; from lay import slivers
t = {}; tot = 0; sl = 0
for f in ('skull', 'spine', 'ribs', 'shoulder', 'pelvis', 'arm', 'leg', 'hand', 'foot'):
    z = np.load(P / f'work/s_{f}.npz', allow_pickle=True)
    for n in map(str, z['names']):
        k = len(z[n + '|lf']) * (2 if n.endswith('.L') and n not in ('Eye.L', 'Cheek.L') else 1); t[f] = t.get(f, 0) + k; tot += k
        if n in ('Skull', 'Jaw', 'Wing.L', 'Scapula.L', 'Sacrum'): sl += int(slivers(z[n + '|lv'], z[n + '|lf']).sum())
print(tot, t, 'slivers on plates', sl)
