"""Ranges of work/uv_v1_uv.npz: keys, co extents per axis, cz per zone. Run in the project folder."""
import numpy as np
D = np.load('work/uv_v1_uv.npz')
print({k: D[k].shape for k in D.files})
co = D['co']; print('co min', co.min(0).round(3), 'max', co.max(0).round(3))
for z in np.unique(D['zone']):
    c = D['cz'][D['zone'] == z]; print('zone', z, 'faces', len(c), 'cz %.3f..%.3f' % (c.min(), c.max()))
