"""lod1_thin.py <lods.glb> : LOD1 of the shared builder eats thin and open parts (torn cloth, cuffs, tubes): the sleeves and the loincloth shrank at the switch and showed holes.
These parts are put back whole from LOD0; the rest stays the builder's. In place, visible and shadow mesh."""
import numpy as np
from glbio import *
THIN = ('Cloth', 'Sleeve', 'Cuff', 'Bracer', 'Plug')
def thin(n): return np.array([x.startswith(THIN) for x in n])
for a, c in (('Lich', 'Lich_LOD1'), ('Lich_Shadow', 'Lich_LOD1_Shadow')):
    for p, q in zip(M[a]['primitives'], M[c]['primitives']):
        assert p.get('material') == q.get('material'); A, Q = p['attributes'], q['attributes']; F0, F1 = (acc(x['indices']).reshape(-1, 3).astype(int) for x in (p, q)); k0 = thin(parts(acc(A['POSITION']), F0)); k1 = ~thin(parts(acc(Q['POSITION']), F1))
        if not k0.any(): continue
        u0, i0 = np.unique(F0[k0], return_inverse=True); u1, i1 = np.unique(F1[k1], return_inverse=True); new = {}
        for n, i in Q.items():
            y = acc(i)[u1]; x = acc(A[n])[u0] if n in A else np.zeros((len(u0), y.shape[1]), y.dtype); assert x.dtype == y.dtype, (n, x.dtype, y.dtype); new[n] = put(np.concatenate([y, x]), d['accessors'][i], 34962)
        F = np.concatenate([i1.reshape(-1, 3), i0.reshape(-1, 3) + len(u1)]); q['attributes'] = new; q['indices'] = put(F.reshape(-1, 1).astype('<u4'), dict(type='SCALAR'), 34963); print('LOD1', c, len(F1), '->', len(F))
save()
