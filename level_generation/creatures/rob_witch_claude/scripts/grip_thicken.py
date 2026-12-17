"""Thicken a held wand/staff (coordinator 2026-12-11: the handle deep in the palm, every finger curled round it at all
joints; the validated grip gate grip_audit_gate.py failed the index wrap at 74-83 deg on the 0.73 cm-radius wand: a
grafted female hand cannot curl every phalanx round a 1.5 cm rod, and fist_solve_rob.py stops each finger where its
first skin touches). The prop's vertices (dominant joint --joint, as add_wand.py / add_staff.py skin them, rigid)
are scaled away from the prop's own axis (PCA line of its bind-space vertices) by k(s), s = distance along the axis
from the joint origin (the fist centre): k for s <= --s1, easing to 1 at --s2 (the staff's orb keeps its size), 1 for
the whole prop when --s1 is not given... (default: k everywhere). Normals of the surface of revolution follow: the
radial part over the axial part grows by k. Run on the export, before prop_ref.py and the fist solve.
Usage: grip_thicken.py <in glb> <out glb> --joint Wand --k 1.6 [--s1 0.46 --s2 0.54]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--joint', required=True); ap.add_argument('--k', type=float, required=True)
ap.add_argument('--s1', type=float); ap.add_argument('--s2', type=float)
a = ap.parse_args()
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in m.joints]; jk = jn.index(a.joint)
IBM = m.inverse_binds[jk]; B = np.linalg.inv(IBM)
done = 0
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        J = g.accessor(at['JOINTS_0']).astype(int); Wt = g.accessor(at['WEIGHTS_0'])
        sel = J[np.arange(len(J)), Wt.argmax(1)] == jk
        if not sel.any(): continue
        X = g.accessor(at['POSITION']).astype(float); N = g.accessor(at['NORMAL']).astype(float)
        L = (np.c_[X[sel], np.ones(sel.sum())] @ IBM.T)[:, :3]          # bind (joint) space
        Ln = N[sel] @ IBM[:3, :3].T
        c = L.mean(0); ax = np.linalg.svd(L - c)[2][0]
        if abs(((L - 0) @ ax).min()) > abs(((L - 0) @ ax).max()): ax = -ax   # +axis toward the far (head) end
        s = L @ ax                                                           # from the joint origin
        base = c + np.outer((L - c) @ ax, ax)                                # foot on the PCA line
        rad = L - base
        if a.s1 is None:
            k = np.full(len(L), a.k)
        else:
            u = np.clip((s - a.s1) / (a.s2 - a.s1), 0, 1); k = a.k + (1 - a.k) * u * u * (3 - 2 * u)
        Lnew = base + rad * k[:, None]
        nax = (Ln @ ax)[:, None] * ax; nrad = Ln - nax
        Nn = nrad + nax / k[:, None]; Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
        Xn = X.copy(); Nw = N.copy()
        Xn[sel] = (np.c_[Lnew, np.ones(len(L))] @ B.T)[:, :3]
        Nw[sel] = Nn @ B[:3, :3].T; Nw[sel] /= np.linalg.norm(Nw[sel], axis=1, keepdims=True)
        at['POSITION'] = g.append_accessor(Xn.astype(np.float32), 'VEC3')
        at['NORMAL'] = g.append_accessor(Nw.astype(np.float32), 'VEC3')
        done += int(sel.sum())
        print(f'THICKEN {a.joint}: {int(sel.sum())} vertices, s {s.min():.3f}..{s.max():.3f}, k {k.min():.2f}..{k.max():.2f}, '
              f'grip radius {np.median(np.linalg.norm(rad[np.abs(s) < 0.03], axis=1)) * 100:.2f} -> '
              f'{np.median(np.linalg.norm(rad[np.abs(s) < 0.03] * k[np.abs(s) < 0.03, None], axis=1)) * 100:.2f} cm')
assert done, 'no prop vertices'
g.write(Path(a.dst))
