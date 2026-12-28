"""Step 9: the game mesh, rig, clips and detailed meshes are frozen here. Later steps read work/frozen only. freeze.py [clips] (clips: only the motion and the weights again, the triangles must be the same)."""
import shutil, sys
from geo import *
from PIL import Image
O = P / 'work/frozen'; O.mkdir(exist_ok=True)
if 'clips' in sys.argv:
    a, b = np.load(O / 'rig.npz'), np.load(P / 'work/rig.npz'); assert a['v'].shape == b['v'].shape and np.abs(a['v'] - b['v']).max() < 1e-6 and (a['f'] == b['f']).all(), 'another mesh'; [shutil.copy2(P / f'work/{n}.npz', O / f'{n}.npz') for n in ('rig', 'clips')]; print('clips and weights renewed'); sys.exit(0)
assert not (O / 'rig.npz').exists(), 'frozen already'
MN = ['skin', 'band', 'leather', 'gap', 'eye', 'tooth', 'mouth', 'hair', 'cloth', 'clothin', 'gold', 'stone', 'hole', 'blade', 'hilt']; ix = {n: i for i, n in enumerate(MN)}; o = dict(names=np.array(MN)); part = []
def put(n, v, f, mat, h=None, idn=None, it=(12, 90), k=.6):
    f = tri(f); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; e = edges(f); vn = vnorm(v, f); mat = np.full(len(v), ix[mat]) if isinstance(mat, str) else mat
    c = [((v - smooth(v, e, i, k)) * vn).sum(1) * 1e3 for i in it]      # mm by which the surface stands out (+) or lies in a fold (-), fine and broad
    o.update({n + '|v': v.astype('f4'), n + '|f': f.astype('i4'), n + '|m': mat.astype('u1'), n + '|c': np.stack(c, 1).astype('f4'), n + '|h': np.zeros(len(v), 'f4') if h is None else (h * 1e3).astype('f4'), n + '|i': np.zeros(len(v), 'f4') if idn is None else idn.astype('f4')}); part.append(n); print(n, len(v), len(f))
L = lambda f: {n: (np.asarray(v, float), q) for n, (v, q, c) in Mesh.load(P / f'work/{f}.npz').p.items()}
S = np.load(P / 'work/skin_w.npz'); s = L('skin')['Skin']; reg = S['reg'].astype(int); m = np.array([ix['skin'], ix['band'], ix['leather']])[reg]; m[S['hole'] > .6] = ix['gap']; m[(reg == 0) & (np.abs(S['h']) > .001)] = ix['gap']; put('Skin', *s, m, S['h'], S['idn'])
for n, q in L('head').items(): put(n, *q, 'eye' if n.startswith('Eye') else 'tooth' if n == 'Teeth' else 'skin')
MAT = dict(Mantle='cloth', LoinF='cloth', LoinB='clothin', Belt='gold', Stone='stone', Chain='gold', Armlet='gold', AnkleRing='gold', Knee='gold', Hair='hair', Ends='band')
for n, q in L('gear_hi').items(): put(n, *q, MAT[n.split('.')[0]], it=(4, 40))
for n, q in L('sword_hi').items(): put(n, *q, n.lower(), it=(8, 80))
o['parts'] = np.array(part); np.savez_compressed(O / 'high.npz', **o); [shutil.copy2(P / f'work/{n}.npz', O / f'{n}.npz') for n in ('rig', 'clips', 'sword_lo')]; print('FROZEN')
