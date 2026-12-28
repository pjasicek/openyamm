"""Paint, step 1: the accepted shape -> work/frozen (once): rig.npz, the detailed parts, and the props as props_<Sword|Arrows>.npz. UVs, bakes, paint and far levels read only from there; clips may still change.
freeze.py go. The flank arrow stands 1 m beside the other in the frozen file (SHIFT), so that they never shade each other."""
import hashlib, shutil, sys
from geo import *
F = P / 'work/frozen'; SHIFT = np.array([1., 0, 0])
if sys.argv[1:] != ['go']: sys.exit('freezes for good: freeze.py go')
if (F / 'rig.npz').exists(): sys.exit('already frozen')
F.mkdir(parents=True, exist_ok=True); shutil.copy2(P / 'work/rig.npz', F / 'rig.npz')
for f in sorted((P / 'work').glob('s_*.npz')): shutil.copy2(f, F / f.name)
for out, src in (('Sword', [('sword', '', 0)]), ('Arrows', [('arrow_high', 'High.', 0), ('arrow_flank', 'Flank.', 1)])):
    V, T, PT, SF, pn, n0 = [], [], [], [], [], 0
    for s, pre, k in src:
        z = np.load(F / f's_{s}.npz', allow_pickle=True)
        for n in map(str, z['names']): v, f = z[n + '|lv'] + SHIFT * k, z[n + '|lf']; V.append(v); T.append(f + n0); PT.append(np.full(len(v), len(pn))); SF.append(np.full(len(f), n.split('.')[0] not in ('Blade', 'Guard', 'Feather'))); pn.append(pre + n); n0 += len(v)
    np.savez(F / f'props_{out}.npz', v=np.concatenate(V), f=np.concatenate(T), part=np.concatenate(PT), soft=np.concatenate(SF), parts=np.array(pn))
s = ''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.name}\n' for x in sorted(F.glob('*.npz'))); (F / 'sums.txt').write_text(s); print(s)
