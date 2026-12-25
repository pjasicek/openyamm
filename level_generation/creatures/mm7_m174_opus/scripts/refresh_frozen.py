"""refresh_frozen.py: after a clip round, takes the new weights, joints and clips into work/frozen, only if vertices and triangles are the frozen ones (the UVs stay valid). Updates sums.txt."""
import hashlib, os, shutil; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen'; a, b = np.load(P / 'work/rig.npz'), np.load(F / 'rig.npz')
for k in ('v', 'f', 'part', 'mat'): assert np.array_equal(a[k], b[k]), k + ' changed: the UVs would not fit'
for f in ('rig.npz', 'clips.npz'): shutil.copyfile(P / 'work' / f, F / (f + '.new')); os.replace(F / (f + '.new'), F / f)
(F / 'sums.txt').write_text(''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.name}\n' for x in sorted(F.glob('*.npz')))); print('frozen geometry identical, weights and clips refreshed')
