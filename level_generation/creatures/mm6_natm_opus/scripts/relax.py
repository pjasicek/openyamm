"""Last step of the rig: where the bare skin stretches more than LIM in any clip, the two ends of the edge (and a little of their neighbours) share their weights, until it holds. work/rig.npz in place; needs work/clips_body.npz. relax.py; relax.py Loin after the simulations, against work/clips.npz"""
import sys
from anim import *
PART = sys.argv[1] if len(sys.argv) > 1 else 'Skin'; LIM, ROUNDS = (2.2, 120) if PART == 'Skin' else (2.3, 60)
d = np.load(P / ('work/clips_body.npz' if PART == 'Skin' else 'work/clips.npz')); g = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); W = g['w'].astype(float); V = r.V
sk = F[BASE[F[:, 0]] == PART]; e = np.unique(np.sort(np.vstack([sk[:, [0, 1]], sk[:, [1, 2]], sk[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); e, L0 = e[L0 > .004], L0[L0 > .004]
names_ = [k[:-2] for k in d.files if k.endswith('|R')]; fr = lambda n: [f for f in range(0, n, 2)] + [n - 1]; R = np.concatenate([d[c + '|R'][fr(len(d[c + '|R']))] for c in names_ if c not in ('Standing', 'Fidget')]); p = np.concatenate([d[c + '|p'][fr(len(d[c + '|R']))] for c in names_ if c not in ('Standing', 'Fidget')]); T = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', T, Bp)
used = np.unique(e); at = np.zeros(len(V), int); at[used] = np.arange(len(used)); E_ = at[e]; nb = np.zeros((len(used), len(used)), bool); nb[E_[:, 0], E_[:, 1]] = nb[E_[:, 1], E_[:, 0]] = True; KW = np.zeros(nb.shape); KW[E_[:, 0], E_[:, 1]] = KW[E_[:, 1], E_[:, 0]] = 1 / L0 ** 2; KW /= KW.sum(1)[:, None]      # short edges bind more: the change is even over the length, not over the count of edges
def worst(Wu):
    m = np.zeros(len(e))
    for i in range(len(R)): X = np.einsum('vj,jab,vb->va', Wu, T[i], V[used], optimize=True) + Wu @ t[i]; m = np.maximum(m, np.linalg.norm(X[E_[:, 0]] - X[E_[:, 1]], axis=1) / L0)
    return m
Wu = W[used]; W0 = Wu.copy(); m = worst(Wu); print('RELAX', len(R), 'poses; before', round(float(m.max()), 2), 'edges over 2.5:', int((m > 2.5).sum()), 'over', LIM, int((m > LIM).sum()))
for q in range(ROUNDS):
    bad = m > LIM
    if not bad.any(): break
    s = np.zeros(len(used)); np.maximum.at(s, E_[bad].ravel(), np.repeat(np.clip((m[bad] - LIM) * .5 + .25, 0, .6), 2)); s = np.maximum(s, .7 * (nb * s[None]).max(1)); s = np.maximum(s, .7 * (nb * s[None]).max(1)); s = np.maximum(s, .7 * (nb * s[None]).max(1)); mean = KW @ Wu; Wu = Wu * (1 - s[:, None]) + mean * s[:, None]
    k = np.argsort(-Wu, 1)[:, :4]; z = np.zeros_like(Wu); np.put_along_axis(z, k, np.take_along_axis(Wu, k, 1), 1); z[z < .01] = 0; Wu = z / z.sum(1)[:, None]; m = worst(Wu)
print('RELAX after', q + 1, 'rounds', round(float(m.max()), 2), 'edges over 2.5:', int((m > 2.5).sum()), 'vertices changed', int((np.abs(Wu - W0).sum(1) > .05).sum())); W[used] = Wu; g['w'] = W.astype(g['w'].dtype); np.savez_compressed(P / 'work/rig.npz', **g)
