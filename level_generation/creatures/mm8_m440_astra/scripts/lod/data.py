"""The painted near mesh for the far levels: welded points, pieces, materials, poses. body() and club() -> dict."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; D = P / 'work/lod'; D.mkdir(exist_ok=True); sys.path[:0] = [str(P / 'scripts/claude'), str(P / 'scripts/lod')]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
POSES = [('Standing', 0), ('Running', 5), ('Running', 25), ('Walking', 8), ('Walking', 34), ('Attack', 26), ('Attack', 40), ('Attack', 57), ('Attack', 75), ('Hit', 14), ('Fidget', 70), ('Death', 34), ('Death', 50), ('Death', 86)]
def body(poses=True):
    from posed import pose, J
    d = dict(np.load(P / 'work/c/M440.npz', allow_pickle=True)); z = np.load(P / 'work/t/mesh.npz'); F0 = d['f']; m = len(F0); g = pack(d['vb'] / 1000., d['n'], F0, d['parts'].astype(str), z, 0, m, 0); W = np.zeros((len(d['vb']), len(J)))
    for k in range(4): np.add.at(W, (np.arange(len(W)), d['j'][:, k]), d['w'][:, k])
    A = np.zeros((g['n_'], len(J))); np.add.at(A, g['inv'], W); g['W'] = A / np.bincount(g['inv'])[:, None]
    g['X'] = np.stack([g['V']] + [pose(d, *q)[g['first']] / 1000 for q in POSES], 1) if poses else g['V'][:, None]; return g
def club():
    d = dict(np.load(P / 'work/c/Club.npz', allow_pickle=True)); z = np.load(P / 'work/t/mesh.npz'); n0 = len(np.load(P / 'work/c/M440.npz')['vb']); m = len(z['F']) - len(d['f']); g = pack(d['v'].astype(float), d['n'], d['f'], d['parts'].astype(str), z, m, len(z['F']), n0); g['X'] = g['V'][:, None]; g['W'] = np.ones((g['n_'], 1)); return g
def pack(V0, N, F0, parts, z, a, b, off):
    key = np.unique(parts, return_inverse=True)[1]; _, first, inv = np.unique(np.c_[np.round(V0 / 5e-5).astype(np.int64), key], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); ori = z['ori'][a:b] - off; F = inv[ori]; n = len(first); S = np.zeros((n, 3)); np.add.at(S, inv, unit(N.astype(float)))
    lab = connected_components(coo_matrix((np.ones(2 * len(F)), np.r_[F[:, :2], F[:, 1:]].T), (n, n)), False)[1]
    return dict(V=V0[first], NR=unit(S), F=F, FN=unit(N.astype(float))[ori], UV=z['UV'][a:b] * [1, -1] + [0, 1], PT=parts[F0[:, 0]] if off == 0 else parts[ori[:, 0]], PP=z['part'][a:b].astype(str), MT=z['mat'][a:b].astype(str), SET=z['atlas'][a:b].astype(str), SEEN=z['seen'][a:b], CP=lab[F[:, 0]], lab=lab, first=first, inv=inv, n_=n)
