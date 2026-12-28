"""Only the Attack of attack2.py into the finished clips (all others stay): body, roll of the forearm in thirds as in bodyfix.py, cloth joints carried until cloth2.py / strip3.py give them their motion. attack_in.py -> work/clips.npz"""
from anim import *
d = dict(np.load(P / 'work/clips.npz')); q = np.load(P / 'work/attack2.npz'); R, p = q['Attack|R'].copy(), q['Attack|p'].copy(); R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
for i, n in enumerate(NM):      # cloth: with its carrier, from the standing pose
    if n.startswith(('B_Mantle', 'B_Collar', 'B_Nape', 'B_Loin')): c = ix['B_Pelvis'] if 'Loin' in n else ix['B_Spine1']; A = R[:, c] @ R0[c].T; R[:, i] = A @ R0[i]; p[:, i] = p[:, c] + np.einsum('fab,b->fa', A, p0[i] - p0[c])
hd = ix['B_Head']; A = R[:, hd] @ R0[hd].T; J = [i for i, n in enumerate(NM) if n.startswith('B_Hair')]; w_ = 1 - np.maximum(1 - ss(0, 4, np.arange(len(R))), ss(len(R) - 6, len(R) - 1, np.arange(len(R))))      # hair: with the head, its loose ends late by a frame and a half, at most 9 degrees
late = np.stack([mix(A[np.maximum(np.arange(len(R)) - 1, 0)], A[np.maximum(np.arange(len(R)) - 2, 0)], np.full(len(R), .5))])[0]; v = (Ro.from_matrix(late) * Ro.from_matrix(A).inv()).as_rotvec(); v = gaussian_filter1d(v, 1., axis=0) * w_[:, None]; a = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, math.radians(9) / np.maximum(a, 1e-6))
for i in J:
    q_ = r.par[i]; lag = NM[q_].startswith('B_Hair') or not any(r.par[k] == i for k in J); B = (Ro.from_rotvec(v) * Ro.from_matrix(A)).as_matrix() if lag else A; R[:, i] = B @ R0[i]; p[:, i] = p[:, q_] + np.einsum('fab,b->fa', R[:, q_] @ R0[q_].T, p0[i] - p0[q_])
for s in 'LR':
    a = np.unwrap(np.radians(bend_of(R, s)[2])); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); f_ = ix[f'B_{s}_Forearm']
    for nm, k_ in ((f'B_{s}_ForearmTwist', 1 / 3), (f'B_{s}_ForearmTwist2', 2 / 3)): R[:, ix[nm]] = R[:, f_] @ rx(-k_ * a); p[:, ix[nm]] = p[:, f_] + np.einsum('fab,b->fa', R[:, f_], loc[ix[nm]])
X = r.skin(np.stack([R[0], R0]), np.stack([p[0], p0])); print('start against Standing mm', (np.linalg.norm(X[0] - X[1], axis=1).max() * 1e3).round(2)); X = r.skin(np.stack([R[-1], R0]), np.stack([p[-1], p0])); print('end mm', (np.linalg.norm(X[0] - X[1], axis=1).max() * 1e3).round(2))
d['Attack|R'], d['Attack|p'], d['Attack|s'] = R, p, q['Attack|s']; np.savez(P / 'work/clips.npz', **d); print({k[:-2]: len(d[k]) for k in d if k.endswith('|R')}, [k for k in d if k.startswith('Attack')])
