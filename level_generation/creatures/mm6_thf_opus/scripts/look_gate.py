"""Head turned to the limits of the binding (yaw 40, up 20, down 8, and both together) on top of Standing, Walk2, Fidget and the attacks: face, hair and hood against mantle, clothes, hands and daggers, on the
real meshes. Neck and head share the turn as in the game (look_check.py). Prints crossing triangles and saves the poses for strip.py (work/look.npz: clip Look<Clip>, frames in the order of TURNS).
blender -b -P look_gate.py -- [yaw up down]"""
import sys, math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion, Matrix
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; YAW, UP, DN = [float(x) for x in a[:3]] if len(a) > 2 else (40, 20, 8); g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = [str(x) for x in g['parts']]; V, W, T, BR, Bp = g['v'], g['w'], g['f'], g['R'], g['pos']; fp = np.array(PT)[g['part'][T[:, 0]]]; NK, HD = ix['Bip01 Neck'], ix['Bip01 Head']; BL = {'R': ix['Ybasesword'], 'L': ix['Ybasedagger']}
TURNS = [(y, p) for p in (0, UP, -DN) for y in (0, YAW, -YAW)]; hw = W[:, HD][T].min(1); skin = (fp == 'Skin') & (hw > .5); hair = np.array([x.startswith(('Strand', 'Fringe', 'Ring')) for x in fp]); hood = fp == 'Hood'; lin = [str(x) for x in g['mats']].index('lining'); outer = (fp == 'Cloak') & (g['mat'] != lin); hands = np.array([x.startswith(('Hand', 'Bracer')) for x in fp]); suit = np.isin(fp, ('Vest', 'Under', 'Strap', 'Sleeve.L', 'Sleeve.R'))
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
out = {}
for k in ('Standing', 'Walk2', 'Fidget', 'Attack', 'Attack2', 'AttackRanged'):
    n = len(c[k + '|R']); fr = [0] if k == 'Standing' else np.linspace(0, n - 1, 13).round().astype(int)[:-1]; print('==', k)
    for ti, (y, p) in enumerate(TURNS):
        res = {}
        for f in fr:
            R, q = c[k + '|R'][f].copy(), c[k + '|p'][f].copy(); S = c[k + '|S'][f]; ax, an = (Quaternion((0, 0, 1), math.radians(y)) @ Quaternion((1, 0, 0), -math.radians(p))).to_axis_angle(); h = np.array(Matrix.Rotation(an / 2, 3, ax)); q[HD] = q[NK] + h @ (q[HD] - q[NK]); R[NK] = h @ R[NK]; R[HD] = h @ h @ R[HD]; A = R @ BR.transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (q - np.einsum('jab,jb->ja', A, Bp)); dag = np.zeros(len(T), bool)
            for s in 'LR': dag |= (fp == f'Dagger.{s}') & (S[BL[s]] > .5)
            B = {'mantle': outer, 'clothes': suit, 'hands': hands, **({'daggers': dag} if dag.any() else {})}; B = {n_: tree(X, T[m]) for n_, m in B.items()}
            for nm, m in (('face', skin), ('hair', hair), ('hood', hood)):
                t_ = tree(X, T[m])
                for n_, b in B.items():
                    if nm == 'hood' and n_ in ('mantle', 'clothes'): continue
                    o = len(t_.overlap(b))
                    if o: res.setdefault(f'{nm} x {n_}', []).append((o, int(f)))
            if k == 'Standing' or f == fr[len(fr) // 2]: [out.setdefault(f'Look{k}|{z}', []).append(v) for z, v in (('R', R), ('p', q), ('S', S))]
        print(f'   yaw {y:4.0f} pitch {p:4.0f} (+ up):', {n_: max(v) for n_, v in res.items()} or 'clear')
np.savez_compressed(P / 'work/look.npz', **{k: np.array(v) for k, v in out.items()})
