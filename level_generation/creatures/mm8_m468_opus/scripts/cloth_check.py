"""Vest, front flaps, webbing and trouser hems in motion (after opus_wave/motion_trace cloth_motion.py and robe_wobble.py, made to read the clay GLB): cloth_check.py <glb>
Per clip and part, in the space of what carries it: wobble = distance from the path smoothed over five frames; top speed; share of points that turn back on themselves between two frames."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from fk import *
g = G('', sys.argv[1]); j = g.j; sk = j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); names = [g.n[k]['name'] for k in sk['joints']]
m = next(m for m in j['meshes'] if m['name'] in ('LOD0', 'M468')); c = lambda k: np.concatenate([g.acc(p['attributes'][k]) for p in m['primitives']]); V, JJ, W = c('POSITION').astype(float), c('JOINTS_0').astype(int), c('WEIGHTS_0').astype(float); W /= W.sum(1, keepdims=True); dom = np.array(names)[JJ[np.arange(len(V)), W.argmax(1)]]; mat = np.concatenate([[j['materials'][p['material']]['name']] * g.j['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']]); H = np.c_[V, np.ones(len(V))]
if m['name'] == 'M468':      # the painted model has two materials only: the part of each vertex comes from the frozen mesh, by its place
    from scipy.spatial import cKDTree
    z_ = np.load(Path(__file__).resolve().parents[1] / 'work/frozen/rig.npz'); d_, i_ = cKDTree(z_['v'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T).query(V); assert d_.max() < 1e-4, d_.max(); mat = np.array([str(x) for x in z_['parts']])[z_['part'][i_]]
SEL = {'back piece': (np.char.startswith(dom, 'B_Vest'), 'B_Spine2'), 'front flaps': (np.char.startswith(dom, 'B_Flap'), 'B_Spine1'), 'web left': (np.char.find(dom, 'L_Web') > 0, 'B_L_UpperArm'), 'web right': (np.char.find(dom, 'R_Web') > 0, 'B_R_UpperArm'), 'hem left': (np.char.startswith(mat, 'Trousers') & np.char.startswith(dom, 'B_L_Calf'), 'B_L_Calf'), 'hem right': (np.char.startswith(mat, 'Trousers') & np.char.startswith(dom, 'B_R_Calf'), 'B_R_Calf')}
for a in j['animations']:
    n = a['name']
    if n in ('Standing', 'Dead', 'Walking', 'Running'): continue
    t, w = g.world(n); M = np.stack([w[b] @ ib[k] for k, b in enumerate(names)], 1); X = np.stack([np.einsum('vk,vkij,vj->vi', W, M[f][JJ], H)[:, :3] for f in range(len(t))]); loop = n in ('Walk2', 'Jog', 'Sprint')
    for lab, (s, b) in SEL.items():
        if not s.any(): print(n, lab, 'no points'); continue
        q = w[b]; R = q[:, :3, :3] / np.linalg.norm(q[:, :3, :3], axis=1, keepdims=True); L = np.einsum('fji,fvj->fvi', R, X[:, s] - q[:, None, :3, 3]) * 1e3; k = np.array([1, 4, 6, 4, 1]) / 16; pad = np.concatenate([L[-3:-1], L, L[1:3]]) if loop else np.concatenate([L[:1]] * 2 + [L] + [L[-1:]] * 2); sm = sum(k[i] * pad[i:i + len(L)] for i in range(5)); wob = np.linalg.norm(L - sm, axis=2); d = np.diff(L, axis=0); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100
        print(f'{n:8}{lab:12} wobble mm 95% {np.percentile(wob, 95):5.1f} max {wob.max():5.1f} at {t[wob.max(1).argmax()]:.2f} | top {np.percentile(sp, 99):4.0f} mm/frame | turning back, worst frame {rev.max():3.0f} %, frames over 20 %: {int((rev > 20).sum())}')
