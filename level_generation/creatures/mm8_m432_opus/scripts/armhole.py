"""armhole.py [clips.npz] [clip ...]: how much of the armholes one can look into. On every frame rays from the player's eye, from 45 degrees left and right and from both sides (5 mm apart, back faces are let through as in the
game); counted per view: rays that end on the dark ground of an armhole (`hole`), on the open inside of a shoulder plate (`plate`) and on nothing but back faces of the breastplate (`thru`). RIG=<rig.npz>: another body than work/rig.npz."""
import sys
from posed import *
from nb import Tree
from multiprocessing import get_context
a = sys.argv[1:]; src = a.pop(0) if a and a[0].endswith('.npz') else P / 'work/clips.npz'; z = np.load(src); C_ = {k: z[k] for k in z.files}; names = a or sorted({k.split('|')[0] for k in C_}); PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]
KIND = np.where((FP == 'Breast') & (MAT == 'mail'), 1, np.where(np.isin(FP, ('Pauldron.L', 'Pauldron.R')) & (MAT == 'lining'), 2, 0)); BRE = FP == 'Breast'; ST = .005; VW = dict(eye=None, q_l=(1, -1, 0), q_r=(-1, -1, 0), left=(1, 0, 0), right=(-1, 0, 0))
def one(j):
    n, f = j; X = skin(C_[n + '|R'][f:f + 1], C_[n + '|p'][f:f + 1])[0]; t = Tree(X, FC); p = C_[n + '|p'][f]; c = (p[ix['B_L_UpperArm']] + p[ix['B_R_UpperArm']]) / 2; g_ = np.arange(-.36, .36, ST); gx, gy = (q.ravel() for q in np.meshgrid(g_, g_)); r = []
    for d in VW.values():
        if d is None: e = np.array([0, -2.35, 160 / 143.97]); w = -unit(c - e); u = unit(np.cross(Z, w)); v = np.cross(w, u); D = unit(c + gx[:, None] * u + gy[:, None] * v - e); O = np.repeat(e[None], len(D), 0)
        else: w = unit(np.array(d, float)); u = unit(np.cross(Z, w)); v = np.cross(w, u); O = c + gx[:, None] * u + gy[:, None] * v + w * 1.5; D = np.repeat(-w[None], len(O), 0)
        live = np.arange(len(O)); k = np.zeros(len(O), int); inside = np.zeros(len(O), bool)
        for _ in range(12):
            if not len(live): break
            s, i, _uv = t.rays(O[live], D[live], 9.); h = i >= 0; k[live[~h]] = np.where(inside[live[~h]], 3, 0); live, s, i = live[h], s[h], i[h]; front = (t.N[i] * D[live]).sum(1) < 0; k[live[front]] = KIND[i[front]]; b = ~front; inside[live[b]] |= BRE[i[b]]; O[live] = O[live] + D[live] * (s + 1e-5)[:, None]; live = live[b]
        r.append([(k == q).sum() for q in (1, 2, 3)])
    return r
if __name__ == '__main__':
    J = [(n, f) for n in names for f in range(len(C_[n + '|R']))]
    with get_context('fork').Pool(6) as q: r = np.array(q.map(one, J, 4))
    print(f'rays 5 mm apart, views {list(VW)}; per clip: worst frame and mean of the rays into hole / plate / through the breast')
    for n in names:
        m = np.array([j[0] == n for j in J]); x = r[m]; print(f'{n:9s}' + ' | '.join(f'{v:5s}' + ' '.join(f'{w} {x[:, i, k].max():4d} f{x[:, i, k].argmax():<2d} {x[:, i, k].mean():5.0f}' for k, w in enumerate(('hole', 'plate', 'thru'))) for i, v in enumerate(VW)))
        if 'table' in __import__('os').environ.get('SHOW', ''): [print(f'   f{f:<2d}', x[f].tolist()) for f in range(len(x))]
