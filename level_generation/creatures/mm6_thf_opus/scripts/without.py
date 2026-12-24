"""without.py <in.glb> <out.glb> <Part,Part>: a copy of LOD0 without these parts (Cloak,Hood), for pictures of what lies under them. Never a model to install."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from glblib import Glb
a = Glb(sys.argv[1]); g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); m = next(m for m in a.d['meshes'] if m['name'] == 'Thief'); m.pop('extras', None)
for p, w in zip(m['primitives'], ('Body', 'Head')): q = np.load(P / f'work/frozen/geo_{w}.npz'); I = a.acc(p['indices']).reshape(-1, 3); k = ~np.isin(PN[q['part']], sys.argv[3].split(',')); p['indices'] = a.add(I[k].reshape(-1, 1), 'SCALAR', 5123)
a.write(sys.argv[2])
