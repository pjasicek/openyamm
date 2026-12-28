"""shadow.py <out dir>: the four shadow meshes: only what makes the outline (no linings, belt, teeth, eyes, tufts), a little inside the surface so that nothing stands out of the colour mesh."""
import multiprocessing, sys; from pathlib import Path; OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; sys.argv[1:] = ['1']; import shape as S; from src import *
def one(l):
    a = S.D['shadow']; b = a[str(l)]; r = S.build(2, {**a['all'], **b}, False); f = r['f']; key, inv = np.unique(f.ravel(), return_inverse=True); f = inv.reshape(-1, 3); x, w, lab = r['v'][key], r['w'][key], np.empty(len(key), 'U12'); lab[f.ravel()] = r['lab'].repeat(3); n = S.normals_v(x, f); d = np.full(len(x), b['in']); thin = np.array([q.split('.')[0] in ('Web', 'Hand', 'Ear') or q.startswith('Spine') for q in lab]); d[thin] = np.minimum(d[thin], .002); y = x - n * d[:, None]
    top = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, top, 1); top[ww == 0] = 0; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); np.savez(Path(OUT) / f'S{l}.npz', p=y @ C.T, n=n @ C.T, uv=np.zeros((len(y), 2)), j=top, w=ww / ww.sum(1, keepdims=True), f=f); return f'S{l} {len(f)} triangles {len(y)} vertices'
if __name__ == '__main__':
    Path(OUT).mkdir(parents=True, exist_ok=True)
    with multiprocessing.get_context('fork').Pool(4) as p: print('\n'.join(p.map(one, range(4))))
