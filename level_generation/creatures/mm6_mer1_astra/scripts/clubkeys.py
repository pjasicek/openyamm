"""Final review 2, point 2: the club hangs on the pelvis in the skeleton. Between two keys it went straight while the hand went round: 74 mm beside the fist just before the hit. Here the club of Attack gets four keys a frame, each laid into the hand
as the game moves it between its own keys (linear way, normalised blend of the rotations). In the belt it stays with the pelvis. Writes work/club_keys.npz; accepted.py puts it into the GLB."""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
P = Path(__file__).resolve().parents[1]; SUB = 4; HELD = (2.75, 3.25, 39.75, 40.25)
def write(out, names, par, pos, role='Attack'):
    C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); ix = {k: i for i, k in enumerate(names)}; n = len(out[f'{role}_0']); t = np.arange((n - 1) * SUB + 1) / SUB; lo = np.minimum(t.astype(int), n - 2); a = (t - lo)[:, None]
    def at(k):                                             # local matrix at the times t, as the engine samples it
        i = ix[k]; p, q = out[f'{role}_{2 * i}'].astype(float), out[f'{role}_{2 * i + 1}'].astype(float); s = np.where((q[lo] * q[lo + 1]).sum(1) < 0, -1., 1.)[:, None]; Q = q[lo] * (1 - a) + q[lo + 1] * s * a; m = np.tile(np.eye(4), (len(t), 1, 1)); m[:, :3, 3] = p[lo] * (1 - a) + p[lo + 1] * a; m[:, :3, :3] = Rot.from_quat(Q / np.linalg.norm(Q, axis=1)[:, None]).as_matrix(); return m
    def world(k): return at(k) if par[k] is None else world(par[k]) @ at(k)
    H, B, K = world('R_Hand'), world(par['Club']), world('Club'); key = np.arange(n) * SUB; rel = np.linalg.inv(H[key]) @ K[key]; R = Rot.from_matrix(rel[:, :3, :3]); d = (R[1:] * R[:-1].inv()).as_rotvec(); r = Rot.from_rotvec(d[lo] * a) * R[lo]; g = np.tile(np.eye(4), (len(t), 1, 1)); g[:, :3, :3] = r.as_matrix(); g[:, :3, 3] = rel[lo, :3, 3] * (1 - a) + rel[lo + 1, :3, 3] * a; held = H @ g
    f = lambda x, u, v: (lambda y: y * y * (3 - 2 * y))(np.clip((x - u) / (v - u), 0, 1)); w = f(t, HELD[0], HELD[1]) * (1 - f(t, HELD[2], HELD[3])); w[key] = 1.; far = np.linalg.norm(held[:, :3, 3] - K[:, :3, 3], axis=1) * 1000
    m = K.copy(); m[:, :3, 3] += (held[:, :3, 3] - K[:, :3, 3]) * w[:, None]; dr = Rot.from_matrix(held[:, :3, :3] @ K[:, :3, :3].transpose(0, 2, 1)).as_rotvec(); m[:, :3, :3] = Rot.from_rotvec(dr * w[:, None]).as_matrix() @ K[:, :3, :3]
    l = np.linalg.inv(B) @ m; q = Rot.from_matrix(l[:, :3, :3]).as_quat()
    for i in range(1, len(q)): q[i] *= 1 if q[i] @ q[i - 1] >= 0 else -1
    np.savez(P / 'work/club_keys.npz', t=(t / 30).astype('f4'), translation=l[:, :3, 3].astype('f4'), rotation=q.astype('f4')); print('club keys', len(t), 'moved between the keys at most mm', (far * w).max().round(1), 'at frame', t[(far * w).argmax()])
