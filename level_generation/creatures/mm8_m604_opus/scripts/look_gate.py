"""The head at the look limits (LIM=yaw,pitch; default 25,10,4), shared half and half by neck and head as the engine does: look_gate.py <picture.png>.
Numbers: how much deeper head and neck go into collar and chest than without the look, stretch of the neck. Picture: corners from front, side, back."""
import sys
from anim import *
from rast import view
from boards_util import lab
from PIL import Image
d = np.load(P / 'work/clips.npz'); nk, hd = ix['B_Neck'], ix['B_Head']; HS = kin('B_Head'); NS = kin('B_Neck'); K = BASE[F[:, 0]]; mov = np.flatnonzero(r.W[:, NS].sum(1) > .6); TR_ = F[(K == 'Skin') & (r.W[F][:, :, NS].sum(2) < .3).all(1)]; MT = np.flatnonzero(BASE == 'Mantle'); HF = F[(K == 'Head')]
E = np.unique(np.sort(np.concatenate([HF[:, [0, 1]], HF[:, [1, 2]], HF[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); E, L0 = E[L0 > .006], L0[L0 > .006]
def look(R, p, yaw, pit):
    R2, p2 = R.copy(), p.copy(); a, b = np.radians(yaw) / 2, np.radians(pit) / 2; q = rz([a])[0] @ rx([b])[0]
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    c = p2[hd].copy()
    for j in HS: R2[j] = q @ R2[j]; p2[j] = c + q @ (p2[j] - c)
    return R2, p2
dep = lambda X, q_, f: np.maximum(-Tree(X, f).signed(q_, .06), 0)
LY, LP, LD = (int(x) for x in __import__('os').environ.get('LIM', '25,10,4').split(','))  # the limits to test: yaw, pitch up, pitch down
CO = [(y, t) for y in (0, LY, -LY) for t in (0, LP, -LD)]
for c in ('Standing', 'Walk2', 'Jog', 'Attack', 'Hit', 'Fidget'):
    R, p = d[c + '|R'], d[c + '|p']; o = {}
    for f in range(0, len(R), 15 if c in ('Standing', 'Fidget') else 4):
        X0 = r.skin(R[f:f + 1], p[f:f + 1])[0]; b0, b1 = dep(X0, X0[MT], HF), 0
        for y, t in CO:
            Q, q = look(R[f], p[f], y, t); X = r.skin(Q[None], q[None])[0]; m = np.maximum(dep(X, X[MT], HF) - b0, 0).max() * 1e3; st = (np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0).max()
            for k, v, lim in (('collar deeper in head or neck mm', m, 1.5), ('stretch', st, 2.2)):
                if v > max(lim, o.get(k, (0,))[0]): o[k] = (round(float(v), 1), 'yaw', y, 'pitch', t, 'frame', f)
    print(c, o or 'clean', flush=True)
if len(sys.argv) > 1 and '.png' in sys.argv[1]:
    rows = []; ck = np.isin(K, ('Mantle', 'LoinF', 'LoinB')); FF = np.vstack([F, F[ck][:, ::-1] + len(r.V)]); col = r.g['col'][r.g['part']]; col = np.vstack([col, col])
    for az, el in ((0, 5), (60, 10), (180, 15)):
        cells = []
        for y, t in CO: Q, q = look(d['Standing|R'][0], d['Standing|p'][0], y, t); X = r.skin(Q[None], q[None])[0]; cells.append(lab(view(np.vstack([X, X]), FF, col, az, el, (0, -.22, 1.62), .85, 400, cull=True), f'yaw {y} pitch {t}'))
        rows.append(np.concatenate(cells, 1))
    Image.fromarray(np.concatenate(rows)).save(P / sys.argv[1]); print(P / sys.argv[1])
