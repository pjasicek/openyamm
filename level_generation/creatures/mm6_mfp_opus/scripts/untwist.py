"""untwist.py: last step of Death (after cloth.py and merge_clips.py). Where the knees fold the cloth, single skirt bones spun up to 177 degrees round their own length between two frames and the hem corner flicked over. Each bone keeps its place and direction; its spin is smoothed over time.
work/clips.npz, changed in place; the state before is kept once in work/clips_before_untwist.npz."""
import shutil, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; A, B = P / 'work/clips.npz', P / 'work/clips_before_untwist.npz'
if not B.exists(): shutil.copy2(A, B)
d = dict(np.load(B)); g = np.load(P / 'work/frozen/rig.npz'); N = [str(x) for x in g['names']]; R = d['Death|R'].copy(); n = len(R); SG = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
win = np.clip((np.arange(n) - 10) / 4, 0, 1) * np.clip((40 - np.arange(n)) / 6, 0, 1); un = lambda v: v / np.linalg.norm(v)
def least(a, b): c = np.cross(a, b); return Ro.from_quat([*c, 1 + a @ b]).as_matrix() if a @ b > -.9999 else Ro.from_rotvec(np.pi * un(np.cross(a, [1, .3, .2]))).as_matrix()
def turn(X): return np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', X[1:], X[:-1]) - 1) / 2, -1, 1)))
for c in 'ABCDEFGHIJKL':
    for k in range(1, 5):
        j = N.index(f'B_Skirt{c}{k}'); a0 = un(g['pos'][N.index(f'B_Skirt{c}{k + 1}')] - g['pos'][j]) if k < 4 else a0; X = R[:, j]; t0 = turn(X).max(); M = X @ g['R'][j].T; dr = M @ a0; T = [M[0]]; th = [0.]
        for f in range(1, n): T.append(least(dr[f - 1], dr[f]) @ T[-1]); v = Ro.from_matrix(M[f] @ T[-1].T).as_rotvec(); th.append(float(v @ dr[f]))
        th = np.unwrap(th); ts = th * (1 - win) + gaussian_filter1d(th, SG, mode='nearest') * win; M2 = np.array([Ro.from_rotvec(dr[f] * ts[f]).as_matrix() @ T[f] for f in range(n)]); assert np.abs(M2 @ a0 - dr).max() < 1e-6; R[:, j] = M2 @ g['R'][j]
        if t0 > 45: print(f'{c}{k}: largest turn between frames {t0:.0f} -> {turn(R[:, j]).max():.0f} degrees')
d['Death|R'] = R; np.savez(P / 'work/tmp/clips_new.npz', **d); (P / 'work/tmp/clips_new.npz').replace(A); print('WROTE', A)
