"""Quick clay pictures of modelling steps without Blender: pic.py <out.png> <a.npz,b.npz> [view:height[:x,y,z[:res]]] ... ; views as in film.py or az/el. skip=Name,.. leaves parts out, only=.. keeps; two=1 draws back faces too."""
import sys; import numpy as np; import fast
from pathlib import Path
P = Path(__file__).resolve().parents[1]; A = {'front': (0, 0), 'tq': (-40, 0), 'tqr': (40, 0), 'left': (90, 0), 'right': (-90, 0), 'back': (180, 0), 'btq': (140, 0), 'btr': (-140, 0), 'top': (0, 80), 'low': (0, -25), 'high': (30, 40)}
opt = dict(a.split('=') for a in sys.argv[3:] if '=' in a); V, F, C = [], [], []; n = 0; has = lambda k, l: any(k.startswith(x) for x in l.split(','))
for f in sys.argv[2].split(','):
    q = np.load(P / 'work' / f)
    for k in sorted({x.rsplit('|', 1)[0] for x in q.files if x.endswith('|v')}):
        if 'skip' in opt and has(k, opt['skip']) or 'only' in opt and not has(k, opt['only']): continue
        V.append(q[k + '|v']); F.append(q[k + '|f'].reshape(-1, 3) + n); C.append(q[k + '|c'].reshape(-1, 3)); n += len(V[-1])
V, F, C = np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(C); g = float(opt.get('gain', 1.3)); row = []; rows = []
for a in [x for x in sys.argv[3:] if '=' not in x]:
    if a == '/': rows.append(row); row = []; continue
    q = a.split(':'); az, el = A[q[0]] if q[0] in A else map(float, q[0].split('/')); h = float(q[1]) if len(q) > 1 and q[1] else 2.2; at = [float(x) for x in q[2].split(',')] if len(q) > 2 and q[2] else [0, 0, 1.05]; r = int(q[3]) if len(q) > 3 else int(opt.get('res', 600)); row.append(fast.draw(V, F, 1 - (1 - np.clip(C, 0, 1)) ** g, az, el, at, h, r, cull='two' not in opt))
fast.save(rows + [row], sys.argv[1])
