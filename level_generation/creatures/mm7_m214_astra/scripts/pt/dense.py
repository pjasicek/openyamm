"""The detailed mesh for the bake: skin subdivided twice, hair with every strand groove, vest and trousers before thinning; the same shaping of limbs (cr/swell.py) and length of leg (cr/tall.py) as the game mesh.
-> work/pt/dense.npz: <name>_v, <name>_f for Skin, Hair, Vest, Trousers"""
import sys
from common import *
sys.path.insert(0, str(P / 'scripts/cr'))
from skin import *
import geom as G, dress, hair as HR
from swell import part_of, swell
from common import P, OUT, nrm
g = np.load(P / 'work/rig.npz', allow_pickle=True); g0 = np.load(P / 'work/cr/rig_base.npz', allow_pickle=True); NMS = [str(x) for x in g['names']]
def tall(v, arm):
    an, kn, hp = (g0['pos'][NMS.index(f'B_L_{n}')][2] for n in ('Foot', 'Calf', 'Thigh')); v = v.copy(); v[:, 2] += np.where(arm, .010, np.interp(v[:, 2], [an, kn, hp], [0, .008, .010])); return v
o = {}; K = Skin(2); v = K.X.copy(); lo = v[:, 2] < .09; v[lo, 2] = np.maximum(v[lo, 2] - .0080 * ss(.085, .012, v[lo, 2]), .0003); PT = np.array([part_of(x, w) for x, w in zip(v, K.W)]); v, _ = swell(v, PT); arm = np.char.startswith(PT, 'Arm') | np.char.startswith(PT, 'Mail') | np.char.startswith(PT, 'Hand') | (PT == 'Chest'); o['Skin'] = (tall(v, arm), tris(K.F))
H = HR.Hair(Skin(0)); hv, hf, _ = HR.dense(H); o['Hair'] = (tall(hv, np.ones(len(hv), bool)), hf)
c = dress.shells(Skin(2)); m = c['vest']; o['Vest'] = (tall(m.X, np.ones(len(m.X), bool)), m.F); m = c['trousers']; v, _ = swell(m.X, np.where(m.X[:, 0] > 0, 'Leg.L', 'Leg.R').astype('U8')); o['Trousers'] = (tall(v, np.zeros(len(v), bool)), m.F)
np.savez(OUT / 'dense.npz', **{f'{k}_{x}': y for k, q in o.items() for x, y in zip('vf', q)}); print({k: len(q[1]) for k, q in o.items()})
from scipy.spatial import cKDTree
M_ = np.array([str(x) for x in g['mats']])[g['mat']]
for k, q in o.items(): i = np.unique(g['f'][M_ == k]); d = cKDTree(q[0]).query(g['v'][i])[0]; print(k, 'game points to the nearest detailed point mm p50 p95 max', (1000 * np.percentile(d, [50, 95, 100])).round(2))
