"""numbers.py <rig> <bill> <clips.npz> [clip]: per frame the place of the hook, the shaft's aim, speeds in body heights a second (1.74 m), turns, distances of hands and forearms from the head, wrist bend"""
from kit import *
np.set_printoptions(linewidth=250, suppress=True)
b, bl, cl = Rig(sys.argv[1]), Rig(sys.argv[2]), clips(sys.argv[3]); c = sys.argv[4] if len(sys.argv) > 4 else 'Attack'; r, p = cl[c]; I = b.i; H = 1.74; tipv = bl.v[bl.v[:, 0].argmax()]; sw = I['Sword']; tip = p[:, sw] + r[:, sw] @ tipv; ax = r[:, sw, :, 0]; n = len(r); sp = lambda q: np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1)] * 30 / H
from scipy.spatial.transform import Rotation as Ro
ang = lambda j: np.r_[0, np.degrees(Ro.from_matrix(r[1:, I[j]] @ r[:-1, I[j]].transpose(0, 2, 1)).magnitude()) * 30]
yaw = lambda j: np.degrees(np.arctan2(r[:, I[j], 1, 0], r[:, I[j], 0, 0])); hd = p[:, I['B_Head']] + r[:, I['B_Head']] @ [0, -.03, .09]
def near(a, b_, q): u = b_ - a; t = np.clip(((q - a) * u).sum(1) / (u * u).sum(1), 0, 1); return np.linalg.norm(a + u * t[:, None] - q, axis=1)
print('fr   t   tip x     y     z  | aim az  up | tip   Lh   Rh v | pelv chest yaw | head-fore L  R | bend L  R | elbow over shoulder L R')
W = {}
for k, s in (('L', 1), ('R', -1)):
    e, h = p[:, I[f'B_{k}_Forearm']], p[:, I[f'B_{k}_Hand']]; f = (h - e) / np.linalg.norm(h - e, axis=1)[:, None]; W[k] = (near(e, h + r[:, I[f'B_{k}_Hand']] @ [0, .096, -.03 * s], hd), np.degrees(np.arccos((f * r[:, I[f'B_{k}_Hand'], :, 1]).sum(1).clip(-1, 1))), (e - p[:, I[f'B_{k}_UpperArm']])[:, 2])
for i in range(n): print(f'{i:2d} {i / 30:.2f}', tip[i].round(2), '|', f'{np.degrees(np.arctan2(ax[i, 0], -ax[i, 1])):5.0f} {np.degrees(np.arcsin(ax[i, 2])):4.0f}', '|', f'{sp(tip)[i]:4.1f} {sp(p[:, I["B_L_Hand"]])[i]:4.1f} {sp(p[:, I["B_R_Hand"]])[i]:4.1f}', '|', f'{yaw("B_Pelvis")[i]:4.0f} {yaw("B_Spine2")[i]:4.0f}', '|', f'{W["L"][0][i]:.2f} {W["R"][0][i]:.2f}', '|', f'{W["L"][1][i]:3.0f} {W["R"][1][i]:3.0f}', '|', f'{W["L"][2][i]:.2f} {W["R"][2][i]:.2f}')
for j in ('B_Pelvis', 'B_Spine2', 'B_L_UpperArm', 'B_R_UpperArm', 'Sword'): a = ang(j); q = a[12:30]; print(j, 'fastest', round(a[14:28].max()), 'deg/s at frame', 14 + a[14:28].argmax())
print('tip fastest', sp(tip).max().round(1), 'at frame', sp(tip).argmax())
