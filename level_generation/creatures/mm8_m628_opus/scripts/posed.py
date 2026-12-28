"""Posed vertices for pictures: every clip of the final mesh -> work/film_final.npz (film.py); Standing frame 0 of the detailed parts, the game mesh and the installed model -> work/s_pose{H,L,O}.npz (grey.py)."""
import sys
sys.argv = sys.argv[:1]
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'opus_wave/motion_trace'))
g = np.load(P / 'work/final.npz'); BR, B, W, V, F = g['R'], g['pos'], g['w'], g['v'], g['f']; NM = [str(x) for x in g['names']]; AR = NM.index('Arrow')
def skin(R, p, s, v, w):
    M = np.einsum('njab,jcb->njac', R, BR); q = np.zeros((len(R), len(v), 3)); T = p - np.einsum('njab,jb->nja', M, B)
    for j in np.nonzero(w.max(0) > 0)[0]: m = np.nonzero(w[:, j] > 0)[0]; q[:, m] += w[m, j][None, :, None] * (np.einsum('nab,vb->nva', M[:, j], v[m]) + T[:, j][:, None])
    a = w[:, AR] == 1; o = p[:, AR][:, None]; q[:, a] = o + np.asarray(s)[:, None, None] * (q[:, a] - o); return q
O = dict(f=F, m=g['m'], mats=g['mats'])
for c in ('Standing', 'Walk', 'Run', 'Attack', 'Hit', 'Death', 'Fidget'): d = np.load(P / f'work/fin_{c}.npz'); O[c + '|v'] = skin(d['R'], d['p'], d['s'], V, W).astype('f4')
np.savez(P / 'work/film_final.npz', **O); d = np.load(P / 'work/fin_Standing.npz'); R, p, s = d['R'][:1], d['p'][:1], d['s'][:1]
import rig
H, L = {'names': []}, {'names': []}; PN = [str(x) for x in g['parts']]
for x in ('skull', 'coif', 'trunk', 'coat', 'arm', 'hand', 'glove', 'legs', 'leg', 'foot'):
    z = np.load(P / f'work/s_{x}.npz', allow_pickle=True)
    for n in map(str, z['names']): v = np.asarray(z[f'{n}|hv'], float); H['names'].append(n); H[f'{n}|hv'] = skin(R, p, s, v, rig.weights(n, v))[0]; H[f'{n}|hf'] = z[f'{n}|hf']
v = O['Standing|v'][0]
for i, n in enumerate(PN):
    f = F[g['part'] == i]; u, k = np.unique(f, return_inverse=True); k = k.reshape(-1, 3)
    if n == 'Bow.Arrow': continue
    L['names'].append(n); L[f'{n}|lv'], L[f'{n}|lf'] = v[u], k
    if n.startswith('Bow'): H['names'].append(n); H[f'{n}|hv'], H[f'{n}|hf'] = v[u], k
np.savez(P / 'work/s_poseH.npz', **H); np.savez(P / 'work/s_poseL.npz', **L)
from fk import G
m = G('mm8_m628', '/home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm8/models/mm8_m628.glb'); j = m.j; t, Wd = m.world('Standing'); sk = j['skins'][0]; ib = m.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([Wd[j['nodes'][k]['name']][0] @ ib[i] for i, k in enumerate(sk['joints'])]); a, b, n = [], [], 0
for q in j['meshes'][0]['primitives']:
    x = np.c_[m.acc(q['attributes']['POSITION']).astype(float), np.ones(q and len(m.acc(q['attributes']['POSITION'])))]; w = m.acc(q['attributes']['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); y = np.einsum('vk,vkij,vj->vi', w, J[m.acc(q['attributes']['JOINTS_0']).astype(int)], x)[:, :3]; a.append(np.stack([y[:, 0], -y[:, 2], y[:, 1]], 1)); b.append(m.acc(q['indices']).reshape(-1, 3).astype(int) + n); n += len(y)
np.savez(P / 'work/s_poseO.npz', names=['Skull.old'], **{'Skull.old|lv': np.concatenate(a), 'Skull.old|lf': np.concatenate(b)}); print('installed', sum(map(len, b)), 'triangles, box', np.concatenate(a).min(0).round(2), np.concatenate(a).max(0).round(2), 'detailed', sum(len(H[n + '|hf']) for n in H['names']))
