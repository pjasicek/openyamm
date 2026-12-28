"""grip2.py <folder>: Attack: each hand and forearm against the rock and against his own legs, millimetres (clay); the wrist path"""
import sys
from geo import *
fx = sys.argv[1]; g = dict(np.load(P / fx / 'rig.npz')); c = np.load(P / fx / 'clips.npz'); nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; ix = {n: i for i, n in enumerate(nm)}; V, W, F, PT = g['v'], g['w'], g['f'].astype(int), g['part']; b = Mesh.load(P / 'work/boulder.npz').p['Boulder'][:2]; RT = Tree(b[0], tri(b[1])); J = ix['Boulder']; R_, p_ = c['Attack|R'], c['Attack|p']
def sk(k): R, p = R_[k], p_[k]; return np.einsum('vj,jab,vb->va', W, R @ g['R'].transpose(0, 2, 1), V) + W @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos']))
def sd(T, Y): d = T.near(Y, 9.)[0]; i = np.zeros(len(Y), bool); m = d < .15; i[m] = T.inside(Y[m]) if m.any() else i[m]; return np.where(i, -d, d)
w_ = lambda *k: W[:, [i for i, x in enumerate(nm) if x.startswith(k)]].sum(1); leg = w_('B_L_Thigh', 'B_L_Calf', 'B_L_Foot', 'B_L_Toe', 'B_R_Thigh', 'B_R_Calf', 'B_R_Foot', 'B_R_Toe'); LF = F[(leg[F].min(1) > .6) & np.isin(PT[F[:, 0]], [pn.index(x) for x in ('Skin', 'Boot') if x in pn])]; o = {}
for s in 'LR':
    h = np.flatnonzero((w_(f'B_{s}_Hand', f'B_{s}_Finger') > .6) & (PT == pn.index('Skin'))); a = np.flatnonzero((w_(f'B_{s}_Forearm') > .6)); pal = np.flatnonzero((W[:, ix[f'B_{s}_Hand']] > .8) & (PT == pn.index('Skin'))); A = []
    for k in range(4, 31):
        X = sk(k); q = sd(RT, (X[h] - p_[k, J]) @ R_[k, J]) if k > 5 else np.ones(1); q2 = sd(RT, (X[pal] - p_[k, J]) @ R_[k, J]) if k > 5 else np.ones(1); d, i, z, _, n = Tree(X, LF).near(X[np.r_[h, a]], .06); s_ = ((X[np.r_[h, a]] - z) * n).sum(1); s_ = np.where(i < 0, 1, s_); A.append((k, round(q.min() * 1e3), int((q < .004).sum()), round(q2.min() * 1e3), round(s_.min() * 1e3)))
    print(s, 'frame: deepest in the rock, points touching, palm nearest, into his own legs\n ', ' '.join(f'{k}:{x}/{n}/{y}/{z if z < 100 else "-"}' for k, x, n, y, z in A))
