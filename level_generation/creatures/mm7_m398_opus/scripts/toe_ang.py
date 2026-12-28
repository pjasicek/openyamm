"""toe_ang.py: bend of the toe joint and tilt of the foot against its rest pose (degrees) per clip; + = toe up."""
from motion import *
c = np.load(P / 'work/clips.npz'); z = np.load(P / 'work/rig.npz', allow_pickle=True)
def ang(a, b): r = a @ np.swapaxes(b, -1, -2); return r
for n in ('Standing', 'Walking', 'Running', 'Attack', 'Fidget'):
    R = c[n + '|R']; o = []
    for s in 'LR':
        f, t = R[:, ix[f'B_{s}_Foot']], R[:, ix[f'B_{s}_Toe']]; r = np.swapaxes(f, -1, -2) @ t; r = r if abs(np.trace(r[0]) - 3) < 2.9 else r
        o.append((np.degrees(np.arccos(np.clip((np.trace(r, axis1=1, axis2=2) - 1) / 2, -1, 1))).round(0)[::max(1, len(r) // 8)], 'toe pointing', t[0, :, 0].round(2), 'foot', f[0, :, 0].round(2)))
    print(n, *o, sep='\n   ')
