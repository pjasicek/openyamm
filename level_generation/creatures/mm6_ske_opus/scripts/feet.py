"""Feet of every clip on the real body, on the keys and half way between them: turn of foot and toes per frame (world and against the parent), heel in the shin (foot against shin and calf bone; .5 mm is the accuracy of the distance fields),
gap of each toe from its metatarsal, lowest point against the floor on keys and half keys (the game blends), side of the ankle the heel is on, big toe inward. feet.py [clip...] -> work/feet.txt, last line ok or FAIL"""
import sys, numpy as np, export, clips, between
from rig import *
from bones import Bones
from scipy.spatial import cKDTree
parts, names = body(); W = {n: v for (v, *_), n in zip(parts, names)}; K = sys.argv[1:] or ['Attack', 'Death', 'Dead', 'Hit', 'Fidget', 'Standing', 'Walking', 'Running', 'Sprint']; C = clips.clips(K); B = Bones(('LeftFoot', 'RightFoot', 'LeftLeg', 'RightLeg')); B.pose(bindR(), JX); rest = {S: B.depth(S + 'Foot', S + 'Leg') * 1000 for S in ('Left', 'Right')}; bad = []; out = []
ang = lambda A: np.degrees(Ro.from_matrix(np.swapaxes(A[:-1], 1, 2) @ A[1:]).magnitude()); d0 = {}
for S in 'LR':
    for i in range(5): d, j = cKDTree(W[f'Meta.toe{i}.{S}']).query(W[f'Toe.{i}a.{S}']); d0[S, i] = d.min() * 1000
for k in K:
    R, p = export.full(k, C[k]); n = len(R); BR, Bp = between.both(R, p); half = lambda j: T.mix(R[:-1, j], R[1:, j], .5); line = [f'== {k}']
    for S in ('Left', 'Right'):
        s = S[0]; f, t, l = JI[S + 'Foot'], JI[S + 'ToeBase'], JI[S + 'Leg']; rel = lambda a, b: np.swapaxes(R[:, a], 1, 2) @ R[:, b]; w = [ang(R[:, f]), ang(R[:, t]), ang(rel(l, f)), ang(rel(f, t))]; deep = []; hd = []; gaps = np.zeros((n, 5)); g = 1 if s == 'L' else -1
        for i in range(n * 2 - 1):
            Q, q = BR[i], Bp[i]        # odd i: half way between two keys, as the game blends them
            B.pose(Q, q); deep.append(B.depth(S + 'Foot', S + 'Leg') * 1000); hv = W[f'Foot.heel.{s}']; hd.append(-B.dist(S + 'Leg', (hv - JX[f]) @ Q[f].T + q[f]).min() * 1000)
        for i in range(5):
            m, a = W[f'Meta.toe{i}.{s}'], W[f'Toe.{i}a.{s}']
            for h in range(n): gaps[h, i] = cKDTree((m - JX[f]) @ R[h, f].T + p[h, f]).query((a - JX[t]) @ R[h, t].T + p[h, t])[0].min() * 1000
        heel = np.einsum('fba,b->fa', R[:, l], [0, 0, 0]) if 0 else np.einsum('fba,fbc,c->fa', R[:, l], R[:, f], np.array([-.27 * g, .963, 0])); big = np.einsum('fba,fbc,c->fa', R[:, l], R[:, f], np.array([-g, 0, 0.]))      # in the shin's own frame: heel backwards (+y or up), big toe towards the other leg
        fl = np.min([((np.vstack([v for (v, _, _, J_, _) in parts if np.ndim(J_) == 0 and J_ == q_]) - JX[q_]) @ np.swapaxes(BR[:, q_], 1, 2))[..., 2].min(1) + Bp[:, q_, 2] for q_ in (f, t)], 0) * 1000
        open_ = gaps.max(1) - max(d0[s, i] for i in range(1, 5)); o = [f'turn foot {w[0].max():.0f}@{w[0].argmax()} toes {w[1].max():.0f}@{w[1].argmax()}, against parent {w[2].max():.0f}@{w[2].argmax()} {w[3].max():.0f}@{w[3].argmax()}', f'heel in shin {max(hd):.1f} mm at {int(np.argmax(hd)) / 2:g} (below 0: apart), ankle joint {max(deep):.1f} (rest {rest[S]:.1f})', f'toe gaps mm {" ".join(f"{x:.1f}" for x in gaps.max(0))} worst at {int(gaps.max(1).argmax())} (rest ' + ' '.join(f'{d0[s, i]:.1f}' for i in range(5)) + ')', f'under the floor: keys {fl[::2].min():.1f} at {int(fl[::2].argmin())}, half keys {fl[1::2].min():.1f} at {int(fl[1::2].argmin()) + .5}', f'big toe inward {-(-big[:, 0] * g).max() if 0 else (big[:, 0] * -g).min():.2f}']
        if max(x.max() for x in w[:3]) > 60 or w[3].max() > 30: bad.append(f'{k} {S} turns')
        if max(hd) > .5 or max(deep) > rest[S] + 4: bad.append(f'{k} {S} heel in shin')
        if (gaps - np.array([d0[s, i] for i in range(5)])).max() > 3.5: bad.append(f'{k} {S} toe gap')
        if fl.min() < -3: bad.append(f'{k} {S} under the floor')
        line.append(f'  {S:5s} ' + ' | '.join(o))
    out.append('\n'.join(line)); print(out[-1], flush=True)
print('RESULT', 'ok' if not bad else 'FAIL ' + '; '.join(bad))
(P / f'work/feet{"_" + "_".join(sys.argv[1:]) if sys.argv[1:] else ""}.txt').write_text('\n'.join(out + ['RESULT ' + ('ok' if not bad else 'FAIL ' + '; '.join(bad))]))
