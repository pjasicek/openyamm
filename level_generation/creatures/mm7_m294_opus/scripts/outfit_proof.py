"""outfit_proof.py <glb>: LOD0's pictures inside the finished GLB against the installed model (work/before_reduce/source_mm7_m294.glb): differing texels per part, painted texels and gutters apart."""
import io, sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'work/reduce/scripts')]; from glblib import Glb
def pics(f):
    g = Glb(f); o = {}
    for i in g.d['images']: v = g.d['bufferViews'][i['bufferView']]; o.setdefault(i['name'], []).append(np.asarray(Image.open(io.BytesIO(bytes(g.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))).convert('RGB')))
    return g.d, o
da, a = pics(P / 'work/before_reduce/source_mm7_m294.glb'); db, b = pics(sys.argv[1]); print('names', sorted(a), '| only in one:', sorted(set(a) ^ set(b))); print('variants, ramps and glow of the materials equal:', [m.get('extras') for m in da['materials']] == [m.get('extras') for m in db['materials']], da.get('extensions') == db.get('extensions'))
for n in sorted(a):
    for k, (x, y) in enumerate(zip(a[n], b.get(n, []))):
        if x.shape != y.shape: print(n, 'size', x.shape, y.shape); continue
        d = (x != y).any(2); t = f'{n} #{k} {x.shape[0]}: differ {int(d.sum())}'
        if n.startswith('m294') and 'LOD' not in n:
            z = np.load(P / f"work/outfit/final/painted/{'m294_head' if n.startswith('m294_head') else 'm294'}_part.npz"); s = x.shape[0]; q = z['part'].shape[0] // s; N = np.array([str(v) for v in z['names']]); c = z['cov'].reshape(s, q, s, q); u = z['part'].reshape(s, q, s, q); hit = {str(N[j]): int((d & (c & (u == j)).any((1, 3))).sum()) for j in range(len(N))}; t += f"; painted texels {({k_: v for k_, v in hit.items() if v})}; gutter only {int((d & ~c.any((1, 3))).sum())}"
        print(t)
