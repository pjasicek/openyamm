"""sway.py [clips.npz ...]: where the head's sideways travel and tilt of a gait come from, joint by joint (clips.npz of this project; x sideways, y back, z up)."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}; J = ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head')
for f in sys.argv[1:] or [P / 'work/clips.npz']:
    d = np.load(f)
    for c in ('Walking', 'Jog'):
        R, p = d[c + '|R'], d[c + '|p']; H = p[:, ix['B_Head'], 2].mean(); print(Path(f).parent.name, c, 'head height', H.round(3))
        for j in J:
            q = p[:, ix[j]]; A = np.einsum('nij,kj->nik', R[:, ix[j]], g['R'][ix[j]]); a = np.degrees(np.c_[np.arctan2(A[:, 2, 1], A[:, 2, 2]), np.arctan2(-A[:, 2, 0], np.hypot(A[:, 0, 0], A[:, 1, 0])), np.arctan2(A[:, 1, 0], A[:, 0, 0])]); r = np.ptp(q, 0) / H * 100
            print(f'  {j:10} side {r[0]:4.1f} fwd {r[1]:4.1f} up {r[2]:4.1f} | nod {np.ptp(a[:, 0]):5.1f} tilt {np.ptp(a[:, 1]):5.1f} (mean {a[:, 1].mean():5.1f}) turn {np.ptp(a[:, 2]):5.1f} (mean {a[:, 2].mean():5.1f})')
        print('  head side per frame, % ', ((p[:-1, ix['B_Head'], 0] - p[:-1, ix['B_Head'], 0].mean()) / H * 100).round(1)[:20])
