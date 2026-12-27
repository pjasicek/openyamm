"""The detailed mesh in the clips' poses, for pictures: every part's fine surface takes the weights of its game part at the nearest point (four strongest joints), cached in work/high/posed.npz.
import detail; detail.view('Standing', 0, dir, ...) with the same words as posed.view; frame, not seconds. detail.py: builds the cache again."""
import sys
from posed import *
from nb import Tree, load as part_, W as WK
CACHE = WK / 'high/posed.npz'; RIDE = {'HelmRivets': 'B_Head', 'Lace': 'Cuirass'}
def build():
    V_, F_, M_, I_, Q_, N_, o = [], [], [], [], [], [], 0; T3 = lambda f: np.concatenate([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]) if f.shape[1] == 4 else f
    for i, f in enumerate(sorted((WK / 'parts').glob('*.npz'))):
        n = f.stem; p = part_(n); v = p.v
        if n == 'Skin': q_ = np.load(WK / 'high/Skin.npz'); p.v, p.f, p.m = q_['v'].astype(float), q_['f'], q_['m']; v = p.v      # without what lies under plate and helmet
        if RIDE.get(n, '').startswith('B_'): w = np.zeros((len(v), NJ)); w[:, ix[RIDE[n]]] = 1
        else:
            k = part == PARTS.index(RIDE.get(n, n)); fc = FC[k[FC].all(1)]; t = Tree(V, fc); w = np.zeros((len(v), NJ))
            for a in range(0, len(v), 60000):
                q, j, _ = t.near(v[a:a + 60000]); T = t.T[j]; A, B, C = (V[T[:, x]] for x in range(3)); e0, e1, e2 = B - A, C - A, q - A; d = lambda x, y: (x * y).sum(1); D = d(e0, e0) * d(e1, e1) - d(e0, e1) ** 2 + 1e-18; u = np.clip((d(e1, e1) * d(e2, e0) - d(e0, e1) * d(e2, e1)) / D, 0, 1); z = np.clip((d(e0, e0) * d(e2, e1) - d(e0, e1) * d(e2, e0)) / D, 0, 1 - u); w[a:a + 60000] = W[T[:, 0]] * (1 - u - z)[:, None] + W[T[:, 1]] * u[:, None] + W[T[:, 2]] * z[:, None]
        j = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, j, 1); q /= q.sum(1)[:, None]; f_ = pad_(p.f); V_.append(v); F_.append(np.where(f_ >= 0, f_ + o, -1)); M_.append(np.asarray(p.m).astype(str)); I_.append(j); Q_.append(q); N_.append(np.full(len(f_), i)); o += len(v); print(n, len(v), len(f_), flush=True)
    np.savez(CACHE, v=np.concatenate(V_).astype('f4'), f=np.concatenate(F_).astype('i4'), m=np.concatenate(M_), j=np.concatenate(I_).astype('i2'), w=np.concatenate(Q_).astype('f4'), n=np.concatenate(N_).astype('i2'), names=[f.stem for f in sorted((WK / 'parts').glob('*.npz'))])
def pad_(f): f = np.asarray(f); return f if f.shape[1] == 4 else np.c_[f, -np.ones(len(f), int)]
D = None; CLIPS = np.load(P / 'work/clips.npz')
def meshes_(R, p, only=None):
    global D
    if D is None: D = dict(np.load(CACHE).items())
    A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); v = np.zeros((len(D['v']), 3))
    for k in range(4): j = D['j'][:, k]; v += D['w'][:, k:k + 1] * (np.einsum('nab,nb->na', A[j], D['v']) + t[j])
    m = np.ones(len(D['f']), bool) if only is None else np.isin(D['n'], [i for i, x in enumerate(D['names']) if str(x).startswith(only)]); sw_ = np.load(WK / 'props/parts/Sword.npz'); i = ix['Sword']; o = [(v, D['f'][m], D['m'][m])]
    if only is None or 'Sword' in only: o.append((sw_['v'] @ R[i].T + p[i], sw_['f'], sw_['m']))
    return o
def view(clip, f, d, only=None, at=None, off=(0, 0, 0), **k):
    R, p = CLIPS[clip + '|R'][f].astype(float), CLIPS[clip + '|p'][f].astype(float); k.setdefault('up', (0, 0, 1)); k['up'] = np.asarray(k['up'], float) * [-1, 1, 1]; d = np.asarray(shot.DIR[d] if isinstance(d, str) else d, float) * [-1, 1, 1]      # as in the game: sword in his left hand
    if at: k['center'] = p[ix[at]] * [-1, 1, 1] + off
    if k.get('center') is not None: k['center'] = np.asarray(k['center'], float) * [-1, 1, 1]
    return shot.small(shot.view(meshes_(R, p, only), d, **k)[:, ::-1])
if __name__ == '__main__': build()
