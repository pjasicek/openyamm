"""The head at the look limits (yaw 45, pitch 25), shared half and half by neck and head as the engine does: look_gate.py [picture.png].
Numbers: how much deeper collar, cape, necklace, shield and spear go into head and neck than without the look, and stretch of the neck skin. The picture shows the corners from the front, side and back."""
import sys
from anim import *
from geo import Mesh, tri, view
from paint import paint
from PIL import Image, ImageDraw
d = np.load(P / 'work/clips.npz'); nk, hd = ix['B_Neck'], ix['B_Head']; HS = kin('B_Head'); NS = kin('B_Neck'); hw = r.W[:, NS].sum(1); SK = F[BASE[F[:, 0]] == 'Skin']; HN = SK[hw[SK].min(1) > .35]; hang = np.nonzero(np.isin(BASE, ('Collar', 'Cape', 'CapeUnder', 'Necklace', 'Knot')))[0]
E = np.unique(np.sort(np.concatenate([HN[:, [0, 1]], HN[:, [1, 2]], HN[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); E, L0 = E[L0 > .006], L0[L0 > .006]
G = {n: Mesh.load(P / f'work/{n.lower()}.npz').p for n in ('Spear', 'Buckler')}; GV = {n: np.vstack([v for k, (v, f, c) in q.items() if not k.startswith('Strap')]) for n, q in G.items()}
def look(R, p, yaw, pit):
    R, p = R.copy(), p.copy(); a, b = np.radians(yaw) / 2, np.radians(pit) / 2; q = rz([a])[0] @ rx([b])[0]; R2, p2 = R.copy(), p.copy()
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    for j in HS: R2[j] = q @ R2[j]
    c = p2[hd].copy()
    for j in HS: p2[j] = c + q @ (p2[j] - c)
    return R2, p2
def dep(X, q_, f, lim=.05): dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
if __name__ == '__main__':
    bad = 0
    for c in ('Standing', 'Walk2', 'Jog', 'Attack', 'Cast', 'Hit', 'Fidget'):
        R, p = d[c + '|R'], d[c + '|p']; o = {}
        for f in range(0, len(R), 15 if c in ('Standing', 'Fidget') else 3):
            X0 = r.skin(R[f:f + 1], p[f:f + 1])[0]; b0 = dep(X0, X0[hang], SK)
            for y in (0, 45, -45):
                for t in (0, 25, -25):
                    Q, q = look(R[f], p[f], y, t); X = r.skin(Q[None], q[None])[0]; dv = np.maximum(dep(X, X[hang], SK) - b0, 0); i = dv.argmax(); g = {n: dep(X, GV[n] @ R[f, ix[n]].T + p[f, ix[n]], HN).max() for n in GV}; st = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0
                    for k, m, w in ((f'{BASE[hang[i]]}', dv[i] * 1e3, ''), *((n, v * 1e3, '') for n, v in g.items()), ('stretch', st.max(), '')):
                        if (m > 1.5) and m > o.get(k, (0,))[0]: o[k] = (round(float(m), 1), 'yaw', y, 'pitch', t, 'frame', f)
        print(c, o or 'clean')
    if len(sys.argv) > 1:
        rows = []; col = r.g['col'][r.g['part']]; KS = r.g['parts'][r.g['part'][F[:, 0]]].astype(str); pt = paint(KS)
        for c, f, az in (('Standing', 0, 0), ('Standing', 0, 90), ('Standing', 0, 180), ('Walk2', 6, 40), ('Attack', 13, 30), ('Fidget', 40, 180)):
            row = []
            for y, t in ((0, 0), (45, 0), (-45, 0), (0, 25), (0, -25), (45, 25), (-45, -25)):
                Q, q = look(d[c + '|R'][f], d[c + '|p'][f], y, t); X = r.skin(Q[None], q[None])[0]; im = Image.fromarray((np.clip(view(X, F, col, az, 6, q[hd] + [0, 0, .02], .62, 330, wh=1., cull=True, paint=pt, rest=r.V), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{c} f{f} yaw {y} pitch {t} (+ = down)', fill=(255, 235, 140)); row.append(np.asarray(im))
            rows.append(np.concatenate(row, 1))
        Image.fromarray(np.concatenate(rows, 0)).save(P / sys.argv[1]); print(P / sys.argv[1])
