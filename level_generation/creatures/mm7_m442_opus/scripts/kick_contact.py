"""Contact frame of Kick: greatest forward reach of the toe, its speed and height."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; R, p = c['Kick|R'], c['Kick|p']; n = len(R)
for s in 'LR':
    i = NM.index(f'B_{s}_Toe0'); q = p[:, i]; r = np.linalg.norm((q - p[:, NM.index('B_Pelvis')])[:, :2], axis=1); v = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1) * 30]; f = int(np.argmin(q[:, 1])); print(s, 'reach fwd', (-q[:, 1]).round(2).tolist(), 'speed', v.round(1).tolist(), 'z', q[:, 2].round(2).tolist()); print(s, 'peak reach frame', f, 's', round(f / 30, 3), 'of', round((n - 1) / 30, 3), 'reach m', round(-q[f, 1], 2), 'height', round(q[f, 2], 2), 'fastest', int(v.argmax()), v.max().round(1))
