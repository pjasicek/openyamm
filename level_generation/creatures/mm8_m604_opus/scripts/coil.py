"""coil.py <npz in work> : the load of the Attack, frames 8 to 34: tip speed, blade elevation, elbow opening, chest turn, clearance of the blade from head, body and mantle (mm, from work/clips.npz mantle joints as they are in the file)."""
import sys
from anim import *
import gearlib as SW, math
d = np.load(P / f'work/{sys.argv[1]}.npz'); R, p, t = d['Attack|R'], d['Attack|p'], d['Attack|s']; jt, js = ix['Socket_SwordTip'], ix['Sword']; tp = p[:, jt]; seg = np.linalg.norm(np.diff(tp, axis=0), axis=1) / np.diff(t)
b = unit(tp - p[:, js]); el = np.degrees(np.arcsin(b[:, 2])); az = np.degrees(np.arctan2(b[:, 0], -b[:, 1]))
S, E, H = p[:, ix['B_R_UpperArm']], p[:, ix['B_R_Forearm']], p[:, ix['B_R_Hand']]; eb = np.degrees(np.arccos(((unit(S - E)) * unit(H - E)).sum(1)))
C = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; ch = np.degrees(np.arctan2(C[:, 1, 0], C[:, 0, 0]))
X = r.skin(R, p); kind = {'head': ('Head', 'Hair'), 'body': ('Skin', 'Belt', 'Chain'), 'mantle': ('Mantle',)}
bl = np.linspace(.10, 1.0, 28); L_ = np.linalg.norm(tp[0] - p[0, js]); print('frame  t   tip m/s  elev  azim  elbow chest | clear mm head body mantle')
from scipy.spatial import cKDTree
sel = {k: np.flatnonzero(np.isin(BASE, v)) for k, v in kind.items()}; arm_ = r.W[:, [i for i, x in enumerate(NM) if x.startswith('B_R_') and any(q in x for q in ('Arm', 'arm', 'Hand', 'Finger'))]].sum(1) > .4; sel['body'] = sel['body'][~arm_[sel['body']]]
for f in range(8, 36):
    q = p[f, js] + np.outer(bl * L_, b[f]); c = {k: cKDTree(X[f, i]).query(q)[0].min() * 1e3 for k, i in sel.items()}; print(f'{f:3d} {t[f]:.2f} {seg[f-1]:7.1f} {el[f]:7.0f} {az[f]:6.0f} {eb[f]:6.0f} {ch[f]:6.0f} |', *(f'{c[k]:6.0f}' for k in c))
