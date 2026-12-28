"""freeze.py go: the accepted mesh, clips and detailed parts -> work/frozen (once). UVs, bakes, paint and far levels read only from there."""
import hashlib, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen'
if sys.argv[1:] != ['go']: sys.exit('freezes for good: freeze.py go')
if (F / 'rig.npz').exists(): sys.exit('already frozen')
(F / 'parts').mkdir(parents=True, exist_ok=True)
for n in ('rig.npz', 'clips.npz'): shutil.copy2(P / 'work' / n, F / n)
for f in sorted((P / 'work/parts').glob('*.npz')): shutil.copy2(f, F / 'parts' / f.name)
s = ''.join(f'{hashlib.sha256((F / n).read_bytes()).hexdigest()}  {n}\n' for n in ('rig.npz', 'clips.npz')); (F / 'sums.txt').write_text(s); print(s, 'parts', len(list((F / 'parts').glob('*.npz'))))
