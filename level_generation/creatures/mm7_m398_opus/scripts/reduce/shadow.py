"""shadow.py <out dir>: the four shadow meshes: only what makes the outline (no linings, teeth, ribs), one piece list, a little inside the surface so that nothing stands out of the colour mesh."""
import sys; from pathlib import Path; import numpy as np
from multiprocessing import Pool
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
def one(a_):
    l, OUT = a_
    sys.argv = ['x', '1']; import shape as S; a = S.D['shadow']; b = a[str(l)]; c = dict(a['all'], target=b['target'], least=b['least'], slab=b.get('slab', False), ring=b.get('ring', {}), tube=b.get('tube', {})); c['drop'] = {**a['all']['drop'], **b.get('drop', {})}; r = S.build(l, c, False); x, f = r['v'], r['f']; key, inv = np.unique(np.c_[f.ravel(), np.unique(r['lab'], return_inverse=True)[1].repeat(3)], axis=0, return_index=False, return_inverse=True); f = inv.reshape(-1, 3); x = x[key[:, 0]]; w = r['w'][key[:, 0]]
    fn = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); n = np.zeros_like(x); [np.add.at(n, f[:, i], fn) for i in range(3)]; n = S.unit_(n); size = np.zeros(len(x))
    for g in np.unique(key[:, 1]): k = key[:, 1] == g; q = x[k] - x[k].mean(0); size[k] = 2 * (np.linalg.svd(q, compute_uv=False)[-1] / np.sqrt(max(k.sum(), 1)))
    y = x - n * np.minimum(b['in'], .12 * size)[:, None]; top = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, top, 1); top[ww == 0] = 0; C = S.np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); np.savez(Path(OUT) / f'S{l}.npz', p=y @ C.T, n=n @ C.T, uv=np.zeros((len(y), 2)), j=top, w=ww / ww.sum(1, keepdims=True), f=f); return f'S{l} {len(f)} triangles {len(y)} vertices'
if __name__ == '__main__':
    OUT = sys.argv[1]; Path(OUT).mkdir(parents=True, exist_ok=True)
    with Pool(4) as p: print('\n'.join(p.map(one, [(l, OUT) for l in range(4)])))
