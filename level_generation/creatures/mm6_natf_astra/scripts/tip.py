"""Blade tip, hand and elbow angle through the attack, per key: metres, m/s."""
from stage import *
s = Stage(P / 'export/mm6_natf.glb', {'LeafShield': P / 'export/mm6_natf_shield_astra.glb', 'ForearmBlade': P / 'export/mm6_natf_blade_astra.glb'}).load('Attack')
X_ = [sample(s, t) for t in s.t]; g = lambda n: np.array([C @ a(n)[:3, 3] for a in X_]); T_, H_, E_, S_ = g('BladeTip'), g('B_R_Hand'), g('B_R_Forearm'), g('B_R_UpperArm'); v = np.r_[0, np.linalg.norm(np.diff(T_, axis=0), axis=1) * 30]; hv = np.r_[0, np.linalg.norm(np.diff(H_, axis=0), axis=1) * 30]
e = np.degrees(np.arccos(np.clip((un(E_ - S_) * un(H_ - E_)).sum(1), -1, 1)))
for i in range(len(s.t)): print(i, 'tip', T_[i].round(3), 'speed', v[i].round(1), 'hand', H_[i].round(2), hv[i].round(1), 'elbow bend', e[i].round())
