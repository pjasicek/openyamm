"""What is seen from behind gets a turned copy: the game hides back faces, and the hair ends and torn hide are single layers. Looks at the skinned game mesh in many poses from many sides and copies every triangle whose back is the nearest surface. work/rig.npz -> work/rig_cover.npz (same arrays plus `cover`: the triangle each copy was made from). cover.py [least pixels]"""
import sys
from anim import *
from rast import view
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 4; d = dict(np.load(P / 'work/clips.npz')); hits = np.zeros(len(F))
pose_ = [('Standing', 0), ('Walking', 0), ('Walking', 9), ('Walking', 27), ('Jog', 5), ('Sprint', 2), ('Sprint', 7), ('Sprint', 12), ('Attack', 7), ('Attack', 16), ('Attack', 22), ('Attack', 31), ('Fidget', 40), ('Hit', 5), ('Death', 12), ('Death', 22), ('Death', 34), ('Dead', 0)]
ang = [(a, 0) for a in range(0, 360, 30)] + [(a, 35) for a in range(0, 360, 60)] + [(a, -25) for a in range(0, 360, 30)] + [(a, e) for a in range(0, 360, 90) for e in (60, -60)] + [(a, 85) for a in range(0, 360, 60)]
g0 = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); parts = [str(x) for x in g0['parts']]; ok = ~np.isin([parts[i].split('.')[0] for i in g0['part'][F[:, 0]]], ('Skin', 'Eye'))
def one(ck):
    c, k = ck; hits = np.zeros(len(F))
    k = min(k, len(d[c + '|R']) - 1); X = r.skin(d[c + '|R'][k][None], d[c + '|p'][k][None])[0]; at = (X.min(0) + X.max(0)) / 2; S = float(np.ptp(X, axis=0).max()) * 1.05; fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for a, e in ang:
        _, idx, _, _ = view(X, F, (1, 1, 1), a, e, at, S, 900, ss=1, buffers=True); q = np.bincount(idx[idx >= 0], minlength=len(F)); a_, e_ = math.radians(a), math.radians(e); dv = np.array([math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)]); hits = np.maximum(hits, q * (fn @ dv < 0))
    return hits * (3. if c in ('Standing', 'Walking', 'Hit', 'Dead') else 1.) * (hits >= MIN)      # seen longest
from multiprocessing import get_context
with get_context('fork').Pool(4) as po_: hits = np.max(po_.map(one, pose_, 1), axis=0)
pick = np.flatnonzero((hits >= MIN) & ok); pick = np.sort(pick[np.argsort(-hits[pick], kind='stable')][:11990 - len(F)]); print('COVER wanted', int(((hits >= MIN) & ok).sum()), 'made', len(pick), 'of', len(F), 'triangles seen from behind;', {p: int(np.sum([parts[i] == p for i in g0['part'][F[pick][:, 0]]])) for p in parts if any(parts[i] == p for i in g0['part'][F[pick][:, 0]])}, 'skin left alone', int(((hits >= MIN) & ~ok).sum()))
u, inv = np.unique(F[pick], return_inverse=True); g0['f'] = np.vstack([F, inv.reshape(-1, 3)[:, ::-1] + len(g0['v'])]); g0['cover'] = pick; g0['cover_v'] = u
for k in ('v', 'part', 'w'): g0[k] = np.concatenate([g0[k], g0[k][u]])
np.savez_compressed(P / 'work/rig_cover.npz', **g0); print('with copies', len(g0['f']), 'triangles')
