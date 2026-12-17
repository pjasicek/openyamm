"""T2R face graft: boundary loops of the grafted face (work/face_graft.npz), welded by position: vertex count,
perimeter, centre (to find small holes such as the donor's inner eye corners)."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]


def loops(V, T):
    _, wid = np.unique(V.round(6), axis=0, return_inverse=True)
    wid = wid.ravel()
    W = wid[T]
    e = np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]])
    key = np.sort(e, 1)
    u, cnt = np.unique(key, axis=0, return_counts=True)
    b = u[cnt == 1]
    rep = np.zeros((wid.max() + 1, 3))
    rep[wid] = V
    adj = {}
    for x, y in b:
        adj.setdefault(x, []).append(y)
        adj.setdefault(y, []).append(x)
    seen, out = set(), []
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
        per = float(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum())
        out.append((loop, per, P.mean(0)))
    return out, wid, rep


if __name__ == '__main__':
    f = np.load(HERE / 'work' / 'face_graft.npz')
    ls, _, _ = loops(f['V'], f['T'])
    for loop, per, c in sorted(ls, key=lambda x: x[1]):
        print(f'loop {len(loop)} verts, perimeter {per * 100:.1f} cm, centre {c.round(3)}')
