"""One-frame jumps, blade against body, wrist range and foot tilt for every clip (from work/clips.npz)."""
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = [str(x) for x in g['parts']]; V, W = g['v'], g['w']; part = np.array(PT)[g['part']]
legs = np.isin(part, ('Trousers', 'Boot.L', 'Boot.R', 'Boot.L_cuff', 'Boot.R_cuff')); torso = np.isin(part, ('Shirt', 'Skin', 'Scarf', 'Sash')) & (W[:, [ix[x] for x in N if '_R_' in x or x == 'Sword']].sum(1) < .3); body = legs | torso; blade = np.array([[x * .0, y, 0] for x in (0,) for y in np.linspace(.09, .80, 40)])
for k in sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); dmin = 9; where = ''
    ang = np.array([np.degrees(Ro.from_matrix(R[1:, j] @ R[:-1, j].transpose(0, 2, 1)).magnitude()) for j in range(len(N))]).T; acc = np.abs(np.diff(ang, axis=0)); j = np.unravel_index(acc.argmax(), acc.shape) if len(acc) else (0, 0)
    rel = R[:, ix['B_R_Forearm']].transpose(0, 2, 1) @ R[:, ix['B_R_Hand']]; ref = g['R'][ix['B_R_Forearm']].T @ g['R'][ix['B_R_Hand']]; q = Ro.from_matrix(ref.T @ rel); swing = np.degrees(np.arccos(np.clip(np.einsum('fi,i->f', rel[:, :, 0], ref[:, 0]), -1, 1)))
    el = {s: 180 - np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', R[:, ix[f'B_{s}_UpperArm']][:, :, 0], R[:, ix[f'B_{s}_Forearm']][:, :, 0]), -1, 1))) for s in 'LR'}
    for f in range(0, len(R), 2):
        S = np.einsum('vj,jab,vb->va', W[body], A[f], V[body], optimize=True) + W[body] @ t[f]; b = blade @ R[f, ix['Sword']].T + p[f, ix['Sword']]; d, i = cKDTree(S).query(b); m = d.argmin()
        if d[m] < dmin: dmin = d[m]; where = f'{f / 30:.2f}s {part[body][i[m]]} at {blade[m][1]:.2f} m of the blade'
    print(f'{k:9s} wrist bend {swing.max():4.0f} deg | elbow min L {el["L"].min():.0f} R {el["R"].min():.0f} | biggest change of speed {acc.max() if len(acc) else 0:4.0f} deg/frame {N[j[1]]} f{j[0]} | blade nearest {dmin * 1000:4.0f} mm {where}')
