"""Head turns as the game makes them (ActorModelAim.h: neck and head take half of the turn each), on the first standing frame. Writes work/look.npz (clip Look),
which strip.py reads beside clips.npz. Frames: 0,0  45,0  -45,0  45,-25  -45,-25  45,25  -45,25  0,-25  0,25 (yaw, pitch in degrees)."""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; par = g['parent']; B, BR = g['pos'], g['R']; TURNS = [(0, 0), (45, 0), (-45, 0), (45, -25), (-45, -25), (45, 25), (-45, 25), (0, -25), (0, 25)]
R0, p0 = c['Standing|R'][0], c['Standing|p'][0]; out = ([], [])
for yaw, pitch in TURNS:
    q = Ro.from_euler('z', yaw, degrees=True) * Ro.from_euler('x', pitch, degrees=True); half = Ro.from_rotvec(q.as_rotvec() / 2); R, p = R0.copy(), p0.copy(); acc = [Ro.identity()] * len(N)
    for i, n in enumerate(N):
        a = acc[par[i]] if par[i] >= 0 else Ro.identity(); acc[i] = half * a if n in ('B_Neck', 'B_Head') else a; R[i] = acc[i].as_matrix() @ R0[i]
        if par[i] >= 0: p[i] = p[par[i]] + acc[par[i]].apply(p0[i] - p0[par[i]])
    out[0].append(R); out[1].append(p)
np.savez(P / 'work/look.npz', **{'Look|R': np.array(out[0]), 'Look|p': np.array(out[1])})
