"""Fixes v2, wolf body analysis (offline, numpy) on the diag dumps: topology of the wolf body (piece 1) at each stage
(raw, interior deleted, fitted, v1 rig), its boundary loops, and what the deleted faces were (under a flap, or
visible from outside), all in fit space (the global similarity applied). Prints and writes work/diag_v2/wolf_an.json.
Usage: python3 fixes_v2_wolf_an.py"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixes_v2_geo as G  # noqa: E402

N = HERE.parent
D = N / 'work' / 'diag_v2'
FS = np.load(D / 'fitstages.npz')
M = FS['M']
keep = np.load(D / 'keep.npz')
clean = np.load(D / 'clean.npz')
rig = np.load(D / 'rig_v1.npz')
to_fit = lambda X: X @ M[:3, :3].T + M[:3, 3]  # noqa: E731
Pk = to_fit(keep['co'])
Pc = FS['P_glob']
pk = G.polys(keep['loop_verts'], keep['loop_tot'])
pc = G.polys(clean['loop_verts'], clean['loop_tot'])
gk = np.array([keep['group'][p[0]] for p in pk])
gc = np.array([clean['group'][p[0]] for p in pc])
OUT = {}
for nm, plist, sel in (('raw', pk, gk == 0), ('clean', pc, gc == 0)):
    OUT[nm] = G.topo_counts(plist, sel)
    loops = G.boundary_loops(plist, sel)
    P = Pk if nm == 'raw' else Pc
    OUT[nm]['loops'] = sorted([{'n': len(lp), 'centre': np.round(P[lp].mean(0), 3).tolist(),
                                'span': np.round(np.ptp(P[lp], 0), 3).tolist()} for lp in loops],
                              key=lambda d: -d['n'])
pr = G.polys(rig['loop_verts'], rig['loop_tot'])
gr = np.array([rig['group'][p[0]] for p in pr])
OUT['v1'] = G.topo_counts(pr, gr == 0)
print('TOPO raw', {k: v for k, v in OUT['raw'].items() if k != 'loops'}, 'loops', len(OUT['raw']['loops']))
print('TOPO clean', {k: v for k, v in OUT['clean'].items() if k != 'loops'}, 'loops', len(OUT['clean']['loops']))
print('TOPO v1', OUT['v1'])
for nm in ('raw', 'clean'):
    for lp in OUT[nm]['loops'][:14]:
        print('LOOP', nm, lp)

# deleted faces: raw body faces whose vertex set is not a face of clean
kc = cKDTree(Pc)
d, idx = kc.query(Pk)
k2c = np.where(d < 1e-9, idx, -1)
cset = set(tuple(sorted(p.tolist())) for p, g in zip(pc, gc) if g == 0)
deleted = np.array([i for i, (p, g) in enumerate(zip(pk, gk)) if g == 0 and
                    (np.any(k2c[p] < 0) or tuple(sorted(k2c[p].tolist())) not in cset)])
print('DELETED faces', len(deleted))
Tk, own = G.tris_of(pk, gk == 0)
FN = G.face_normals(Pk, Tk)
cen = np.array([Pk[pk[i]].mean(0) for i in deleted])
nrm = np.array([FN[own == i].mean(0) for i in deleted])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
skip = [set(np.nonzero(own == i)[0].tolist()) for i in deleted]
up, _ = G.ray_hits(cen + nrm * 1e-4, nrm, Pk, Tk, skip=skip)
# visibility: 162 directions on the sphere; a face is seen from direction v when v . n > 0.05 and the ray toward v is
# free of every body face (the rider and tack left out)
rng = np.random.default_rng(3)
dirs = rng.normal(size=(400, 3))
dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
vis = np.zeros(len(deleted))
for j, i in enumerate(deleted):
    vv = dirs[dirs @ nrm[j] > 0.05]
    O = np.repeat(cen[j][None] + nrm[j] * 1e-4, len(vv), 0)
    t, _ = G.ray_hits(O, vv, Pk, Tk, skip=[skip[j]] * len(vv))
    vis[j] = float(np.isinf(t).mean())
# regions by position (fit space before the head ICP): x side, y along the body
reg = np.where(cen[:, 1] > 0.2, 'haunch', np.where(cen[:, 1] < -0.75, 'head', np.where(cen[:, 2] > 1.55, 'neck_top',
                                                                                     'neck_chest')))
OUT['deleted'] = {'faces': int(len(deleted)), 'under_flap_6cm': int((up < 0.06).sum()),
                  'visible_any': int((vis > 0).sum()), 'visible_over_2pct': int((vis > 0.02).sum())}
by = {}
for r in np.unique(reg):
    m = reg == r
    by[r] = {'faces': int(m.sum()), 'up_hit_median': round(float(np.median(np.minimum(up[m], 9))), 3),
             'under_flap_6cm': int((up[m] < 0.06).sum()), 'visible_any': int((vis[m] > 0).sum()),
             'visible_frac_max': round(float(vis[m].max()), 3), 'centre': np.round(cen[m].mean(0), 3).tolist()}
OUT['deleted_by_region'] = by
print('DELETED', OUT['deleted'])
for r, v in by.items():
    print('DELREG', r, v)
np.savez(D / 'deleted_faces.npz', keep_face=deleted, up=up, vis=vis, cen=cen, nrm=nrm)
json.dump(OUT, open(D / 'wolf_an.json', 'w'), indent=1)
