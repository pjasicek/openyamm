"""Step 6a: donor clips on her rig (30 fps, world matrices): every bone takes the donor's turn away from its bind pose after its bind direction is laid on the donor's;
the pelvis path is scaled by the leg length. 'M' mirrors a clip. Roles come from work/donor_clips.json ('role'). Later steps (sword, arms, floor) work on the result. -> work/base_clips.npz"""
import json
import numpy as np
from mh import *
R_ = np.load(P / 'work/rig.npz'); N = [str(n) for n in R_['joints']]; PA = R_['parent']; H, T = R_['head'], R_['tail']; IX = {n: i for i, n in enumerate(N)}
REF = json.loads((P / 'work/donor_clips.json').read_text())['reference']      # the donor's own standing pose per rig ('*': the clip's first frame)
def donor(key, mir):
    if key.startswith('ext/'): d = np.load(P / f"work/ext_{key[4:]}.npz"); p, R, t, p0, R0 = (d[k] for k in ('p', 'R', 't', 'p0', 'R0'))
    else: d = np.load(P / 'work/donor.npz'); rig = key.rsplit('/', 1)[0]; p, R, t, p0, R0 = d[key + '|p'], d[key + '|R'], d[key + '|t'], d[rig + '|bind_p'], d[rig + '|bind_R']
    nm = [n.replace('Bip01 ', '').replace(' ', '_') for n in d['names']]; un = lambda M: M / np.linalg.norm(M, axis=-2, keepdims=True); R, R0 = un(R), un(R0)
    if mir: S = np.diag([-1., 1, 1]); sw = [nm.index(('R' + n[1:]) if n[:2] == 'L_' else ('L' + n[1:]) if n[:2] == 'R_' else n) for n in nm]; p, p0, R, R0 = (p @ S)[:, sw], (p0 @ S)[sw], (S @ R @ S)[:, sw], (S @ R0 @ S)[sw]
    return nm, p, R, t, p0, R0
NEXT = {'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', **{f'{s}_{a}': f'{s}_{b}' for s in 'LR' for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'), ('Calf', 'Foot'))}}
def retarget(key, mir):
    nm, p, R, t, p0, R0 = donor(key, mir); ix = {n: i for i, n in enumerate(nm)}; n = len(t); W = np.zeros((n, len(N), 3, 3)); X = np.zeros((n, len(N), 3)); leg = lambda q, a, b, c: np.linalg.norm(q[a] - q[b]) + np.linalg.norm(q[b] - q[c]); k = leg(H, IX['B_L_Thigh'], IX['B_L_Calf'], IX['B_L_Foot']) / leg(p0, ix['L_Thigh'], ix['L_Calf'], ix['L_Foot'])
    for j, name in enumerate(N):
        b = name[2:]; a = PA[j]; q = ix.get(b)
        if q is None: W[:, j] = W[:, a]                                              # twist joints and fingers follow their parent for now
        else: A = between(T[j] - H[j], p0[ix[NEXT[b]]] - p0[q]) if b in NEXT else np.eye(3); W[:, j] = R[:, q] @ R0[q].T @ A
        X[:, j] = H[j] + (p[:, q] - p0[q]) * k if a < 0 else X[:, a] + np.einsum('nij,j->ni', W[:, a], H[j] - H[a])
    z = X[:, [IX[f'B_{s}_{q}'] for s in 'LR' for q in ('Foot', 'Toe0')], 2]; return t, W, X, k
TRUNK = ['B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head', 'B_L_Clavicle', 'B_R_Clavicle']
def calibrate(key, mir, R, X):
    """The trunk takes over the donor's change against his own standing pose, not the difference between two rest poses (that arched the back and stretched the ribs)."""
    ref = REF.get(key.rsplit('/', 1)[0], '*').replace('*', key); _, R0, X0_, _ = retarget(ref, mir); X[:, :, 2] += H[IX['B_L_Foot'], 2] - X0_[0, [IX['B_L_Foot'], IX['B_R_Foot']], 2].min(); R0 = R0[0]; loc = lambda R, j: np.swapaxes(R[..., PA[j], :, :], -1, -2) @ R[..., j, :, :]; Q = {j: loc(R, j) @ loc(R0, j).T if N[j] in TRUNK else loc(R, j) for j in range(1, len(N))}; pel = Ro.from_matrix(R0[0]); yaw = Ro.from_euler('z', pel.as_euler('zyx')[0]); fix = (pel.inv() * yaw).as_matrix(); lg = {j: R[:, j].copy() for j in range(1, len(N)) if any(q in N[j] for q in ('Thigh', 'Calf', 'Foot', 'Toe'))}
    R[:, 0] = R[:, 0] @ fix                                # hips level in the standing pose; the legs keep their directions
    for j in range(1, len(N)): R[:, j] = lg[j] if j in lg else R[:, PA[j]] @ Q[j]
    for j in range(1, len(N)): X[:, j] = X[:, PA[j]] + np.einsum('nij,j->ni', R[:, PA[j]], H[j] - H[PA[j]])
    return R, X, np.degrees(np.abs(pel.as_euler('zyx')[1:]))
from scipy.spatial.transform import Rotation as Ro
if __name__ == '__main__':
    role = json.loads((P / 'work/donor_clips.json').read_text())['role']; out = {}
    for r, s in role.items(): key, mir = s.rstrip('*'), s.endswith('*'); t, W, X, k = retarget(key, mir); W, X, pt = calibrate(key, mir, W, X); print('   hips of the donor lean', pt.round(1)); out[r + '|t'], out[r + '|R'], out[r + '|p'] = t, W, X; print(r, f'{t[-1]:.2f} s', len(t), 'frames, lowest ankle', X[:, [IX['B_L_Foot'], IX['B_R_Foot']], 2].min().round(3), 'scale', round(float(k), 3))
    np.savez_compressed(P / 'work/base_clips.npz', **out)
