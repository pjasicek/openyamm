"""work/clip_<name>.npz -> work/clips.npz"""
import numpy as np
from rt import P
o = dict(np.load(P / 'work/clips.npz'))
for n in ('Attack', 'Hit', 'Walking', 'Running', 'Fidget', 'Death'):
    f = P / f'work/clip_{n}.npz'
    if f.exists(): d = np.load(f); o.update({k: d[k] for k in d.files})
np.savez(P / 'work/clips.npz', **o); print(sorted({k.split('|')[0] for k in o}))
