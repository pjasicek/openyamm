"""Which triangles of the bare far levels get a lining: lining.py <tag> <bare glb> LOD1:<n> LOD2:<n> LOD3:<n> -> work/claude/lining.json. The n triangles with the most rays that see them from behind (see.sh <bare glb> <tag>); a lined triangle stops all of its rays, so what is left is known beforehand."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts')]
from glblib import Glb
z = Glb(sys.argv[2]); out = {}
for a in sys.argv[3:]:
    lod, n = a.split(':'); m = next(x for x in z.d['meshes'] if x['name'].endswith('_' + lod) ); V, F = zip(*((z.acc(p['attributes']['POSITION']), z.acc(p['indices']).reshape(-1, 3)) for p in m['primitives'])); q = np.load(P / f"work/tmp/see/{sys.argv[1]}_{m['name']}.npz"); assert sum(q['count']) == sum(map(len, F)); o = np.lexsort((q['f'], -q['n']))[:int(n)]; f = np.sort(q['f'][o]); k = len(F[0]); log = next(x for x in (P / f'work/tmp/see/{sys.argv[1]}_keys.txt').read_text().splitlines() if x.startswith(lod + ' BARE')); out[lod] = dict(key=log.split()[-1], faces=[f[f < k].tolist(), (f[f >= k] - k).tolist()]); print(lod, k + len(F[1]), '+', len(f), '=', k + len(F[1]) + len(f), 'triangles; holes', q['n'].sum(), '->', q['n'].sum() - q['n'][o].sum())
J = P / 'work/claude/lining.json'; old = json.loads(J.read_text()) if J.exists() else {}; J.write_text(json.dumps({**old, **out}))
