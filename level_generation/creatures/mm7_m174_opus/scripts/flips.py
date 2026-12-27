"""flips.py [clips=name in work/] [CLOTH=..]: faces of the final dress and mantle that turned over against the solved cloth's side: angle between a face and the smooth surface round it (mean normal of the 5 x 5 faces about it) compared with the solved cloth's. Counts faces off by more than 60 degrees."""
import os, sys, numpy as np, sim
P = sim.P; D = os.environ.get('CLOTH', '.'); nm = next((a[6:] for a in sys.argv[1:] if a.startswith('clips=')), 'clips'); q, g = np.load(P / f'work/{nm}.npz'), np.load(P / 'work/rig.npz'); cut = np.cumsum([0] + [sum(map(len, sim.IDS[k])) for k in sim.ORDER]); W, V = g['w'].astype(float), g['v'].astype(float)
def fn(G):                                                 # (rows, columns, 3) -> unit normals of the quads' two halves
    a, b, c, d = G[:-1, :-1], G[:-1, 1:], G[1:, :-1], G[1:, 1:]; n = np.stack([np.cross(b - a, c - a), np.cross(d - b, c - b)]); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
for c in sorted({x.split('|')[0] for x in q.files if x.endswith('|R')} - {'Dead'}):
    A = q[c + '|R'].astype(float) @ g['R'].transpose(0, 2, 1); t = q[c + '|p'] - np.einsum('fjab,jb->fja', A, g['pos']); Y = np.load(P / f'work/{D}/cloth_{c}.npy').astype(float)
    for k, name in ((0, 'dress'), (2, 'mantle')):
        ids = sim.ALL[cut[k]:cut[k + 1]]; w = W[ids]; X = np.einsum('nj,fjab,nb->fna', w, A, V[ids]) + np.einsum('nj,fja->fna', w, t); T = Y[:, cut[k]:cut[k + 1]]; sh = [(13, 67)] if k == 0 else [(10, 33), (10, 33)]; o = 0; r = []
        for s in sh:
            m = s[0] * s[1]; r.append([[(fn(X[f, o:o + m].reshape(*s, 3)) * fn(T[f, o:o + m].reshape(*s, 3))).sum(-1) for f in range(len(X))]]); o += m
        r = np.concatenate([np.array(x)[0].reshape(len(X), -1) for x in r], 1); n = (r < .5).sum(1); print(f'{c:9s}{name:7s} faces turned over 60 deg: most {n.max():3d} at f{n.argmax()}, mean {n.mean():.1f}, over 90: {(r < 0).sum(1).max()}')
