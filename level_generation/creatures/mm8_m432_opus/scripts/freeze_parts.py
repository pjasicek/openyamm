"""All parts at their final size (nb.final: the head 6 % smaller) -> work/frozen/parts/. Called by freeze.sh."""
from nb import *
for f in sorted((W / 'parts').glob('*.npz')):
    p = final(f.stem); d = dict(v=p.v.astype('f4'), f=p.f.astype('i4'), m=p.m)
    if p.lv is not None: d |= dict(lv=p.lv, lf=p.lf, lm=p.lm)
    np.savez(W / f'frozen/parts/{f.stem}.npz', **d)
