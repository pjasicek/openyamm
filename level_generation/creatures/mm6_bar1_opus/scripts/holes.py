"""Back faces seen from outside, as the game would leave them out: every vertex-sized look from many sides, counted per part, over the poses. holes.py [clip:frame ...]"""
import sys
from PIL import Image
from anim import *
from rast import view
d = np.load(P / 'work/clips.npz'); PO = [x.split(':') for x in sys.argv[1:]] or [('Standing', 0), ('Walking', 6), ('Sprint', 3), ('Attack', 10), ('Attack', 20), ('Cast', 15), ('Hit', 5), ('Fidget', 30), ('Fidget', 58), ('Death', 6), ('Death', 14), ('Death', 24), ('Dead', 0)]
base = np.array([x.split('.')[0] for x in r.g['parts']]); part = r.g['part'][F[:, 0]]; ids = np.stack([(part // 7) / 10, (part % 7) / 10, np.full(len(part), .5)], 1); T_ = {}
for c, f in PO:
    f = int(f); X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; at = (X.min(0) + X.max(0)) / 2; o = {}
    for az in range(0, 360, 45):
        for el in (-15, 15, 50):
            a = math.radians(az); e = math.radians(el); D = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); up = np.array([-math.sin(a) * math.sin(e), math.cos(a) * math.sin(e), math.cos(e)]); s = 900; px = 1.9 / s
            g = np.stack(np.meshgrid(np.arange(-.95, .95, px * 2), np.arange(-.95, .95, px * 2)), -1).reshape(-1, 2); rt_ = np.array([math.cos(a), math.sin(a), 0]); O = at + D * 3 + g[:, :1] * rt_ + g[:, 1:] * up
            t, i, h = TREE.ray(O, -D) if False else Tree(X, F).ray(O, -D); hit = np.flatnonzero(i >= 0); i = i[hit]; n = np.cross(X[F[i, 1]] - X[F[i, 0]], X[F[i, 2]] - X[F[i, 0]]); b = (n * D).sum(1) < 0
            for k, m in zip(*np.unique(part[i[b]], return_counts=True)): o[k] = max(o.get(k, 0), int(m)); T_.setdefault(k, {}); [T_[k].__setitem__(q, T_[k].get(q, 0) + 1) for q in i[b][part[i[b]] == k]]
    print(c, f, 'back faces seen, 4 mm dots, worst view:', {str(r.g['parts'][k]): v for k, v in sorted(o.items(), key=lambda q: -q[1]) if v > 3})
for k, q in T_.items():
    top = sorted(q.items(), key=lambda z: -z[1])[:5]; print(str(r.g['parts'][k]), sum(q.values()), [(v, (1e3 * r.V[F[j]].mean(0)).round().astype(int).tolist()) for j, v in top])
