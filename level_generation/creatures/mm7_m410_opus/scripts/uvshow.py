"""uvshow.py <set...>: the frozen layouts as pictures, by part colour -> work/tmp/uv_<set>.png"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
import raster, sets
P = Path(__file__).resolve().parents[1]
for w in sys.argv[1:]:
    N = 1024; R = raster.load(w, 2048); c = np.random.default_rng(4).uniform(60, 255, (len(sets.NAMES) + 1, 3)); c[-1] = 20; q = np.load(P / f'work/frozen/geo_{w}.npz'); a = c[R['part']]; a[(R['face'] >= 0) & q['inner'][R['face']]] *= .4; Image.fromarray(a.astype('u1')).resize((N, N)).save(P / f'work/tmp/uv_{w}.png'); T = q['v'][q['f']]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); u = q['uv'] * sets.SIZE[w]; e, g = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; d = np.sqrt(np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / np.maximum(A, 1e-12)); fam = np.array(sets.FAM)[q['part']]
    print(w, 'texels per mm', {f: round(float(np.average(d[fam == f], weights=A[fam == f] + 1e-12)) / 1000, 2) for f in np.unique(fam)}, 'fill', round(float((R['face'] >= 0).mean()), 3), 'faces without texels', int(len(q['f']) - len(np.unique(R['face'][R['face'] >= 0]))))
