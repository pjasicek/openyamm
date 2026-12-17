"""Joint estimates for fit_wi.json: the EBORA donor's joints (rest, Blender frame) beside section centres of the cleaned
witch (skin part 1 only): the -x arm sliced along x (centre and size per slab), the -x leg sliced along z.
Args: <clean npz> <ebora glb>"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

D = np.load(sys.argv[1]); co, lab = D['co'], D['lab']
m = Model(Glb(sys.argv[2])); W0 = m.world({})
names = [n.get('name') for n in m.glb.json['nodes']]
J = {n: W0[i][:3, 3] for i, n in enumerate(names) if n}
J = {k: np.array([v[0], -v[2], v[1]]) for k, v in J.items()}
for k in ['Bip01 Pelvis', 'Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Spine3', 'Bip01 Neck', 'Bip01 Head',
          'Bip01 L Clavicle', 'Bip01 L UpperArm', 'Bip01 L Forearm', 'Bip01 L Hand', 'Bip01 L Finger2',
          'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot', 'Bip01 L Toe0']:
    if k in J:
        print('EBORA %-18s' % k, J[k].round(3).tolist())
sk = co[lab == 1]
arm = sk[(sk[:, 0] < -0.12) & (sk[:, 2] > 0.1)]
print('ARM slabs (x: centre y z, extent z)')
for x0 in np.arange(-0.14, -0.48, -0.02):
    q = arm[np.abs(arm[:, 0] - x0) < 0.01]
    if len(q) > 3:
        print('  x %.2f n %3d centre y %.3f z %.3f  z %.3f..%.3f y %.3f..%.3f' % (
            x0, len(q), q[:, 1].mean(), q[:, 2].mean(), q[:, 2].min(), q[:, 2].max(), q[:, 1].min(), q[:, 1].max()))
leg = sk[(sk[:, 0] < -0.005) & (sk[:, 2] < 0.15) & (sk[:, 0] > -0.2)]
print('LEG slabs (z: centre x y, width x)')
for z0 in np.arange(0.12, -0.83, -0.04):
    q = leg[np.abs(leg[:, 2] - z0) < 0.015]
    if len(q) > 3:
        print('  z %.2f n %3d centre x %.3f y %.3f  x %.3f..%.3f y %.3f..%.3f' % (
            z0, len(q), q[:, 0].mean(), q[:, 1].mean(), q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))
foot = sk[(sk[:, 0] < 0) & (sk[:, 2] < -0.7)]
print('FOOT min y (toe) %.3f at' % foot[:, 1].min(), foot[np.argmin(foot[:, 1])].round(3).tolist(),
      'max y (heel) %.3f' % foot[:, 1].max(), 'floor %.3f' % foot[:, 2].min())
