import sys; A = sys.argv[1:]; sys.argv[1:] = []
from anim import *
d = np.load(A[0] if A else P / 'work/clips.npz'); R, p = d['Attack|R'], d['Attack|p']; S, E, H = (p[:, ix['B_R_' + x]] for x in ('UpperArm', 'Forearm', 'Hand')); po = E - S; dd = unit(H - S); po = unit(po - dd * (po * dd).sum(1)[:, None]); bk, sd, ro = bend_of(R, 'R'); KR, Kp = d['Attack|KR'], d['Attack|Kp']; SP = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T
print('hold', d['Attack|hold'], 'S-H reach', LEN('B_R_Forearm') + LEN('B_R_Hand'))
for f in range(20, 39): print(f, 'S', (S[f]*100).round().astype(int), 'E', (E[f]*100).round().astype(int), 'H', (H[f]*100).round().astype(int), 'dist %.0f' % (100*np.linalg.norm(H[f]-S[f])), 'elbow dir', po[f].round(2), 'wrist', bk[f].round(), sd[f].round(), ro[f].round(), 'knife x', KR[f][:, 0].round(2), 'y', KR[f][:, 1].round(2), 'p', (Kp[f]*100).round().astype(int))
