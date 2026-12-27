"""Strips of finished clips without Blender: film.py <clip> <frames: a-b/step or a,b,c> <dirs front,left,...> [h=330] [wide=2.2] [z=.95] [follow]  -> work/film/<clip>.png"""
import sys
from posed import *
a = sys.argv[1:]; k = a[0]; kw = dict(x.split('=') for x in a[3:] if '=' in x); c = np.load(P / 'work/clips.npz'); R, p = c[k + '|R'], c[k + '|p']; n = len(R)
if '-' in a[1]: r, *s = a[1].split('/'); f0, f1 = r.split('-'); fr_ = list(range(int(f0), (int(f1) if f1 else n - 1) + 1, int(s[0]) if s else 1))
else: fr_ = [int(x) for x in a[1].split(',')]
(P / 'work/film').mkdir(exist_ok=True); strip(R, p, [f for f in fr_ if f < n], a[2].split(','), P / f'work/film/{kw.get("out", k)}.png', h=int(kw.get('h', 330)), wide=float(kw.get('wide', 2.2)), z=float(kw.get('z', .95)), ao=int(kw.get('ao', 1)), follow='follow' in a)
