"""freeze.py go: rig, turned copies, clips, detailed meshes and rock -> work/frozen/ (once; the UVs and the paint hang on it). high.npz: every detailed part as triangles. freeze.py clips: only motion and weights again, the triangles must be the same."""
import shutil, sys
from geo import *
D = P / 'work/frozen'; D.mkdir(exist_ok=True)
if sys.argv[1:] == ['clips']:
    a, b = np.load(D / 'rig.npz', allow_pickle=True), np.load(P / 'work/rig.npz', allow_pickle=True); assert a['v'].shape == b['v'].shape and np.abs(a['v'] - b['v']).max() < 1e-6 and (a['f'] == b['f']).all(), 'another mesh'; [shutil.copy2(P / f'work/{n}.npz', D / f'{n}.npz') for n in ('rig', 'rig_cover', 'clips')]; print('clips and weights renewed'); sys.exit(0)
assert sys.argv[1:] == ['go'] and not (D / 'rig.npz').exists(), 'frozen already'; o = {}
for f in ('skin', 'gear_hi', 'boulder_hi'):
    for n, (v, q, _) in Mesh.load(P / f'work/{f}.npz').p.items(): o[n + '|v'] = np.asarray(v, 'f4'); o[n + '|f'] = tri(q).astype('i4')
np.savez(D / 'high.npz', **o); [shutil.copy2(P / f'work/{n}', D / n) for n in ('rig.npz', 'rig_cover.npz', 'clips.npz', 'boulder.npz', 'boulder_draw.npz', 'eye.npz', 'eye.json') if (P / f'work/{n}').exists()]; print('FROZEN', sorted(x.name for x in D.iterdir()))
