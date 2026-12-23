#!/usr/bin/env python3
"""mesh_gate.py <ref.glb> <new.glb> : per mesh: skin weights sum to one, NaN, zero normals, zero-area faces, faces whose winding is against their vertex normals (compared with the reference), bounds in the
rest pose against the reference, lowest point in Standing, Walking and Dead."""
import sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parent)); from skin import load, acc, pose, posed
R = {}
for f in sys.argv[1:3]:
    d, B = load(f)
    for m in d['meshes']:
        bad = nan = zero = flat = against = n = 0; lo, hi = np.full(3, 9.), np.full(3, -9.)
        for p in m['primitives']:
            A = {k: acc(d, B, i).astype(float) for k, i in p['attributes'].items()}; X, N = A['POSITION'], A['NORMAL']; F = acc(d, B, p['indices']).reshape(-1, 3).astype(int); w = sum(A[k].sum(1) / {5126: 1, 5121: 255, 5123: 65535}[d['accessors'][p['attributes'][k]]['componentType']] for k in A if k.startswith('WEIGHTS')); bad += int((np.abs(w - 1) > 2e-3).sum()); nan += sum(int(np.isnan(a).sum()) for a in A.values()); zero += int((np.linalg.norm(N, axis=1) < .5).sum())
            g = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); a = np.linalg.norm(g, axis=1); flat += int((a < 1e-10).sum()); against += int(((g * N[F].sum(1)).sum(1) < -.3 * a * 3)[a > 1e-10].sum()); n += len(F); lo, hi = np.minimum(lo, X.min(0)), np.maximum(hi, X.max(0))
        low = [round(1000 * float(min(q[0][:, 1].min() for q in posed(d, B, m, pose(d, B, c, t))))) for c, t in (('Standing', 1.35), ('Walking', .27), ('Dead', 1.))]; R.setdefault(m['name'], []).append((n, bad, nan, zero, flat, against, lo.round(3).tolist(), hi.round(3).tolist(), low))
for k, v in R.items():
    for t, x in zip(('old', 'new'), v): print(f'{k:18s} {t} {x[0]:6d} tris | weights off {x[1]} NaN {x[2]} zero normals {x[3]} zero area {x[4]} winding against normal {x[5]} | bounds {x[6]} {x[7]} | lowest mm Standing/Walking/Dead {x[8]}')
