"""Frozen geometry of the texture sets: load(set) -> v, f, uv, part, fid and n (corner normals: smooth, split only where the surface turns by more than 80 degrees). Used by bake, projection and export."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; G = np.load(P / 'work/rig.npz'); PT = np.array([str(x) for x in G['parts']]); NAMES = [str(x) for x in G['names']]
def corner_normals(V, F, deg=80):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); un = fn / (ar[:, None] + 1e-15); ang = np.zeros((len(F), 3))
    for k in range(3): e, g = V[F[:, (k + 1) % 3]] - V[F[:, k]], V[F[:, (k + 2) % 3]] - V[F[:, k]]; ang[:, k] = np.arccos(np.clip((e * g).sum(1) / (np.linalg.norm(e, axis=1) * np.linalg.norm(g, axis=1) + 1e-15), -1, 1))
    N = np.zeros((len(F), 3, 3)); by = [[] for _ in V]; co = np.cos(np.radians(deg))
    for i, f in enumerate(F):
        for k in range(3): by[f[k]].append((i, k))
    for L in by:
        if not L: continue
        i, k = np.array(L).T; w = (ang[i, k] * np.sqrt(ar[i] + 1e-15))[:, None] * un[i]; near = un[i] @ un[i].T > co; near |= (near.astype(int) @ near.astype(int)) > 0      # over one neighbour as well, so a round edge stays round
        q = near @ w; l = np.linalg.norm(q, axis=1); q = np.where(l[:, None] > 1e-9, q / np.maximum(l, 1e-9)[:, None], un[i]); N[i, k] = q
    N[np.linalg.norm(N, axis=2) < .5] = [0, 0, 1]; return N
def load(which, d='work'):
    q = dict(np.load(P / d / f'geo_{which}.npz')); f = P / d / f'geo_{which}_n.npy'
    if which == 'Sickle': q['n'] = corner_normals(q['v'], q['f'], 40); return q
    q['v'] = G['v']; q['n'] = corner_normals(G['v'], G['f'])[q['fid']]; assert (G['f'][q['fid']] == q['f']).all(), 'the game mesh has changed since the freeze'; return q
