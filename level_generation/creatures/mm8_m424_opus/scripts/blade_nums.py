"""Numbers of the dagger path per frame of a clip: tip place and speed, how well the edge leads, wrist angles, hand turn per frame.
Run with claude_shared/gltf_venv: blade_nums.py Attack [Hit ...]."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}
D, H, F = ix['Dagger'], ix['B_R_Hand'], ix['B_R_Forearm']
for n in sys.argv[1:]:
    R, p = c[n + '|R'], c[n + '|p']; tip = p[:, D] + R[:, D] @ [0, .375, 0]; mid = p[:, D] + R[:, D] @ [0, .22, 0]
    v = np.gradient(mid, 1 / 30, axis=0); sp = np.linalg.norm(np.gradient(tip, 1 / 30, axis=0), axis=1); b = R[:, D][:, :, 1]; vp = v - (v * b).sum(1)[:, None] * b; vp /= np.maximum(np.linalg.norm(vp, axis=1), 1e-9)[:, None]
    ed = np.degrees(np.arccos(np.clip(np.abs((vp * R[:, D][:, :, 0]).sum(1)), 0, 1)))      # 0: the edge leads, 90: the flat
    q = np.einsum('nji,njk->nik', R[:, F], R[:, H]); wr = np.degrees(np.arccos(np.clip(q[:, 0, 0], -1, 1))); side = np.degrees(np.arcsin(np.clip(q[:, 2, 0], -1, 1)))
    turn = np.r_[0, np.degrees(np.linalg.norm((Ro.from_matrix(R[1:, H]) * Ro.from_matrix(R[:-1, H]).inv()).as_rotvec(), axis=1))]
    print(n, 'tip peak', round(sp.max(), 1), 'm/s at', round(sp.argmax() / 30, 2), 's; wrist max', round(wr.max()), 'sideways', round(np.abs(side).max()), 'hand turn max', round(turn.max()), 'deg/frame')
    if n == 'Attack': [print(f'{f / 30:.2f} tip', tip[f].round(2), 'speed', round(sp[f], 1), 'edge off', round(ed[f]), 'wrist', round(wr[f]), 'turn', round(turn[f])) for f in range(len(R))]
