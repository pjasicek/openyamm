"""count.py <glb> ...: triangles per garment and level."""
import sys; from pathlib import Path; import numpy as np; P = Path(__file__).resolve().parents[2]; files = sys.argv[1:]; sys.argv = ['pweights.py', files[0], 'lod1', '/dev/null']; sys.path.insert(0, str(P / 'scripts/reduce')); from pweights import part; from skin import load, acc
for f in files:
    d, B = load(f); T = {}
    for L in range(4):
        m = next(x for x in d['meshes'] if x['name'] == 'Pirate' + (f'_LOD{L}' if L else ''))
        for p in m['primitives']:
            n = part(acc(d, B, p['attributes']['POSITION']).astype(float), acc(d, B, p['indices']).reshape(-1, 3).astype(int)).astype(str)
            for x, c in zip(*np.unique(n, return_counts=True)): T.setdefault(x, [0] * 4)[L] += int(c)
    print(Path(f).parent.name); [print(f'  {k:16s}', *(f'{v:6d}' for v in r)) for k, r in sorted(T.items(), key=lambda t: -t[1][0])]; print('  sum             ', *(f'{sum(r[i] for r in T.values()):6d}' for i in range(4)))
