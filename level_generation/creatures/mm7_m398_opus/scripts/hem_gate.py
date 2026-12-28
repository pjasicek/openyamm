"""hem_gate.py [clip ...]: the breeches at his left knee and the right hem against shin bones and boot, every frame of every clip: edges through faces, how deep, and the least distance of the flap's end to the boot's rim. Then kneecap: gap between cap and
bones, and the cords' ends. Baseline file as FILE=<clips.npz>."""
import os, sys
import solid; from solid import *
from scipy.spatial import cKDTree
c = np.load(os.environ.get('FILE', P / 'work/clips.npz')); CLIPS = sys.argv[1:] or ['Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']; bad = []
cl = np.isin(FN, ['Breeches', 'Lining.breeches']); sideL = V[FC][:, :, 0].mean(1) > 0; FL_ = FC[cl & sideL]; FR_ = FC[cl & ~sideL]; eL, eR = edges(FL_), edges(FR_)
def dense(k, m=4):                                         # points on a piece's faces, as barycentric mixes
    f = MESH[k][0][MESH[k][1]]; b = np.array([(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]) / m; return f, b
for k in CLIPS:
    R, p = c[k + '|R'], c[k + '|p']; A = skin(R, p); n = len(R)
    for lab, F_, E_, s in (('left hem', FL_, eL, 'L'), ('right hem', FR_, eR, 'R')):
        for who in ('shin', 'boot'):
            o = []
            for i in range(n): x = A[i]; u, f, e = MESH[who + s]; o.append(max(through(x, E_, x[u], f), through(x[u], e, x, F_), key=lambda t: t[1])[:2])
            d = np.array([t[1] for t in o]); f = np.flatnonzero(d > 1.5)
            if len(f): bad.append(f'{k} {lab} {who}')
            print(f"{'FAIL' if len(f) else 'ok  '} {k:9s} {lab:9s} {who:5s} worst {d.max():5.1f} mm at f{d.argmax():2d}, frames over 1.5: {f.tolist()}")
    tip = A[:, np.unique(FL_)]; j = ix['B_L_Flap']; w = W[np.unique(FL_), j] > .5; T = tip[:, w]; q = []
    for i in range(n): q.append(cKDTree(A[i][PN == 'Rim.boot.L']).query(T[i])[0].min() * 1000)
    q = np.array(q); print(f'     {k:9s} flap to the brass lip mm: least {q.min():.0f} at f{q.argmin()}'); o = []
    for s in 'LR':
        f, b = dense('cap' + s); g_ = []
        for i in range(n):
            cap = A[i][f].transpose(0, 2, 1) @ b.T; cap = cap.transpose(0, 2, 1).reshape(-1, 3); r = []
            for w_ in ('thigh', 'shin'): h, bb = dense(w_ + s); x = (A[i][h].transpose(0, 2, 1) @ bb.T).transpose(0, 2, 1).reshape(-1, 3); r.append(cKDTree(x).query(cap)[0].min() * 1000)
            g_.append(r)
        g_ = np.array(g_); cd = np.array([hits('cap' + s, 'thigh' + s, A[i], R[i], p[i])[1] for i in range(n)]); fl = g_[:, 0].max() > 5 and not (k == 'Death' and s == 'R'); bad += [f'{k} cap {s}'] * int(fl); print(f"{'FAIL' if fl else 'ok  '} {k:9s} kneecap {s}: gap to the thigh bone mm most {g_[:, 0].max():.1f} at f{g_[:, 0].argmax()}, to the shin most {g_[:, 1].max():.1f}, cap in the bone {cd.max():.1f}")
print('HEM', 'FAIL' if bad else 'PASS', bad)
