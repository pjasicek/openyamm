"""Per frame: hand steps (mm), hand and bow turns (degrees), wrist bends. jumps.py clip"""
import sys
from motion import *
c = np.load(P / 'work/clips.npz'); R, p = c[sys.argv[1] + '|R'], c[sys.argv[1] + '|p']; a = lambda x: np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).astype(int); st = lambda x: (np.linalg.norm(np.diff(p[:, ix[x]], axis=0), axis=1) * 1000).astype(int)
cols = {'RHmm': st('B_R_Hand'), 'RHdeg': a('B_R_Hand'), 'RFdeg': a('B_R_Forearm'), 'RUdeg': a('B_R_UpperArm'), 'RHsteps/fore': bend(R, 'R')[1:].astype(int), 'LHmm': st('B_L_Hand'), 'LHdeg': a('B_L_Hand'), 'Lbend': bend(R, 'L')[1:].astype(int), 'head': a('B_Head'), 'chest': a('B_Spine1'), 'tw': a('B_R_ForearmTwist'), 'Lfoot': st('B_L_Foot'), 'Rfoot': st('B_R_Foot'), 'Ltoe': a('B_L_Foot')}
print('t    ' + ' '.join(f'{k:>7.7}' for k in cols))
for f in range(len(R) - 1): print(f'{(f + 1) / 30:.2f} ' + ' '.join(f'{int(v[f]):7d}' for v in cols.values()))
