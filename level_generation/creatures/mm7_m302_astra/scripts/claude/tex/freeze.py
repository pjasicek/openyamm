"""freeze.py: the accepted grey mesh (work/claude/shape.npz, high.npz, club) -> work/tex/frozen, in metres, z up, facing -y (as Blender has the GLB), split into named parts with their material.
Also marks for every face how open it is to the eye in eleven poses: 0 = never seen (lining: small on the atlas, no paint), else the largest share of free directions."""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
from pathlib import Path
D = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(D), str(D.parent)]
from ren import *
import bvh
F_ = P / os.environ.get('WORKDIR', 'work/tex') / 'frozen'; (F_ / 'parts').mkdir(parents=True, exist_ok=True); TO = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]).T * .001       # (x, y, z) mm, y up -> (x, -z, y) m
MAP = dict(vest='Vest hide', edge='Edge fleece', armhole='Armhole fleece', shirt='Shirt knit', yoke='Yoke knit', sleeve='Sleeve knit', brace='Bracer bracer', rivets='Rivets stud', belt='Belt belt', stud='Stud stud', buckle='Buckle buckle', leg='Leg suede', seat='Seat suede', laces='Laces lace',
           cuff='Cuff fleece', boot='Boot boot', sole='Sole sole', palm='Hand skin', hook='Cap felt', face='Skin skin', nose='Skin skin', lid='Skin skin', ear='Skin skin', throat='Skin skin', lip='Skin lip', mouth='Skin dark', nares='Skin dark', eye='Eye eye', iris='Eye iris', pupil='Eye pupil', beard='Beard hair', lock='Locks hair', tache='Tache hair', nape='Nape hair', brow='Brow hair')
def base(t): return t[1:] if t[0] in 'RL' and t[1:2].islower() else t
def place(t, x): q, m = MAP[base(t)].split(); return (q + '.' + t[0] if base(t) != t and q != 'Skin' else q + '.' + 'RL'[int(x > 0)] if q == 'Eye' else q), m
a = np.load(W / 'shape.npz', allow_pickle=True); v, f, T = a['v'].astype(float), a['f'], a['tags'].astype(str); fx = v[f][:, :, 0].mean(1); pm = [place(T[q[0]], x) for q, x in zip(f, fx)]; parts = sorted({p for p, m in pm}) + ['Club']; fp = np.array([parts.index(p) for p, m in pm]); vp = np.zeros(len(v), int); vp[f] = fp[:, None]; bones = a['bones'].item(); names = list(bones)
w = np.zeros((len(v), len(names)))
for i, d in enumerate(a['w']):
    for k, x in d.items(): w[i, names.index(k)] = x
g = Fig(P / 'export/mm7_m302_c.glb'); seen = np.zeros(len(f)); mid = v[f].mean(1); rng = np.random.default_rng(1)
gf = np.asarray(g.F[:len(f)]); order = None                        # the GLB groups vertices by material: find its faces again by bind position
from scipy.spatial import cKDTree
gm = g.v[gf].mean(1) * 1000; dd, ix = cKDTree(gm).query(mid); assert dd.max() < .05, dd.max()
for clip, k in (('Standing', 0), ('Attack', 8), ('Attack', 15), ('Attack', 20), ('Attack', 28), ('Walking', 8), ('Walking', 24), ('Fidget', 35), ('Hit', 8), ('Death', 18), ('Dead', 0)):
    X, N = g.pose(g.at(clip, k / 30)); X = X * 1000; t = bvh.Tree(X, g.F); tri = X[gf][ix]; n = unit(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]))
    for b in ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
        o = np.einsum('k,nkj->nj', b, tri) + n * .8; hit = np.zeros(len(f)); m = 40
        for _ in range(m): d = rng.normal(size=o.shape); d = unit(unit(d) + n * 1.02); _, i, _ = t.ray(o, d, 4000.); hit += i < 0
        seen = np.maximum(seen, hit / m)
np.savez(F_ / 'rig.npz', v=v @ TO, f=f, w=w, part=vp, mat=np.array([m for p, m in pm]), parts=np.array(parts), names=np.array(names), pos=np.array([bones[k][1] for k in names], float) @ TO, seen=seen)
h = np.load(W / 'high.npz'); acc = {}
for t in dict.fromkeys(k[:-2] for k in h.files):
    x, q = h[t + '_v'].astype(float), h[t + '_f'].astype(int)
    if base(t) in ('eye', 'iris', 'pupil'): continue
    p, m = place(t, 0); acc.setdefault(p, []).append((x @ TO, q, m))
for p, L in acc.items():
    o = 0; V, Q, M = [], [], []
    for x, q, m in L: V.append(x); Q.append(np.c_[q + o, np.full(len(q), -1)]); M += [m] * len(q); o += len(x)
    np.savez(F_ / 'parts' / (p + '.npz'), v=np.vstack(V), f=np.vstack(Q), m=np.array(M))
c = np.load(W / 'club_high.npz'); cv, cf, *_ = geom(G('', CLUB)); np.savez(F_ / 'parts/Club.npz', v=c['v'] @ TO, f=np.c_[c['f'], np.full(len(c['f']), -1)], m=np.array(['wood'] * len(c['f'])), lv=cv * 1000 @ TO, lf=np.c_[cf, np.full(len(cf), -1)], lm=np.array(['wood'] * len(cf)))
ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2e6
print('parts', len(parts), 'faces', len(f), 'area m2', ar.sum().round(2), 'never seen', (seen == 0).sum(), ar[seen == 0].sum().round(2), 'little seen', ((seen > 0) & (seen < .05)).sum(), ar[(seen > 0) & (seen < .05)].sum().round(2))
for i, p in enumerate(parts[:-1]): m = fp == i; print(f'{p:12s} {m.sum():5d} {ar[m].sum():.3f} hidden {ar[m & (seen == 0)].sum() / ar[m].sum():.2f}')
