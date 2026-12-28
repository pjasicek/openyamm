"""pic.py out.png <part prefixes, comma> <views, comma> [x0,x1,z0,z1 | c=x,y,z,wide] [low] [plain]: clay picture of parts, views of shot.DIR in one row."""
import sys
from nb import *
import shot
a = sys.argv; pre = a[2].split(','); names = [f.stem for f in sorted((W / 'parts').glob('*.npz')) if any(f.stem.startswith(p) for p in pre) or a[2] == 'all']; low = 'low' in a; ms = [(p.lv, p.lf, p.lm) if low and p.lv is not None else (p.v, p.f, p.m) for p in map(load, names)]; kw = {}
if low == 0 and 'body' in a[2]: pass
for x in a[4:]:
    if x.startswith('c='): q = list(map(float, x[2:].split(','))); kw = dict(center=q[:3], wide=q[3])
    elif ',' in x: kw = dict(box=tuple(map(float, x.split(','))))
shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], h=1600, plain='plain' in a, **kw)) for d in a[3].split(',')]), a[1])
