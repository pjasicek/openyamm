"""Heights of elbow, wrist, knuckles, fingertips, knee and ankle in Standing 0 (mm above the floor and % of the body height) and the lengths between them. For the comparison with the native bitmap."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from pose import *
m = pose('Standing', 0); v = skin_pose(m); H = v[:, 2].max() - v[:, 2].min(); z0 = v[:, 2].min(); q = lambda k: m[k][:3, 3]
print('height', round(H, 1), 'floor', round(z0, 1))
for s in 'RL':
    k = f'B_{s}_'; palm = v[N == 'Palm' + s]; hand = palm[palm[:, 2] < q(k + 'Wrist')[2]]; boot = v[N == 'Boot' + s]
    rows = dict(shoulder=q(k + 'UpperArm'), elbow=q(k + 'Forearm'), wrist=q(k + 'Wrist'), hand_low=palm[palm[:, 2].argmin()], hip=q(k + 'Thigh'), knee=q(k + 'Calf'), ankle=q(k + 'Foot'))
    for n, p in rows.items(): print(s, f'{n:9s} x {p[0]:6.0f} y {p[1]:6.0f} height {p[2] - z0:6.0f} = {(p[2] - z0) / H * 100:5.1f} %')
    cuff = v[N == 'Rim' + s]; print(s, 'bracer rims', (np.sort(cuff[:, 2])[[0, -1]] - z0).round(), 'boot cuff', [round(float(x)) for x in (v[N == 'MailCuff'][:, 2].min() - z0, v[N == 'MailCuff'][:, 2].max() - z0)])
