#!/usr/bin/env python3
"""Per-face keep / group sets on the installed Beholder Bat LOD0 (one primitive) for mpqem.py: work/glb_sets_<tag>.npz.
Parts are the connected pieces of the hand build (build_model.py): cap 3,248, big eye 2,976, membranes 2 x 912, small eye 720,
lids 640, curls 2 x 296, knuckle balls 12 x 120, bone tubes 12 x 96.
- exact: the big eye's pupil, iris and limbal ring (every face with a corner within IRIS_DEG of the pupil axis, eye centre to
  Socket_Pupil, rest pose; the limbal ring ends at 32 deg), the small eye's front (faces within TOP_DEG of the axis from its
  centre to Socket_TopEye: iris and highlight), the lids;
- group 0 cap outer shell (dome, lumps, rolled rim), 1 big-eye sclera, 2 cap inner shell (faces within INNER m of the eye
  surface whose normals point at the eye centre), 3 small-eye back, 4 knuckle balls, 5 bone tubes, 6 membranes, 7 curls.
Usage: sets_bbat.py <tag>"""
import os, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb  # noqa: E402
from cfg import SRC, NODE, HERE  # noqa: E402
E = lambda k, d: os.environ.get(k, d)
IRIS_DEG = float(E('IRIS_DEG', '36')); TOP_DEG = float(E('TOP_DEG', '75')); INNER = float(E('INNER', '0.012'))
tag = sys.argv[1]
doc, b = gb.read(SRC); node = next(n for n in doc['nodes'] if n.get('name') == NODE and 'mesh' in n)
joints = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
pr = gb.prims(doc, b, node['mesh'])[0]
P, T, J, W = pr['POSITION'].astype(float), pr['T'], pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float)
key = np.round(P, 6); _, wv = np.unique(key, axis=0, return_inverse=True); wv = wv.ravel(); FT = wv[T]; nW = wv.max() + 1
r = np.r_[FT[:, 0], FT[:, 1], FT[:, 2]]; c = np.r_[FT[:, 1], FT[:, 2], FT[:, 0]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nW, nW)), directed=False); fl = lab[FT[:, 0]]
cnt = np.bincount(fl)
fw = np.zeros((len(T), len(joints)))
for k in range(3):
    for q in range(4):
        np.add.at(fw, (np.arange(len(T)), J[T[:, k], q]), W[T[:, k], q])
fw /= 3
size = cnt[fl]; eyej = joints.index('Eye')
eye = fw[:, eyej] > 0.5
memb = size == 912; smalleye = size == 720; lids = size == 640; curl = size == 296; ball = size == 120; tube = size == 96
cap = size == 3248
assert (eye | memb | smalleye | lids | curl | ball | tube | cap).all() and eye.sum() == 2976

def world(name):
    n = next(i for i, x in enumerate(doc['nodes']) if x.get('name') == name)
    sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
    from glb_pose import Glb, Model
    m = Model(Glb(str(SRC))); return m.world({})[n][:3, 3]

C0 = world('Eye'); pupil = world('Socket_Pupil'); ax = (pupil - C0) / np.linalg.norm(pupil - C0); R = np.linalg.norm(pupil - C0)
def ang(X, c0, a):
    v = X - c0; return np.degrees(np.arccos(np.clip((v / np.linalg.norm(v, axis=-1, keepdims=True)) @ a, -1, 1)))
corner = ang(P[T], C0, ax)                       # (f, 3)
iris = eye & (corner.min(1) < IRIS_DEG)
top = world('Socket_TopEye'); sv = P[T[smalleye]].reshape(-1, 3); c1 = sv.mean(0)
c1 = (sv.max(0) + sv.min(0)) / 2; a1 = (top - c1) / np.linalg.norm(top - c1)
small_front = smalleye & (ang(P[T], c1, a1).min(1) < TOP_DEG)
# cap inner shell: centroid within INNER of the eye surface and normal toward the eye centre
cen = P[T].mean(1); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
dc = np.linalg.norm(cen - C0, axis=1); inward = ((C0 - cen) * n).sum(1) > 0
inner = cap & (dc < R + INNER) & inward
keep = iris | small_front | lids
group = np.zeros(len(T), int)
group[eye & ~iris] = 1; group[inner] = 2; group[smalleye & ~small_front] = 3; group[ball] = 4; group[tube] = 5
group[memb] = 6; group[curl] = 7
names = {0: 'cap outer', 1: 'eye sclera', 2: 'cap inner', 3: 'small eye back', 4: 'balls', 5: 'tubes', 6: 'membranes', 7: 'curls'}
print(f'eye centre {C0.round(4)}, radius {R:.4f}, small eye centre {c1.round(4)}')
print(f'exact: iris {int(iris.sum())} (< {IRIS_DEG} deg), small eye front {int(small_front.sum())}, lids {int(lids.sum())}')
for g, nm in names.items():
    print(f'  group {g} {nm}: free {int(((group == g) & ~keep).sum())}')
print(f'protected share {keep.sum() / len(keep) * 100:.1f} % ({int(keep.sum())} of {len(keep)})')
np.savez(HERE / 'work' / f'glb_sets_{tag}.npz', keep=keep, group=group, lining=np.zeros(len(T), bool), lined=np.zeros(len(T), bool),
         iris=iris, small_front=small_front, lids=lids, inner=inner, memb=memb, curl=curl, ball=ball, tube=tube, eye=eye, cap=cap,
         smalleye=smalleye)
