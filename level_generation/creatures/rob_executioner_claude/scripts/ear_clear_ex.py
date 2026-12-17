#!/usr/bin/env python3
"""Pointed-ear clearance (gltf venv; coordinator 2026-12-11: "recheck winding and head clearance" after the ear edit).
The ear vertices are the ones ears_ex.py moved (two head dumps of the blend, before and after, dump_head_ex.py),
found in the GLB's rest pose by position (Blender world -> glTF: x, z + lift, -y). Per clip at 48 fps: the deepest
ear vertex inside the rest of the body (every skinned face not on the head material: shoulders, spikes, arms,
hands; the arm-hand gate's inside test, a 45 deg cone, at most 6 cm), the nearest such face, and the lowest ear point
over the floor. Usage: ear_clear_ex.py <glb> <dump before npz> <dump after npz> [--json out] [--preview]
--preview: the GLB still has the old ears (built before the edit); the ear vertices are found at their old places
and posed at their new rest places on Xhead alone (ears_ex.py weights them wholly to it), a check before a rebuild."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from glb_pose import Glb, Model  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
out_json = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
if out_json in args: args.remove(out_json)
PREVIEW = '--preview' in sys.argv
glb, d0, d1 = args[:3]
A, B = np.load(d0)['P'], np.load(d1)['P']
moved = np.nonzero(np.linalg.norm(A - B, axis=1) > 1e-5)[0]
m = Model(Glb(glb)); doc = m.glb.json
P = m.primitives; mats = doc.get('materials', [])
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
rest = m.skinned_positions(m.world({}))
mesh0 = doc['meshes'][doc['nodes'][P[0]['node']]['mesh']]
mnames = [mats[pr['material']]['name'] for pr in mesh0['primitives'] if pr.get('mode', 4) == 4]
headk = [k for i, k in enumerate(USE) if 'Head' in mnames[i]]
if not headk:
    raise SystemExit('no head primitive found')
hk = headk[0]
# the GLB's rest pose vs the blend: match the head primitive to the edited dump by a rigid fit of all head vertices
H = rest[hk][0]
bl = B[np.unique(np.load(d1)['T'])]
G = np.c_[bl[:, 0], bl[:, 2], -bl[:, 1]]
off = np.median(H, 0) - np.median(G, 0)
tree = cKDTree(H)
S = A if PREVIEW else B
dist, idx = tree.query(np.c_[S[moved, 0], S[moved, 2], -S[moved, 1]] + off)
ok = dist < 0.01
ear = idx[ok]
new_rest = np.c_[B[moved, 0], B[moved, 2], -B[moved, 1]][ok] + off
jx = list(m.joints).index([n.get('name') for n in doc['nodes']].index('Xhead'))
others = [k for k in USE if k != hk]
tris, off2 = [], 0
starts = {}
for k in USE:
    starts[k] = off2; off2 += len(P[k]['positions'])
body_tris = np.concatenate([P[k]['triangles'] + starts[k] for k in others])
res = {}
for an in doc.get('animations', []):
    clip = an['name']; dur = m.clip_times(clip)[-1]
    worst, near, low = 0.0, 9.0, 9.0
    for t in np.arange(0, dur + 1e-6, 1 / 48):
        sp = m.skinned_positions(m.world(m.sample(clip, float(t))))
        X = np.concatenate([sp[k][0] for k in USE])
        if PREVIEW:
            Wm = m.world(m.sample(clip, float(t)))
            Mh = Wm[m.joints[jx]] @ m.inverse_binds[jx]
            e = new_rest @ Mh[:3, :3].T + Mh[:3, 3]
        else:
            e = sp[hk][0][ear]
        T = X[body_tris]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
        n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        tr = cKDTree((a + b + c) / 3); _, nb = tr.query(e, k=12)
        rp = np.repeat(e, nb.shape[1], 0)
        q, _ = closest_on_triangles(rp, a[nb.ravel()], b[nb.ravel()], c[nb.ravel()])
        dd = np.linalg.norm(rp - q, axis=1).reshape(nb.shape); best = dd.argmin(1); rows = np.arange(len(e))
        cp = q.reshape(*nb.shape, 3)[rows, best]; nn = n[nb[rows, best]]
        side = np.einsum('ij,ij->i', e - cp, nn); d = dd[rows, best]
        dep = np.where((side < 0) & (-side >= 0.7071 * d) & (d <= 0.06), -side, 0.0)
        worst = max(worst, float(dep.max())); near = min(near, float(d.min())); low = min(low, float(e[:, 1].min()))
    res[clip] = {'inside_cm': round(worst * 100, 1), 'nearest_body_cm': round(near * 100, 1), 'lowest_m': round(low, 3)}
    print(f"{clip:13s} ear inside body {res[clip]['inside_cm']:4.1f} cm  nearest body face {res[clip]['nearest_body_cm']:5.1f} cm"
          f"  lowest ear point {res[clip]['lowest_m']:.3f} m", flush=True)
print('EARCLEAR', len(ear), 'ear vertices; worst inside', max(r['inside_cm'] for r in res.values()), 'cm')
if out_json:
    json.dump({'ear_vertices': int(len(ear)), 'clips': res}, open(out_json, 'w'), indent=1)
