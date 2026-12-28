"""Gate, panel 3 point 26: height over the floor (mm) of the lowest point of each part, through the fall and in Dead. floorline.py <glb|folder|fin> [step]; WHO=1 names the joints of the lowest points"""
import os, sys
import numpy as np
from glbpose import load, Fin
m = load(sys.argv[1]); st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; W = m.W if isinstance(m, Fin) else None
G = [('hood', ('Mail.coif', 'Mail.hood')), ('mail', ('Mail',)), ('coat', ('Coat.body',)), ('skirt', ('Coat.skirt',)), ('belt', ('Belt.waist', 'Belt.b', 'Belt')), ('breech', ('Breeches',)), ('bootR', ('Boot', 'Shoe')), ('boneL', ('Bone',)), ('glove', ('Glove',)), ('bow', ('Bow',))]
if os.environ.get('LIST'): print(sorted({str(x) for x in m.pn}))
I = {k: np.unique(m.fs(*n)) for k, n in G}; print('frame  ' + ' '.join(f'{k:>6}' for k in I) + '    all'); low = {}
for c, F in (('Death', np.arange(0, 42.01, st)), ('Dead', [0, 15, 30])):
    for f in F:
        z = m.pose(c, f)[0][:, 2] * 1000; r = {k: z[i].min() for k, i in I.items()}; low[c, float(f)] = z.min(); print(f'{c[:5]}{f:5g} ' + ' '.join(f'{x:6.1f}' for x in r.values()) + f' {z.min():6.1f}')
        if os.environ.get('WHO') and W is not None and f in (14, 16, 20, 26, 42): print('      ', {k: m.nm[W[i[z[i].argmin()]].argmax()] for k, i in I.items()})
