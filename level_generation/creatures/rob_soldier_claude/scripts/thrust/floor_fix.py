"""Tier A thrust: raise the body where a foot goes under the floor. At 120 Hz (the pelvis channel is resampled), the lowest
LOD0 vertex is measured (glb_pose.Model.lowest); where it is under the clip's first frame (our Standing frame 0) the
pelvis is raised by the difference (world up, turned into the pelvis parent's frame), the lift spread over the
neighbouring keys (max filter, then Gaussian) so it eases in and out. Usage: floor_fix.py <in glb> <clip> <out glb>"""
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model, repack  # noqa: E402

IN, CLIP, OUT = sys.argv[1:4]
g = Glb(IN); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]
PEL = names.index('Bip01 Pelvis')
parent = {c: i for i, n in enumerate(doc['nodes']) for c in n.get('children', [])}
an = next(a for a in doc['animations'] if a['name'] == CLIP)
ch = next(c for c in an['channels'] if c['target']['node'] == PEL and c['target']['path'] == 'translation')
smp = an['samplers'][ch['sampler']]
T0 = np.asarray(g.accessor(smp['input']), float).ravel()
X0 = np.asarray(g.accessor(smp['output']), float)
T = np.linspace(0.0, T0[-1], int(round(T0[-1] * 120)) + 1)       # 120 Hz: the feet dip between the clip's own keys
X = np.stack([np.interp(T, T0, X0[:, k]) for k in range(3)], -1)
low = np.array([float(m.lowest(CLIP, float(t))) for t in T])
base = low[0]
lift = np.maximum(0.0, base - low)
if lift.max() > 0:
    k = max(1, int(round(0.05 / max(1e-3, np.median(np.diff(T))))))
    lift = gaussian_filter1d(maximum_filter1d(lift, 2 * k + 1, mode='nearest'), k, mode='nearest')
    lift = np.maximum(lift, np.maximum(0.0, base - low))
    pw = m.world(m.sample(CLIP, 0.0))[parent[PEL]][:3, :3]
    up_local = np.linalg.solve(pw, np.array([0.0, 1.0, 0.0]))
    X += np.outer(lift, up_local)
    smp['input'] = g.append_accessor(T.astype(np.float32), 'SCALAR')
    smp['output'] = g.append_accessor(X.astype(np.float32), 'VEC3')
repack(g); g.write(OUT)
print(f'floor: base {base:.4f} m, lowest {low.min():.4f} m at {T[low.argmin()]:.3f} s, lift max {1000 * lift.max():.1f} mm')
print('WROTE', OUT)
