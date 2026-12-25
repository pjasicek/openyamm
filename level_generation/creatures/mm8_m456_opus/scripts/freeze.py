"""freeze.py: the accepted mesh, clips and detailed parts -> $WORKDIR/frozen (once; UVs, bakes, paint and LODs read only from there), turned into the game's figure on the way: the workshop is right-handed,
here everything is mirrored (x -> -x, .L <-> .R, B_L_ <-> B_R_, faces turned round), so the frozen dragon hunter has the sword in his LEFT hand and export.py writes him as he is.
Only after the lead's word: freeze.py go. WORKDIR=work/trial freeze.py go: a rehearsal."""
import hashlib, os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / os.environ.get('WORKDIR', 'work'); F = WD / 'frozen'; MX, DZ = np.diag([-1., 1, 1]), np.diag([1., 1, -1])
if sys.argv[1:] != ['go']: sys.exit('freezes for good: only after the lead has said so (freeze.py go)')
if (F / 'rig.npz').exists(): sys.exit('already frozen')
sw = lambda n: n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_'); ps = lambda n: n[:-1] + dict(L='R', R='L')[n[-1]] if n[-2:] in ('.L', '.R') else n
def turned(f):                                             # faces the other way round; -1 stays the last corner of a triangle
    f = np.asarray(f)
    if f.shape[1] == 3: return f[:, ::-1]
    q = f[:, 3] >= 0; o = f.copy(); o[q] = f[q][:, ::-1]; o[~q, :3] = f[~q][:, 2::-1]; return o
(F / 'parts').mkdir(parents=True, exist_ok=True); (F / 'props').mkdir(exist_ok=True)
g = dict(np.load(P / 'work/rig.npz')); keep = {k: g[k] for k in ('v', 'w', 'f', 'part', 'mat', 'parent')}; keep.update(v=g['v'] @ MX, f=turned(g['f']), n=g['n'] @ MX, names=np.array([sw(str(x)) for x in g['names']]), parts=np.array([ps(str(x)) for x in g['parts']]), pos=g['pos'] @ MX, R=MX @ g['R'] @ DZ); np.savez(F / 'rig.npz', **keep)
c = dict(np.load(P / 'work/clips.npz')); np.savez_compressed(F / 'clips.npz', **{k: MX @ v @ DZ if k.endswith('|R') else v @ MX if k.endswith('|p') else v for k, v in c.items()})
def part(src, dst, M):
    d = dict(np.load(src)); [d.__setitem__(k, d[k] @ M) for k in ('v', 'lv') if k in d and d[k].ndim == 2]; [d.__setitem__(k, turned(d[k])) for k in ('f', 'lf') if k in d and d[k].ndim == 2]; np.savez(dst, **d)
for f in sorted((P / 'work/parts').glob('*.npz')): part(f, F / 'parts' / (ps(f.stem) + '.npz'), MX)
part(P / 'work/props/parts/Sword.npz', F / 'props/Sword.npz', DZ)
s = ''.join(f'{hashlib.sha256((F / n).read_bytes()).hexdigest()}  {n}\n' for n in ('rig.npz', 'clips.npz')); (F / 'sums.txt').write_text(s); print(s, 'parts', len(list((F / 'parts').glob('*.npz'))))
