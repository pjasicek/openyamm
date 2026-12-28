"""Numbers of a donor clip on our body: donor_path.py key:clip[:m] -> per frame pelvis, chest turns and wrist places"""
import sys
from kit import *
for a in sys.argv[1:]:
    k, c, *m = a.split(':'); R, root, t = donor(r, k).get(c, mirror=bool(m)); p = r.fk(R, root); print(a)
    def eul(j): e = R[:, ix[j]] @ BR[ix[j]].T; f = -e[:, :, 1]; return np.degrees(np.arctan2(f[:, 0], -f[:, 1])), np.degrees(-np.arcsin(f[:, 2])), np.degrees(np.arcsin(e[:, 2, 0]))
    P_, C_, H_ = eul('B_Pelvis'), eul('B_Spine2'), eul('B_Head'); v = lambda n: p[:, ix[n]]
    for i in range(len(t)): print(i, 'root', root[i].round(2), 'pel y%4.0f l%4.0f t%4.0f' % tuple(x[i] for x in P_), 'chest y%4.0f l%4.0f t%4.0f' % tuple(x[i] for x in C_), 'head y%4.0f l%4.0f' % (H_[0][i], H_[1][i]), 'R', v('B_R_Hand')[i].round(2), 'Rel', v('B_R_Forearm')[i].round(2), 'L', v('B_L_Hand')[i].round(2), 'Lel', v('B_L_Forearm')[i].round(2))
