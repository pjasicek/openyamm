"""Panel weight probe: rest heights of the pelvis, hips, knees, the panel vertices (Skirt weight > 0) and their weight
make-up by height band. Usage: panel_probe.py <glb after skirt_settle>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
g = Glb(Path(sys.argv[1])); m = Model(g); doc = g.json
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
w0 = m.world({})
for j in ('Bip01 Pelvis', 'Bip01 L Thigh', 'Bip01 R Thigh', 'Bip01 L Calf', 'Bip01 R Calf', 'Bip01 L Foot'):
    print(j, w0[ni[j]][:3, 3].round(3))
skin = doc['skins'][0]; jn = [names[j] for j in skin['joints']]
for mi, mesh in enumerate(doc['meshes']):
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        X = g.accessor(at['POSITION']).astype(float); J = g.accessor(at['JOINTS_0']).astype(int); W = g.accessor(at['WEIGHTS_0']).astype(float)
        sk = jn.index('Skirt')
        ws = np.where(J == sk, W, 0).sum(1)
        P = ws > 1e-4
        if not P.any(): continue
        print(mesh.get('name'), 'verts', len(X), 'panel', P.sum(), 'y range', X[P, 1].min().round(3), X[P, 1].max().round(3),
              'x range', X[P, 0].min().round(3), X[P, 0].max().round(3), 'z range', X[P, 2].min().round(3), X[P, 2].max().round(3))
        # panel region: any vertex whose pelvis+skirt weight >= 0.45 below the hips
        jp = jn.index('Bip01 Pelvis')
        wc = np.where((J == jp) | (J == sk), W, 0).sum(1)
        for y0 in np.arange(0.1, 1.0, 0.1):
            b = (X[:, 1] >= y0) & (X[:, 1] < y0 + 0.1) & (wc > 0.05)
            if not b.any(): continue
            comp = {}
            for i in np.where(b)[0]:
                for k in range(4):
                    if W[i, k] > 0.01: comp[jn[J[i, k]]] = comp.get(jn[J[i, k]], 0) + W[i, k]
            tot = sum(comp.values())
            print(f'  y {y0:.1f}: n {b.sum():4d} ' + ', '.join(f'{k} {v / tot:.2f}' for k, v in sorted(comp.items(), key=lambda kv: -kv[1])[:6]))
