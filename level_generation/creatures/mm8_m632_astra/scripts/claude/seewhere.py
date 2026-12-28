"""Where the holes of see.sh are: hits per piece of LOD0 (nearest place) and how many triangles carry them. seewhere.py <glb> <tag>"""
import sys, collections
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'paint'), str(Path(__file__).resolve().parents[1])]
import numpy as np, geo
from glblib import Glb
from scipy.spatial import cKDTree
z = Glb(sys.argv[1]); S = geo.P / 'work/tmp/see'; tr = lambda m, w: (lambda p: z.acc(p['attributes']['POSITION']).astype(float)[z.acc(p['indices']).reshape(-1, 3).astype(int)])(m['primitives'][w]); parts = [geo.load(w)['part'] for w in ('Body', 'Head')]; b = np.array([(i, j, 4 - i - j) for i in range(5) for j in range(5 - i)]) / 4; ref = [cKDTree(np.einsum('bk,fkc->fbc', b, tr(z.d['meshes'][0], w)).reshape(-1, 3)) for w in (0, 1)]
for m in z.d['meshes'][1:4]:
    p = S / f"{sys.argv[2]}_{m['name']}.npz"
    if not p.exists(): continue
    q = np.load(p); f, n = q['f'], q['n']; off = len(tr(m, 0)); T = np.concatenate([tr(m, 0), tr(m, 1)]); c = T.mean(1); name = np.array([parts[int(k >= off)][ref[int(k >= off)].query(c[k])[1] // len(b)] for k in f]); o = np.argsort(-n); cs = n[o].cumsum(); print(m['name'], len(T), 'triangles, holes', n.sum(), 'on', len(f), '| triangles for 50/80/90/95/98 %', [int(np.searchsorted(cs, x * n.sum()) + 1) for x in (.5, .8, .9, .95, .98)]); t = collections.Counter(); k_ = collections.Counter()
    for a, x in zip(name, n): t[a] += int(x); k_[a] += 1
    print('   ', ', '.join(f'{a} {x} on {k_[a]}' for a, x in t.most_common(24)))
