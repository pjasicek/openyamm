"""T2R face graft: boundary loops of the hood (piece 7) and the face plate (piece 8) in the bind pose, and horizontal
slices of the hood (x extent of the hood surface at each height near the plate's depth)."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'face_base_lod0.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
tl = np.load(HERE / 'work' / 'face_piece_labels.npy')
# representative position per welded vertex
rep = np.zeros((weld.max() + 1, 3))
rep[weld] = pos
for p in (7, 8):
    t = weld[tri[tl == p]]
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    key = np.sort(e, 1)
    u, cnt = np.unique(key, axis=0, return_counts=True)
    b = u[cnt == 1]
    print(f'piece {p}: boundary edges {len(b)}')
    # loops
    adj = {}
    for a, c in b:
        adj.setdefault(a, []).append(c)
        adj.setdefault(c, []).append(a)
    seen = set()
    for s in adj:
        if s in seen:
            continue
        loop, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nx = [x for x in adj[cur] if x != prev and x not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            seen.add(cur)
            loop.append(cur)
        P = rep[loop]
        print(f'  loop {len(loop)} verts: min {P.min(0).round(3)} max {P.max(0).round(3)}')
        if len(loop) <= 60:
            for q in P[np.argsort(-P[:, 1])]:
                print('     ', q.round(3))
# slices of the hood
hv = np.unique(tri[tl == 7])
H = pos[hv]
for y in np.arange(1.36, 1.70, 0.02):
    m = np.abs(H[:, 1] - y) < 0.012
    if m.any():
        S = H[m]
        print(f'y {y:.2f}: hood x {S[:, 0].min():.3f}..{S[:, 0].max():.3f} z {S[:, 2].min():.3f}..{S[:, 2].max():.3f}')
