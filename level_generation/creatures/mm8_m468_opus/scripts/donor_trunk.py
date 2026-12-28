"""donor_trunk.py key[:m] ...: turn (+ his left), bow (+ forward), tilt of a donor's hips and chest against its first frame, and the hips' path, degrees and cm"""
import sys, json, numpy as np, rt
from scipy.spatial.transform import Rotation as Ro
r = rt.Rig('work/rig.npz'); K = json.loads((rt.P / 'work/donor_clips.json').read_text()); D = {}
for a in sys.argv[1:]:
    k, *m = a.split(':'); n, c = K[k]; D[n] = D.get(n) or rt.Donor(r, n); R, root, t = D[n].get(c, mirror=bool(m)); print(a, 'frames', len(t))
    for j in ('B_Pelvis', 'B_Spine2', 'B_Head'):
        E = R[:, r.ix[j]] @ R[0, r.ix[j]].T; e = np.degrees(Ro.from_matrix(E).as_euler('zxy')).round().astype(int); print(' ', j, 'turn', e[::2, 0].tolist(), '\n     bow', e[::2, 1].tolist(), '\n     tilt', e[::2, 2].tolist())
    print('  hips cm x', (1e2 * (root - root[0]))[::2, 0].round().astype(int).tolist(), 'y', (1e2 * (root - root[0]))[::2, 1].round().astype(int).tolist(), 'z', (1e2 * (root - root[0]))[::2, 2].round().astype(int).tolist())
