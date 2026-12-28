"""corpse.py: how high every body part of the corpse lies (last frame of Death = Dead), mm above the floor: lowest point, middle, and the lowest one over the last 10 frames of the fall."""
import sys
from posed import *
d = dict(np.load(P / 'work/c/M440.npz', allow_pickle=True)); part = d['parts'].astype(str); n = len(clip('Death')[0]); L = [pose(d, 'Death', i)[:, 1] for i in range(n - 10, n)]; B = A([J[k] for k in d['j'][np.arange(len(part)), d['w'].argmax(1)]]); print('corpse, frame', n - 1)
for name, k in sorted({**{'bone ' + b: B == b for b in set(B) if not b.startswith('Skirt')}, **{'part ' + p: part == p for p in set(part)}}.items()): print(f'{name:28s} lowest {L[-1][k].min():7.1f}  middle {np.median(L[-1][k]):7.1f}  lowest of the last ten frames {min(l[k].min() for l in L):7.1f}')
c = club('Death', n - 1)[0][:, 1]; print(f'club                         lowest {c.min():7.1f}  middle {np.median(c):7.1f}')
