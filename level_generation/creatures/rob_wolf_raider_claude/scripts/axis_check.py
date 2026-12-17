"""Axis sanity for the retarget: carry blade, wolf head direction, rider hand/shoulder in the rig and the source's
first frame (which way the source faces, where its right arm is). Usage: python3 axis_check.py <src npz> <clip>"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402

R = F.Rig()
P = R.fk(R.rest.copy(), R.carry)
I = R.i
print('carry blade', np.round(P[I('Sword')][:3, :3][:, 1], 2))
print('neck-tail (wolf forward)', np.round(R.rest[I('Bone26')][:3, 3] - R.rest[I('Bone33')][:3, 3], 2))
print('R shoulder', np.round(P[I('B_R_UpperArm')][:3, 3], 2), 'L shoulder', np.round(P[I('B_L_UpperArm')][:3, 3], 2))
print('R hand', np.round(P[I('B_R_Hand')][:3, 3], 2), 'head', np.round(P[I('B_Head')][:3, 3], 2))
S = np.load(sys.argv[1])
nm = [str(x) for x in S['names']]
H = S['H_' + sys.argv[2]]
for b in ('B_R_UpperArm', 'B_L_UpperArm', 'B_R_Hand', 'B_Head', 'B_R_Foot', 'B_R_Toe0'):
    print('src f0', b, np.round(H[0, nm.index(b)], 2))
