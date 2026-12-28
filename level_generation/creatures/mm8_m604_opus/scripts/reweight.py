"""Step 8c: better skin weights for the mantle: which joints each of its points follows, so that the 17 joints can take the shapes of the cloth of drape.py (Attack, Death) and still those of all other clips. Needs work/tmp/fit_<clip>.npz made without
contact (WC=0). reweight.py -> work/tmp/weights.npz"""
import fit
from fit import *
from scipy.optimize import nnls
from scipy.spatial import cKDTree
sim = dict(np.load(P / 'work/tmp/clips_sim.npz')); W0 = np.load(P / 'work/tmp/rig_w1.npz')['w'][MV]; CJ = [ix[x] for x in ('B_Spine1', 'B_Neck', 'B_L_Clavicle', 'B_R_Clavicle', 'B_L_UpperArm', 'B_R_UpperArm')] + list(J); Y, T, Q = [], [], []
def add(R, p, X, w):
    A = R[:, CJ] @ r.BR[CJ].transpose(0, 2, 1); Y.append(np.einsum('fjab,vjb->fvja', A, A_[:, None] - r.Bp[CJ][None]) + p[:, None][:, :, CJ]); T.append(X); Q.append(np.full(len(R), w))
old = lambda R, p: np.stack([np.einsum('vj,vja->va', W0, np.einsum('jab,vjb->vja', a @ r.BR.transpose(0, 2, 1), A_[:, None] - r.Bp[None]) + b[None]) for a, b in zip(R, p)])
for c in ('Attack', 'Death'):
    z = np.load(P / f'work/tmp/fit_{c}.npz'); add(z['R'], z['p'], z['wish'], 1.)
for c, st in (('Standing', 30), ('Walk2', 2), ('Jog', 2), ('Sprint', 2), ('Hit', 2), ('Fidget', 6)): R, p = sim[c + '|R'][::st], sim[c + '|p'][::st]; add(R, p, old(R, p), 3. if c != 'Standing' else 6.)
Y, T, Q = np.concatenate(Y), np.concatenate(T), np.sqrt(np.concatenate(Q)); nw = len(MV); LA = float(os.environ.get('LA', .12)) * math.sqrt(len(Q)); W1 = np.zeros((nw, len(CJ)))
def fitw(v, js): M = np.vstack([(Y[:, v][:, js] * Q[:, None, None]).transpose(0, 2, 1).reshape(-1, len(js)), 1e3 * np.ones((1, len(js))), LA * np.eye(len(js))]); b = np.r_[(T[:, v] * Q[:, None]).ravel(), 1e3, LA * W0[v][CJ][js]]; return nnls(M, b)[0]
for v in range(nw): W1[v] = fitw(v, np.arange(len(CJ)))
tr = cKDTree(A_); nb = tr.query_ball_point(A_, .013); nb2 = [[] for _ in range(nw)]; [(nb2[a].append(b), nb2[b].append(a)) for a, b in e]
W1 = np.stack([W1[q].mean(0) for q in nb]); W1 = np.stack([.75 * W1[i] + .25 * W1[q].mean(0) if q else W1[i] for i, q in enumerate(nb2)])
W2 = np.zeros((nw, len(NM)))
for v in range(nw): W1[v] = W1[v] if USED[v, 0] else W0[v][CJ]; js = np.sort(np.argsort(-W1[v])[:4]); js = js[W1[v][js] > .015]; w = W1[v][js]; W2[v][np.array(CJ)[js]] = w / w.sum()
er = lambda W_: np.percentile(np.linalg.norm(np.einsum('vj,fvja->fva', W_[:, CJ], Y) - T, axis=2)[:96], [50, 95]).round(3); print('off the cloth m p50/p95 old', er(W0), 'new', er(W2), 'others max', np.linalg.norm(np.einsum('vj,fvja->fva', W2[:, CJ], Y) - T, axis=2)[98:].max().round(3), 'mantle weight', W0[:, J].sum().round(), W2[:, J].sum().round())
z_ = np.linalg.norm(np.einsum('vj,fvja->fva', W2[:, CJ], Y) - T, axis=2)[98:]; z0 = np.linalg.norm(np.einsum('vj,fvja->fva', W0[:, CJ], Y) - T, axis=2)[98:]; print('others: old', z0.max().round(3), 'new p50/p99', np.percentile(z_, [50, 99]).round(4), 'worst', np.unravel_index(z_.argmax(), z_.shape), 'left out of the joints', (1 - W0[:, CJ].sum(1)).max().round(3))
np.savez(P / 'work/tmp/weights.npz', w=W2)
