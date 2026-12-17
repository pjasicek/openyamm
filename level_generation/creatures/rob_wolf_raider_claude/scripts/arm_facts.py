"""Right-arm facts for authoring the swing: segment lengths, carry joint positions in the rider frame (r right, f
forward, u up from the right shoulder), the blade against the forearm at carry and at bind, the hand-frame axes the
wrist would turn about, helmet top and wolf head at the bite. Usage: python3 attack_facts... (RIG_DUMP env)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402

R = F.Rig()
I = R.i
B = np.diag([-1.0, -1.0, 1.0])        # rider frame (X left, -Y fwd, Z up) -> (r, f, u)
for lab, wolf, basis in (('bind', R.rest.copy(), R.carry), ):
    P = R.fk(wolf, basis)
    Rf = P[I('B_Rider')][:3, :3] @ R.rest[I('B_Rider')][:3, :3].T
    S = P[I('B_R_UpperArm')][:3, 3]
    loc = lambda p: np.round(B @ Rf.T @ (p - S), 3)  # noqa: E731
    for b in ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_Head', 'B_Neck', 'B_L_UpperArm', 'B_Spine2', 'B_Pelvis',
              'B_R_Thigh', 'B_R_Calf'):
        print(lab, b, loc(P[I(b)][:3, 3]))
    fa = P[I('B_R_Hand')][:3, 3] - P[I('B_R_Forearm')][:3, 3]
    print('L1 L2', np.round(np.linalg.norm(P[I('B_R_Forearm')][:3, 3] - S), 3), np.round(np.linalg.norm(fa), 3))
    bl = P[I('Sword')][:3, :3][:, 1]
    print('carry blade (r,f,u)', np.round(B @ Rf.T @ bl, 2), 'blade-forearm deg',
          round(float(np.degrees(np.arccos(fa @ bl / np.linalg.norm(fa)))), 1))
    Rh = P[I('B_R_Hand')][:3, :3]
    for k in range(3):
        print('hand axis', 'xyz'[k], np.round(B @ Rf.T @ Rh[:, k], 2), 'vs blade deg',
              round(float(np.degrees(np.arccos(Rh[:, k] @ bl))), 1))
    print('sword origin from hand head (hand frame)', np.round(Rh.T @ (P[I('Sword')][:3, 3] - P[I('B_R_Hand')][:3, 3]), 3))
    V = R.skin(P)
    hv = np.nonzero((R.group == 3) & (R.W[:, I('B_Head')] > 0.9))[0]
    print('helmet top (r,f,u)', loc(V[hv][V[hv][:, 2].argmax()]))
    rid = np.nonzero(R.group == 3)[0]
    print('rider extent r', np.round((B @ Rf.T @ (V[rid] - S).T)[0].min(), 2), np.round((B @ Rf.T @ (V[rid] - S).T)[0].max(), 2))
f = int(round(0.414 * R.fps))
wolf = R.wolf_pose('AttackMelee', f)
P = R.fk(wolf, R.carry)
Rf = P[I('B_Rider')][:3, :3] @ R.rest[I('B_Rider')][:3, :3].T
S = P[I('B_R_UpperArm')][:3, 3]
V = R.skin(P)
wv = np.nonzero(R.group == 0)[0]
X = (B @ Rf.T @ (V[wv] - S).T).T
front = X[X[:, 1] > 0.6]
print('wolf at bite, ahead of the shoulder: r range', np.round(front[:, 0].min(), 2), np.round(front[:, 0].max(), 2),
      'u range', np.round(front[:, 2].min(), 2), np.round(front[:, 2].max(), 2), 'f max', np.round(front[:, 1].max(), 2))
for fr in (0.6, 1.0, 1.4, 1.8):
    sl = X[(X[:, 1] > fr - 0.2) & (X[:, 1] < fr + 0.2)]
    if len(sl):
        print(f' f~{fr}: r max {sl[:, 0].max():.2f}, u max {sl[:, 2].max():.2f}, u min {sl[:, 2].min():.2f}')
