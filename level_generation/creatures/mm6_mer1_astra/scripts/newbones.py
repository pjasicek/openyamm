"""Final review 1: longer fingers (hand 169 -> 190 mm) and what follows from them. One place for the joints, used by assemble.py, hands.py and fixclips.py.
bones(raw): the skeleton with the new finger joints. relax(k): bend of the free fingers. refinger(M, ...): finger positions of an old clip on the new joints, the free pose straighter."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
W_ = Path(__file__).resolve().parents[1] / 'work'
BASE, SEG, THUMB = 1.035, (1.20, 1.21), 1.06
def bones(raw):
    old = json.loads((W_ / 'astra_last/mesh.json').read_text())[0]; new = {k: [list(p), b] for k, (p, b) in raw.items()}
    for s in 'RL':
        h = np.array(old[s + '_Hand'][0])
        for f in [f'Finger{i}' for i in range(4)] + ['Thumb']:
            q = [np.array(old[f'{s}_{f}{j}'][0]) for j in range(3)]; t = f == 'Thumb'; a = q[0] - h; p = h + a * [1, 1, 1.0 if t else BASE]
            for j in range(3):
                new[f'{s}_{f}{j}'][0] = p.round(4).tolist()
                if j < 2: p = p + (q[j + 1] - q[j]) * (THUMB if t else SEG[j])
    a = np.pi * 1.5 - .25; o = np.array([np.sin(a), -np.cos(a), 0]); new['Loop'] = [(np.load(W_ / 'loop.npy') * 1000 - o * 23.5).round(3).tolist(), 'Pelvis']      # hinge of the ring at the belt: the empty ring falls flat against the skirt
    return new
LOOP_AX = np.cross([np.sin(np.pi * 1.5 - .25), -np.cos(np.pi * 1.5 - .25), 0], [0, 0, 1.])
def ring(M, ids, full):
    """Empty ring of the club: hangs down flat, full = 1 while the handle is in it."""
    i, p = ids.index('Loop'), ids.index('Pelvis')
    for m, f in zip(M, full): m[i, :3, :3] = m[p, :3, :3] @ rv(-78 * (1 - f), LOOP_AX)
    return M
def seat(pel, pR, k, l, pos):
    """Where the back of the skirt hangs: from the seat straight down, whatever the knees do. Returns point, rotation, share (1 behind, 0 in front and beside)."""
    a = k * np.pi / 6; s = np.clip((-np.cos(a) + .05) / .75, 0, 1); q0 = np.array(pos[f'Skirt{k}_0']) - pos['Pelvis']; top = pel + pR @ q0; d = np.array(pos[f'Skirt{k}_{l}']) - pos[f'Skirt{k}_0']; y = np.arctan2(pR[1, 0], pR[0, 0]); R = rv(np.degrees(y), [0, 0, 1]); return top + R @ d, R, s * s * (3 - 2 * s)
FREE = [(4, 5.5), (8, 7), (5, 3)]                         # degrees for the index, more per finger towards the little one
def relax(i, j): return FREE[j][0] + FREE[j][1] * i
def rv(a, v): return Rot.from_rotvec(np.deg2rad(a) * np.array(v, float)).as_matrix()
def free_local(side, i, j, fan=0.): s = 1 if side == 'L' else -1; return rv(fan, [1, 0, 0]) @ rv(s * relax(i, j), [0, 1, 0])
def refinger(M, ids, pos, stand_old=None, nm=lambda k: k):
    """M [frames, joints, 4, 4], ids: names in M's order. Old rotations stay; near the old pose of the stand they go to the new free pose."""
    M = M.copy(); ix = {k: i for i, k in enumerate(ids)}; g = lambda A, k: A[ix[nm(k)]]
    for s in 'RL':
        for f in [f'Finger{i}' for i in range(4)] + ['Thumb']:
            loc, sl = [], []
            for j in range(3):
                pk = f'{s}_{f}{j - 1}' if j else f'{s}_Hand'; loc.append(M[:, ix[nm(pk)], :3, :3].transpose(0, 2, 1) @ M[:, ix[nm(f'{s}_{f}{j}')], :3, :3])
                if stand_old is not None: sl.append(g(stand_old, pk)[:3, :3].T @ g(stand_old, f'{s}_{f}{j}')[:3, :3])
            for j in range(3):
                k = f'{s}_{f}{j}'; pk = f'{s}_{f}{j - 1}' if j else f'{s}_Hand'; L = loc[j]
                if stand_old is not None and f != 'Thumb':
                    a = np.degrees(np.linalg.norm(Rot.from_matrix(L @ sl[j].T).as_rotvec(), axis=1)); w = 1 - np.clip((a - 10) / 35, 0, 1); w = w * w * (3 - 2 * w); N = free_local(s, int(f[-1]), j, 0. if j else (int(f[-1]) - 1.6) * .8)
                    L = Rot.from_rotvec(Rot.from_matrix(N @ L.transpose(0, 2, 1)).as_rotvec() * w[:, None]).as_matrix() @ L
                R = M[:, ix[nm(pk)], :3, :3]; M[:, ix[nm(k)], :3, :3] = R @ L; M[:, ix[nm(k)], :3, 3] = M[:, ix[nm(pk)], :3, 3] + R @ (np.array(pos[k]) - np.array(pos[pk]))
    return M
def shoulders(M, ids, pos, share=.5, nm=lambda k: k):
    """The bone Clavicle carries only the ring of the armhole. It turns with the arm by a share of its swing, about the shoulder joint: the hole follows the arm and the cloth between chest and sleeve shares the turn. Before it stood still while the arm rose by 135 degrees."""
    ix = {k: i for i, k in enumerate(ids)}
    for s in 'RL':
        u, c, t = (ix[nm(k)] for k in (s + '_UpperArm', s + '_Clavicle', 'Spine2')); d0 = np.array(pos[s + '_Forearm'], float) - pos[s + '_UpperArm']; d0 /= np.linalg.norm(d0); off = np.array(pos[s + '_Clavicle'], float) - pos[s + '_UpperArm']
        for m in M:
            ch = m[t, :3, :3]; d = ch.T @ m[u, :3, :3] @ d0; n = np.cross(d0, d); a = np.arctan2(np.linalg.norm(n), d0 @ d); r = Rot.from_rotvec(n / max(1e-9, np.linalg.norm(n)) * a * share).as_matrix(); R = ch @ r; m[c, :3, :3] = R; m[c, :3, 3] = m[u, :3, 3] + R @ off
    return M
