"""Pictures of a work/<name>.npz without Blender: look.py <name> <out.png> [views=front,left,back] [at=x,y,z] [size=1.9] [res=700] [objs=A,B] [wire=1] + <name> <out.png> ..."""
import sys; from pathlib import Path; import numpy as np; import fast
P = Path(__file__).resolve().parents[1]; V = {'front': (0, 4), 'back': (180, 4), 'left': (90, 4), 'right': (-90, 4), 'tq': (35, 6), 'tqr': (-35, 6), 'btq': (145, 6), 'btqr': (-145, 6), 'top': (0, 40), 'low': (-25, -20)}; J = [[]]
for x in sys.argv[1:]: J.append([]) if x == '+' else J[-1].append(x)
for a in J:
    kw = dict(x.split('=', 1) for x in a[2:]); vs, fs, cs, k = [], [], [], 0
    for n in a[0].split(','):
        d = np.load(P / f'work/{n}.npz'); names = sorted({x.split('|')[0] for x in d.files if x.endswith('|v')})
        if 'objs' in kw: names = [x for x in names if x in kw['objs'].split(',') or x.split('.')[0] in kw['objs'].split(',')]
        if 'skip' in kw: names = [x for x in names if x.split('.')[0] not in kw['skip'].split(',')]
        for x in names: v = d[x + '|v']; vs.append(v); fs.append(d[x + '|f'] + k); cs.append(d[x + '|c']); k += len(v)
    v, f, c = np.concatenate(vs), np.concatenate(fs), np.concatenate(cs); c = np.clip(np.asarray(c), 0, 1); at = [float(x) for x in kw.get('at', '0,0,.93').split(',')]
    if kw.get('clay'): c = np.tile([.45, .43, .40], (len(f), 1))
    r = [fast.draw(v, f, c, *(V[x] if x in V else [float(y) for y in x.split('/')]), at, float(kw.get('size', 1.95)), int(kw.get('res', 700)), cull=not kw.get('two'), persp=float(kw['persp']) if 'persp' in kw else None) for x in kw.get('views', 'front,left,back').split(',')]; fast.save([r], a[1])
