"""The mantle after panel 1, step 3: the joint motion of ssdr.py into the clips. cloth_in.py -> work/clips.npz"""
from anim import *
z = np.load(P / 'work/ssdr.npz'); d = dict(np.load(P / 'work/clips.npz')); J = z['joints']; Rs, ps = d['Standing|R'][0].copy(), d['Standing|p'][0].copy(); q = ix['B_Spine1']; MV = np.flatnonzero(BASE == 'Mantle')
for j in J: Rs[j] = Rs[q] @ BR[q].T @ BR[j]; ps[j] = ps[q] + Rs[q] @ BR[q].T @ (Bp[j] - Bp[q])
import sys
for c in sys.argv[1:] or ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    M, m = z[c + '|M'], z[c + '|m']; d[c + '|R'][:, J] = M @ Rs[J]; d[c + '|p'][:, J] = np.einsum('fjab,jb->fja', M, ps[J]) + m; X = r.skin(d[c + '|R'], d[c + '|p'])[:, MV]; s = P / f'work/tmp/sim_{c}.npz'; print(c, 'off the cloth mm', np.percentile(np.linalg.norm(X - np.load(s)['X'], axis=2) * 1e3, [50, 95, 99]).round(1))
d['Dead|R'], d['Dead|p'] = np.repeat(d['Death|R'][-1:], 2, 0), np.repeat(d['Death|p'][-1:], 2, 0); np.savez(P / 'work/clips.npz', **d)
