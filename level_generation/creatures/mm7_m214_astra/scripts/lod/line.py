"""line.py [1=4000 2=1600 3=900]: after see.sh on the bare levels. A triangle that a ray still met from behind gets a copy that faces the other way, on the same corners, bones and texture place (the game draws front faces only).
The worst ones first, up to the budget. Takes an earlier lining out before it starts; the hits must belong to the bare level (triangles are compared)."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; D = P / 'work/lod'; ROW = ('f', 'uv', 'head', 'own', 'comp')
for a in sys.argv[1:] or ('1=4000', '2=1600', '3=900'):
    l, n = map(int, a.split('=')); z = dict(np.load(D / f'lod{l}.npz')); s = np.load(P / f'work/tmp/see_LOD{l}.npz'); b = int(z.get('bare', len(z['f']))); nv = int(z.get('barev', len(z['v'])))
    for k in ROW: z[k] = z[k][:b]
    for k in ('v', 'n', 'w', 'src'): z[k] = z[k][:nv]
    o = np.r_[np.flatnonzero(z['head'] == 0), np.flatnonzero(z['head'] == 1)]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    assert len(o) == len(s['F']) and np.allclose(s['P'][s['F']], z['v'][z['f'][o]] @ C.T, atol=1e-5), 'the hits belong to another level'
    c = Counter(o[s['hit'][:, 0].astype(int)].tolist()); t = np.array([i for i, _ in c.most_common(n - b)], int); f = z['f'][t][:, ::-1]; p = z['v'][f]; q = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); q /= np.linalg.norm(q, axis=1)[:, None]; r = f.ravel()
    z.update(v=np.vstack([z['v'], z['v'][r]]), n=np.vstack([z['n'], np.repeat(q, 3, 0)]), w=np.vstack([z['w'], z['w'][r]]), src=np.r_[z['src'], z['src'][r]], f=np.vstack([z['f'], nv + np.arange(len(r)).reshape(-1, 3)]), uv=np.concatenate([z['uv'], z['uv'][t][:, ::-1]]), head=np.r_[z['head'], z['head'][t]], own=np.r_[z['own'], z['own'][t]], comp=np.r_[z['comp'], z['comp'][t]], bare=b, barev=nv)
    np.savez(D / f'lod{l}.npz', **z); print(f'lod{l} bare {b} lined {len(t)} total {len(z["f"])}; rays before {len(s["hit"])}, expected after {len(s["hit"]) - sum(c[i] for i in t)}')
