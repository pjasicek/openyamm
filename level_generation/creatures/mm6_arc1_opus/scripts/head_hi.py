"""head_hi.py: the fine Meshy head cut into hair and skin, in place (head_src.py), for head_bake.py -> work/head_hi.npz; the painted 100k version -> work/head_al.npz with its skin softened too."""
import numpy as np, sys
from pathlib import Path
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import head_src as hs
al = hs.load(); hi = np.load(P / 'work/head_src_hi.npz'); X = hs.place(hi['v'].astype(float)); f = hi['f']; f = f[X[f][..., 2].min(1) > 1.445]; T = cKDTree(al['v'][al['f']].mean(1)); _, i = T.query(X[f].mean(1)); out = {}
for n in ('hair', 'skin'): k = f[al[n][i]]; u, j = np.unique(k, return_inverse=True); v = X[u]; out['v_' + n] = (hs.soften(v) if n == 'skin' else v).astype('f4'); out['f_' + n] = j.reshape(-1, 3).astype('i4'); print(n, len(k))
for n in ('hair', 'skin'):
    k = al['f'][al[n]]; u, j = np.unique(k, return_inverse=True); v = al['v'][u]; out['av_' + n] = (hs.soften(v) if n == 'skin' else v).astype('f4'); out['af_' + n] = j.reshape(-1, 3).astype('i4'); out['auv_' + n] = (al['uv'][k] * [1, -1] + [0, 1]).astype('f4')      # Blender counts v upwards
np.savez(P / 'work/head_hi.npz', **out)
