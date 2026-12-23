"""After the freeze: the folded-over rim of the cuff ruffles pointed straight down and rendered as a dark edge. Its normals now lean outwards like the ruffle above. Changes work/geo_Body.npz once (idempotent: original kept in n0)."""
from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; q = dict(np.load(P / 'work/geo_Body.npz')); N = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; n = q.setdefault('n0', q['n'].copy()).copy()
for s in 'LR':
    k = np.flatnonzero(q['part'] == N.index('Flounce.' + s)); v = q['v'][q['f'][k]]; fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; c = v.reshape(-1, 3); ax = np.linalg.svd(c - c.mean(0), full_matrices=False)[2]; hand = q['v'][q['f'][q['part'] == N.index('Hand.' + s)]].reshape(-1, 3).mean(0) - c.mean(0); a = hand / np.linalg.norm(hand); rim = fn @ a > .5; print(s, 'rim triangles', int(rim.sum()), 'of', len(k))
    x = v[rim] - c.mean(0); r = x - (x @ a)[..., None] * a; r /= np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9; m = n[k[rim]]; w = r + .25 * m; n[k[rim]] = w / np.linalg.norm(w, axis=-1, keepdims=True)
q['n'] = n; np.savez(P / 'work/geo_Body.npz', **q)
