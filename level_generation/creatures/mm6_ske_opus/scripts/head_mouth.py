"""head_mouth.py: after a change of the dark of the mouth alone (same number of corners and faces): it goes into frozen without new UVs, every corner keeps the texture place it had; stops if anything else differs"""
import shutil, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1] / 'work'; a, b = np.load(W / 'frozen/body.npz'), np.load(W / 'head/body.npz'); names = a['parts'].astype(str); D = list(names).index('Dark.mouth'); assert a['v'].shape == b['v'].shape and a['f'].shape == b['f'].shape and np.array_equal(a['w'], b['w']) and np.array_equal(a['part'], b['part'])
dv = np.abs(a['v'] - b['v']).max(1) > 1e-9; df = (a['f'] != b['f']).any(1); assert (a['part'][dv] == D).all() and (a['part'][a['f'][df][:, 0]] == D).all() and (b['part'][b['f'][df]] == D).all(), 'more than the dark of the mouth differs'
for k in ('Body', 'Head'):
    g = dict(np.load(W / f'frozen/geo_{k}.npz')); 
    if k == 'Head':
        m = np.flatnonzero(g['part'] == D); uv = {}; [uv.setdefault(int(v), u) for i in m for v, u in zip(g['f'][i], g['uv'][i])]      # texture place of every corner before
        for i in m:
            if df[g['fid'][i]]: g['f'][i] = b['f'][g['fid'][i]]; g['uv'][i] = [uv[int(v)] for v in g['f'][i]]
        g['v'] = b['v']; t = g['v'][g['f'][m]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g['n'][m] = (n / np.linalg.norm(n, axis=1, keepdims=True))[:, None]
    g['v'] = b['v']; np.savez(W / f'frozen/geo_{k}.npz', **g)
shutil.copy2(W / 'head/body.npz', W / 'frozen/body.npz'); [shutil.copy2(W / 'head/s_skull.npz', x) for x in (W / 'frozen/s_skull.npz', W / 's_skull.npz')]; print('moved', int(dv.sum()), 'corners and changed', int(df.sum()), 'faces of the dark of the mouth, nothing else')
