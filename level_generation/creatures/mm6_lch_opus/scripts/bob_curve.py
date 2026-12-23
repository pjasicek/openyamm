"""bob_curve.py [clips.npz ...] : Walking and Running at 16 points of the loop, in cm and degrees: head and pelvis up and side, tilt (side), nod and turn of pelvis, chest and head about their means."""
import sys; import numpy as np; from pathlib import Path; from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}
for f in sys.argv[1:] or [P / 'work/clips.npz']:
    c = np.load(f); print(f)
    for clip in ('Walking', 'Running'):
        R, p = c[clip + '|R'].astype(float), c[clip + '|p'].astype(float); n = len(R) - 1; k = np.linspace(0, n, 17)[:-1]; at = lambda y: ' '.join(f'{v:6.1f}' for v in np.interp(k, np.arange(n + 1), y)); H = p[:, ix['B_Head'], 2].mean(); print(clip, 'frames', n, 'head height', round(H, 3))
        for j in ('B_Head', 'B_Pelvis'):
            for a, t in ((2, 'up'), (0, 'side')): y = p[:, ix[j], a] * 100; print(f'  {j:9}{t:5}{at(y - y[:-1].mean())}  travel {np.ptp(y):.1f} cm = {np.ptp(y) / H:.1f} %')
        for j in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Neck', 'B_Head'):
            q = Ro.from_matrix(R[:, ix[j]]); v = np.degrees((q * q[:-1].mean().inv()).as_rotvec()); print(f'  {j:9}', '  '.join(f'{t} {at(v[:, a])} ({np.ptp(v[:, a]):.1f})' if t == 'tilt' else f'{t} {np.ptp(v[:, a]):.1f}' for a, t in ((1, 'tilt'), (0, 'nod'), (2, 'turn'))))
        for s in 'LR': y = p[:, ix[f'B_{s}_Foot']] * 100; print(f'  foot {s}   up  {at(y[:, 2])}\n           fwd {at(-y[:, 1])}')
