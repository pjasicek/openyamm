"""Solves every frame of the Codex clips again for the bones of joints.py: shoulders, hips, hands and feet stay where they were, the elbow and the knee keep the side they
bent to. reik.py -> work/cr/clips0.npz (all clips, before any change of motion)."""
import numpy as np
from joints import *
OLD_P, OLD_R = g0['pos'], g0['R']
def minrots(a, b):
    a, b = unit(a), unit(b); c = np.cross(a, b); d = (a * b).sum(-1); K = np.zeros(a.shape[:-1] + (3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -c[..., 2], c[..., 1], c[..., 2], -c[..., 0], -c[..., 1], c[..., 0]
    return np.eye(3) + K + K @ K / np.maximum(1 + d, 1e-6)[..., None, None]
def limb(R, p, s, kind, reach=.9985):
    """two bones between fixed ends; the middle joint stays on the side where it is. R, p as given (n,68,..), changed in place; returns how far the end is out of reach"""
    n = ('UpperArm', 'Forearm', 'Hand') if kind == 'arm' else ('Thigh', 'Calf', 'Foot'); a, b, c = (ix[f'B_{s}_{x}'] for x in n); l1, l2 = np.linalg.norm(pos[b] - pos[a]), np.linalg.norm(pos[c] - pos[b]); A, B, E = p[:, a], p[:, b].copy(), p[:, c]; w = E - A; d = np.linalg.norm(w, axis=1); D = np.minimum(d, (l1 + l2) * reach); w = w / d[:, None]; e = B - A; e = unit(e - (e * w).sum(1)[:, None] * w); q = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1); M = A + l1 * (w * q[:, None] + e * np.sqrt(1 - q * q)[:, None])
    ua = minrots(B - A, M - A); fo = minrots(E - B, E - M); R[:, a] = ua @ R[:, a]; R[:, b] = fo @ R[:, b]
    for i, u, v in ((a, A, M), (b, M, E)):                 # x runs exactly from the child back to the parent
        x = unit(u - v); y = R[:, i][:, :, 1]; y = unit(y - (y * x).sum(1)[:, None] * x); R[:, i] = np.stack([x, y, np.cross(x, y)], -1)
    p[:, b] = M; return d - (l1 + l2)
def helpers(R, p):
    """twist, elbow and radius joints from the main ones (as rolls() in motion.py)"""
    import sys; sys.path.insert(0, str(P / 'scripts')); import motion as m; o = m.rolls(R)
    for s in 'LR':
        for h, q in (('UpperArmTwist', 'UpperArm'), ('Elbow', 'Forearm'), ('Radius', 'Forearm')): p[:, ix[f'B_{s}_{h}']] = p[:, ix[f'B_{s}_{q}']]
        p[:, ix[f'B_{s}_ForearmTwist']] = .5 * (p[:, ix[f'B_{s}_Forearm']] + p[:, ix[f'B_{s}_Hand']]); 
        k = ix[f'B_{s}_Pauldron']; q = ix[f'B_{s}_Clavicle']; p[:, k] = p[:, q] + np.einsum('nij,j->ni', R[:, q] @ AX[q].T, pos[k] - pos[q])
    return o
def carry(R):
    """frames of the four long bones: from the old bind axes to the new ones (same motion of the limb)"""
    for i in range(len(NM)): R[:, i] = R[:, i] @ OLD_R[i].T @ AX[i]
if __name__ == '__main__':
    c = np.load(P / 'work/bind_c6/stance.npz'); o = {}
    for k in sorted({q.split('|')[0] for q in c.files}):
        R, p = c[k + '|R'].copy(), c[k + '|p'].copy(); B = {s + x: (R[:, ix[f'B_{s}_{x}']][:, :, 0]).copy() for s in 'LR' for x in ('UpperArm', 'Forearm', 'Thigh', 'Calf')}; far = []
        for s in 'LR':
            for kind in ('arm', 'leg'): far.append(limb(R, p, s, kind).max())
        r = helpers(R, p); o |= {k + '|R': R, k + '|p': p, k + '|s': c[k + '|s']}
        # check: every joint keeps its distance to the parent
        L = max(abs(np.linalg.norm(p[:, i] - p[:, PAR[i]], axis=1) - np.linalg.norm(pos[i] - pos[PAR[i]])).max() for i in range(len(NM)) if PAR[i] >= 0 and not NM[i].startswith(('Bow', 'Arrow', 'Socket')) ); print(f'{k:9s} frames {len(R):3d}  out of reach mm', [round(1000 * float(x), 1) for x in far], ' worst bone error mm', round(1000 * L, 2), ' rolls', r)
    np.savez(P / 'work/cr/clips0.npz', **o)
