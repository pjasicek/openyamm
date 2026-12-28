"""Step 8c0 (once): three joints for the front of the mantle's collar (B_CollarR, F, L; children of the neck, they follow it rigidly wherever fit.py does not move them) take over the neck's share of the collar there. Rigs and all clip files grow by three joints."""
import numpy as np, math
from pathlib import Path
P = Path(__file__).resolve().parents[1]; uv = np.load(P / 'work/mantle_holes.npz')['uv']; N = ('B_CollarR', 'B_CollarF', 'B_CollarL'); C = (-62., 0., 62.)
for f, o in (('work/tmp/rig_w0.npz', 'work/tmp/rig_w1.npz'), ('work/tmp/rig_frozen_w0.npz', 'work/tmp/rig_frozen_w1.npz')):
    z = dict(np.load(P / f)); n = [str(x) for x in z['names']]; k = n.index('B_Neck'); m = np.flatnonzero(np.array([str(x).split('.')[0] for x in z['parts']])[z['part']] == 'Mantle'); h = len(uv); V = z['v'][m]
    from scipy.spatial import cKDTree
    u = np.r_[uv[:, 0], uv[cKDTree(V[:h]).query(V[h:])[1], 0]] if len(m) == 2 * h else uv[:, 0]; u = (u + 180) % 360 - 180; T = np.stack([np.clip(1 - np.abs(u - c) / 62, 0, 1) for c in C], 1); T[u < C[0], 0] = np.clip(1 - (C[0] - u[u < C[0]]) / 40, 0, 1); T[u > C[2], 2] = np.clip(1 - (u[u > C[2]] - C[2]) / 40, 0, 1)
    w = np.c_[z['w'], np.zeros((len(z['w']), 3))]; mv = w[m, k][:, None] * T; w[m, k] -= mv.sum(1); nj = len(n); w[np.ix_(m, range(nj, nj + 3))] = mv; q = w[m]; s = np.argsort(-q, 1)[:, 4:]; np.put_along_axis(q, s, 0, 1); q /= q.sum(1, keepdims=True); w[m] = q
    pos = np.array([(V * mv[:, [i]]).sum(0) / mv[:, i].sum() for i in range(3)]); z.update(w=w, names=np.r_[z['names'], np.array(N)], parent=np.r_[z['parent'], [k] * 3], pos=np.vstack([z['pos'], pos]), R=np.concatenate([z['R'], np.repeat(z['R'][k][None], 3, 0)]), donor=np.r_[z['donor'], np.repeat(z['donor'][k:k + 1], 3)]); np.savez(P / o, **z); print(o, w.shape, 'weight', mv.sum(0).round(1), pos.round(2).tolist())
loc = z['R'][k].T @ (pos - z['pos'][k]).T
for f in ('work/clips_body.npz', 'work/tmp/clips_sim0.npz', 'work/tmp/clips_sim.npz', 'work/clips.npz'):
    d = dict(np.load(P / f))
    for c in [x[:-2] for x in d if x.endswith('|R')]:
        R, p = d[c + '|R'], d[c + '|p']
        if R.shape[1] == len(n): d[c + '|p'] = np.concatenate([p, p[:, [k]] + np.einsum('fab,bi->fia', R[:, k], loc)], 1); d[c + '|R'] = np.concatenate([R, np.repeat(R[:, [k]], 3, 1)], 1)
    np.savez(P / f, **d)
