"""see_clips.py [step]: see.py over posed frames of every clip"""
from mot import *
from see import see
import sys, collections
d = np.load(P / 'work/clips.npz'); st = int(sys.argv[1]) if len(sys.argv) > 1 else 6; tot = 0; DR = [(0, 10), (60, -20), (120, 15), (180, -10), (240, 15), (300, -20), (0, 60), (180, 60)]
for c in [k[:-2] for k in d.files if k.endswith('|R')]:
    R, p = d[c + '|R'], d[c + '|p']; X = skin(R[::st], p[::st]); C = collections.Counter(); w = (0, 0); n = 0; ex = {}
    for i, x in enumerate(X):
        o, m, pt = see(x, F_, part, PARTS, dirs=DR); C.update(o); n += m; s = sum(o.values()); w = max(w, (s, i * st))
        for q in pt: ex.setdefault(q[0], []).append((i * st, q[1], q[2]))
    print(f'{c:9s} rays {n:8d} holes {sum(C.values()):5d} worst {w[0]} at frame {w[1]}', dict(C.most_common(8)), {k: v[len(v) // 2] for k, v in ex.items() if C[k] > 12})
