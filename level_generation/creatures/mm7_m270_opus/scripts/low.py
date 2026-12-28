"""Bones, skull, teeth and shoes of the game mesh: quadric collapse to the budget (MeshLab), parts nobody sees cut away first. The other parts come
clean from parts.py lo. Run with claude_shared/meshlab_venv. -> work/s_low.npz, work/s_high.npz"""
import sys, math
from pathlib import Path
import numpy as np, pymeshlab as ml
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import skel
BUD = {'Skull': 818, 'Jaw': 430, 'Bone.humerus.L': 112, 'Bone.ulna.L': 92, 'Bone.radius.L': 84, 'Blade.L': 224, 'Sinew.upperarm.L': 26, 'Sinew.forearm.L': 26, 'Hand.carpus.L': 66, 'Sinew.hand.L': 0, 'Shoe.L': 98}
FING = {0: 34, 1: 34, 2: 32, 3: 22}
def tri(q): return q if q.shape[1] == 3 else np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def clean(v, f): f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(-1, 3)
def thin(v, f, n, q=None, edge=True):
    if len(f) <= n: return v, f
    kw = {} if q is None else {'v_scalar_array': np.asarray(q, float)}; ms = ml.MeshSet(verbose=False); ms.add_mesh(ml.Mesh(v, f.astype(np.int32), **kw)); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.35, preserveboundary=edge, boundaryweight=1.0, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.0008, qualityweight=q is not None, autoclean=True); m = ms.current_mesh(); return clean(m.vertex_matrix().copy(), m.face_matrix().copy())
O = skel.SK; hi, lo, LAID = {}, {}, {}
for s in ('skull', 'arm', 'hand', 'neck', 'shoes'):
    z = np.load(P / f'work/s_{s}.npz')
    LAID.update({k: z[k] for k in z.files if k.startswith('low_')})
    for n in map(str, z['names']): hi[n] = z[n + '_v'], tri(z[n + '_f'])
for n, (v, f) in hi.items():
    c = v[f].mean(1) - O; q = None
    if 'low_' + n + '_v' in LAID: lo[n] = LAID['low_' + n + '_v'], LAID['low_' + n + '_f']; continue
    if n == 'Skull':
        qf = lambda v: (lambda p: .12 + .88 * ((p[:, 1] < -.045) & (p[:, 2] < .072)) + .5 * ((p[:, 1] < -.080) & (p[:, 2] < .066)) + .7 * ((p[:, 1] < -.078) & (np.abs(p[:, 2] - .036 - .42 * (np.abs(p[:, 0]) - .012)) < .010)))(v - O)
        v, f = thin(v, f, 9000, qf(v)); c = v[f].mean(1) - O; f = f[~((c[:, 2] > .074)) & ~(c[:, 1] > -.018)]      # the vault and the back are under crown and coif
        l = np.arange(len(v))
        for _ in range(200):
            m = l[f].min(1); k = l.copy(); [np.minimum.at(k, f[:, i], m) for i in range(3)]
            if (k == l).all(): break
            l = k
        u, k = np.unique(l[f[:, 0]], return_counts=True); f = f[l[f[:, 0]] == u[k.argmax()]]; v, f = clean(v, f); lo[n] = thin(v, f, BUD[n], qf(v), False); continue
    if n == 'Jaw': lo[n] = thin(v, f, BUD[n]); continue
    if n.startswith('Teeth'):
        T = np.load(P / 'work/p_teeth.npz')['up' if n.endswith('up') else 'low']; V, F = [], []                      # a tooth = open five-sided box with a worn edge
        for t in T:
            c_, w = t[:, :3] + O, t[:, 3]; a = math.atan2(t[0, 0], -t[0, 1] - .035); nn = np.array([math.sin(a), -math.cos(a), 0]); ss = np.array([math.cos(a), math.sin(a), 0]); o = sum(map(len, V)); R = [np.array([c_[i] - ss * w[i], c_[i] - ss * w[i] * .66 + nn * w[i] * .72, c_[i] + ss * w[i] * .66 + nn * w[i] * .72, c_[i] + ss * w[i]]) for i in (0, 1, 2)]; dz = np.sign(t[2, 2] - t[0, 2]) * .0010; R[2][:, 2] += dz; V += R; g = []
            for i in (0, 1):
                for j in range(3): p = o + i * 4 + j; g += [(p, p + 1, p + 5), (p, p + 5, p + 4)]
            g += [(o + 8, o + 9, o + 10), (o + 8, o + 10, o + 11)]; g = np.array(g); VV = np.concatenate(V); x = VV[g]; nr = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); cc = c_.mean(0) - nn * .002; g = np.where(((nr * (x.mean(1) - cc)).sum(1) < 0)[:, None], g[:, ::-1], g); F.append(g)
        lo[n] = np.concatenate(V), np.concatenate(F); continue
    if n.startswith('Neck.v'):
        i = int(n[6:])
        if i > 6 or i < 2: continue
        lo[n] = thin(v, f, 44); continue
    if n.startswith('Hand.f'): lo[n] = thin(v, f, FING[int(n[7])]); continue
    b = BUD.get(n, 60)
    if b: lo[n] = thin(v, f, b)
for lv, D in (('hi', hi), ('lo', lo)):
    z = np.load(P / f'work/s_parts_{lv}.npz')
    for n in map(str, z['names']): f = z[n + '_f']; v, f = clean(z[n + '_v'], np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])); D[n] = v, f
for nm, D in (('high', hi), ('low', lo)): np.savez_compressed(P / f'work/new_{nm}.npz', names=np.array(list(D)), **{n + '_v': v for n, (v, f) in D.items()}, **{n + '_f': f for n, (v, f) in D.items()})
[(P / f'work/new_{nm}.npz').replace(P / f'work/s_{nm}.npz') for nm in ('high', 'low')]; T = {n: len(f) * (2 if n.endswith('.L') else 1) for n, (v, f) in lo.items()}; st = sum(k for n, k in T.items() if n.startswith('Staff')); print('LOW body', sum(T.values()) - st, 'staff', st, sorted(T.items(), key=lambda x: -x[1])[:16], 'HIGH', sum(len(f) * (2 if n.endswith('.L') else 1) for n, (v, f) in hi.items()))
