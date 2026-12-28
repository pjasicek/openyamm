"""After refit.py/shot.py: the moved rig and the clips under the frozen UVs. Triangles and their order are the same (checked), so UVs, texel tables, bakes and paint stay valid; the texel tables keep the places
of the painted mesh on purpose. relay.py: work/rig.npz, work/cr/clips.npz -> work/frozen"""
import hashlib, shutil, time
from common import *
a, b = np.load(F_ / 'rig.npz', allow_pickle=True), np.load(P / 'work/rig.npz', allow_pickle=True); assert np.array_equal(a['f'], b['f']) and np.array_equal(a['mat'], b['mat']) and np.array_equal(a['part'], b['part']), 'the triangles changed: freeze.py force and new UVs'
print('vertices moved', int((np.linalg.norm(a['v'] - b['v'], axis=1) > 1e-6).sum()), 'joints', len(b['names'])); shutil.copy2(P / 'work/rig.npz', F_ / 'rig.npz'); shutil.copy2(P / 'work/cr/clips.npz', F_ / 'clips.npz')
for s in SETS_: q = dict(np.load(F_ / f'geo_{s}.npz')); q['v'] = b['v']; np.savez(F_ / f'geo_{s}.npz', **q)
time.sleep(.05)
for f in OUT.glob('raster_*.npz'): f.touch()
t = ''.join(f'{hashlib.sha256((F_ / n).read_bytes()).hexdigest()}  {n}\n' for n in ('rig.npz', 'clips.npz')); (F_ / 'sums.txt').write_text(t); print(t)
