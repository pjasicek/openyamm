"""Triangles of the cloth that turn over in a pose and are seen from outside (a slit through which one looks into the trousers): their corners are drawn towards their neighbours, in the rest shape and in the weights, until they lie right. Works on work/rig.npz after rig.py, with the clips of work/clips.npz: untangle.py [rounds]"""
import sys
from motion import *
from nb import Tree, normals
from scipy.sparse import coo_matrix
r = dict(np.load(P / 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); mat = np.array([str(x) for x in r['mat']]); v, w, F = r['v'].astype(float), r['w'].astype(float), r['f']; v0 = v.copy(); NV_ = len(v)
POSES = [('Standing', 0), ('Dead', 0)] + [('Death', f) for f in range(8, 40, 4)] + [('Attack', f) for f in range(5, 48, 6)] + [(k, f) for k in ('Running', 'Sprint', 'Walking') for f in range(0, len(c[k + '|R']) - 1, 4)] + [('Hit', 5), ('Hit', 9), ('Fidget', 30)]
OUT = np.isin(mat, ('pants', 'vest')); g_ = F[OUT]; e = np.vstack([g_[:, [0, 1]], g_[:, [1, 2]], g_[:, [2, 0]]]); s, n_ = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = np.zeros(NV_, bool); rim[s[n_ == 1]] = True; e = np.vstack([s, s[:, ::-1]]); A_ = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(NV_, NV_)).tocsr(); A_.data[:] = 1; deg = np.maximum(np.asarray(A_.sum(1)).ravel(), 1)
DIR = [np.array([math.sin(math.radians(a)) * math.cos(math.radians(b)), -math.cos(math.radians(a)) * math.cos(math.radians(b)), math.sin(math.radians(b))]) for a in range(0, 360, 45) for b in (-10, 30, 65)]
def bad():
    hit = np.zeros(len(F)); worst = {}
    for k, f in POSES:
        Q = c[k + '|R'][f] @ BR.transpose(0, 2, 1); t_ = c[k + '|p'][f] - np.einsum('jab,jb->ja', Q, Bp); x = np.einsum('vj,jab,vb->va', w, Q, v, optimize=True) + w @ t_; fn = np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]]); T = Tree(x, F); ctr = x[F].mean(1); n = np.zeros(len(F))
        for d in DIR: m = np.flatnonzero(OUT & (fn @ d < -2e-6)); n[m] += T.rays(ctr[m] + d * 1e-3, np.repeat(d[None], len(m), 0), 3.)[1] < 0
        n[n < 2] = 0; hit += n; worst[k + str(f)] = int((n > 0).sum())      # one direction alone: the look past a hem
    return hit, worst
for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 10):
    h, wo = bad(); b = np.unique(F[h > 0]); print(it, 'triangles', int((h > 0).sum()), 'sum', int(h.sum()), {k: n for k, n in wo.items() if n > 2}, flush=True)
    if not len(b): break
    ring = np.unique(np.r_[b, A_[b].indices]); q = np.where(np.isin(ring, b), .55, .2)[:, None]; mv, mw = (A_ @ v) / deg[:, None], (A_ @ w) / deg[:, None]; free = ~rim[ring]; ok = deg[ring] > 2; v[ring] += (mv[ring] - v[ring]) * q * (free & ok)[:, None] * .8; w[ring] += (mw[ring] - w[ring]) * q * ok[:, None]; o = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, o, 0, 1); w /= w.sum(1)[:, None]
# skin that lies under the vest and comes through it in a pose goes deeper
SK_ = np.isin(np.arange(NV_), np.unique(F[mat == 'skin'])); VF = F[mat == 'vest']; tr = Tree(v, VF); nn = normals(v, F); sv = np.flatnonzero(SK_ & (np.abs(v[:, 0]) < .30) & (v[:, 2] > 1.0)); under = np.zeros(NV_, bool); under[sv] = tr.rays(v[sv], nn[sv], .035)[1] >= 0; push = np.zeros(NV_); CT = np.flatnonzero((mat == 'skin') & under[F].all(1))
for it in range(5):
    hit = np.zeros(len(F), int); vv = v - nn * push[:, None]
    for k, f in POSES:
        Q = c[k + '|R'][f] @ BR.transpose(0, 2, 1); t_ = c[k + '|p'][f] - np.einsum('jab,jb->ja', Q, Bp); x = np.einsum('vj,jab,vb->va', w, Q, vv, optimize=True) + w @ t_; T = Tree(x, F); fn = np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]])
        for d in DIR: m = CT[(fn[CT] @ d) > 0]; hit[m] += T.rays(x[F[m]].mean(1) + d * 1e-3, np.repeat(d[None], len(m), 0), 3.)[1] < 0
    b = np.unique(F[hit > 0]); print('skin through the vest', it, 'triangles', int((hit > 0).sum()))
    if not len(b): break
    push[b] += .005
push = np.minimum(push, .02); v = v - nn * push[:, None]
d = np.linalg.norm(v - v0, axis=1); print('moved points', int((d > .001).sum()), 'most mm', (d.max() * 1e3).round(1)); n2 = r['n'].copy(); k = np.isin(np.arange(NV_), F[np.isin(F, np.flatnonzero(d > 1e-6)).any(1)]); n2[k] = normals(v, F)[k]; r.update(v=v.astype(r['v'].dtype), w=w.astype(r['w'].dtype), n=n2); np.savez_compressed(P / 'work/rig.npz', **r)
