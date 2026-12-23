"""Step 2c2: shares of the mail between trunk, arm and shoulder plate, solved on the poses of the clips so that no edge is pulled too far.
Starts from rig_mesh.py's weights, keeps the borders (sleeve hems with the arm, cut edges and belt with the trunk) and what the plates cover.
Reads work/clips.npz of the last round, rewrites the Mail rows of work/rig.npz (rigged.blend keeps the first weights). python3 with scipy."""
import json, sys, numpy as np
from pathlib import Path
from scipy.optimize import minimize
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; B, BR = g['pos'], g['R']; PN = np.array([str(x) for x in g['parts']])[g['part']]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
ids = np.nonzero(PN == 'Mail')[0]; i0 = ids[0]; F = g['f'][PN[g['f'][:, 0]] == 'Mail'] - i0; _, a, b = np.unique(np.round(g['v'][ids], 5), axis=0, return_index=True, return_inverse=True); b = b.ravel(); V = g['v'][ids][a]; W0 = g['w'][ids][a]; F = b[F]; n = len(V)
E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); long = L > .004; cnt = {}
for f in F:
    for k in range(3): e = tuple(sorted((f[k], f[k - 1]))); cnt[e] = cnt.get(e, 0) + 1
rim = np.zeros(n, bool); rim[[i for e, q in cnt.items() if q == 1 for i in e]] = True; of = np.arange(n)
for _ in range(80):
    for e, q in cnt.items():
        if q == 1: of[list(e)] = of[list(e)].min()
hem = np.zeros(n, bool)
for q in np.unique(of[rim]): m = (of == q) & rim; hem[m] = (np.abs(V[m, 0]) > .17).all()
# the three hosts of every vertex
side = np.where(V[:, 0] > 0, 'L', 'R'); T = np.zeros((n, len(NM))); A = np.zeros_like(T); C = np.zeros_like(T); tr = [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle')]; T[:, tr] = W0[:, tr]; low = T.sum(1) < .02; T[low, ix['B_Spine1']] = 1; o = np.argsort(T, 1)[:, :-2]; np.put_along_axis(T, o, 0, 1); T /= T.sum(1)[:, None]
for s in 'LR':
    m = side == s; p0, p1 = B[ix[f'B_{s}_UpperArm']], B[ix[f'B_{s}_Forearm']]; u = (V - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(.05, .75, u); A[m, ix[f'B_{s}_UpperArm']] = 1 - k[m]; A[m, ix[f'B_{s}_UpperArmTwist']] = k[m]; C[m, ix[f'B_{s}_Pauldron']] = 1
t0 = W0[:, tr].sum(1); c0 = (W0 * C).sum(1); a0 = np.maximum(0, 1 - t0 - c0)
FR = [(k, f) for k, st in (('Attack', 3), ('Death', 4), ('Running', 4), ('Sprint', 3), ('Hit', 5), ('Fidget', 12), ('Walk2', 8), ('Standing', 40)) for f in range(0, len(c[k + '|R']), st)]; PO = np.zeros((3, len(FR), n, 3))
for q, (k, f) in enumerate(FR):
    M = c[k + '|R'][f] @ BR.transpose(0, 2, 1); tt = c[k + '|p'][f] - np.einsum('jab,jb->ja', M, B)
    for h, H in enumerate((T, A, C)): PO[h, q] = np.einsum('vj,jab,vb->va', H, M, V, optimize=True) + H @ tt
# under the plates the mail stays with them: distance in from the edge that a plate covers
FP = g['f'][np.isin(PN[g['f'][:, 0]], ('Plate_front', 'Plate_back'))]; pv = g['v']; ce = pv[FP].mean(1); ang = lambda x: np.arctan2(x[:, 1] + .03, x[:, 0]); d = np.linalg.norm((V[:, None] - ce[None]), axis=2); cov = np.exp(-(d.min(1) / .016) ** 2) * (np.abs(V[:, 0]) < .172) * (np.hypot(V[:, 0], V[:, 1] + .03) < .185)
fixed = rim | (np.abs(V[:, 0]) < .120) | (V[:, 2] > 1.0); free = np.nonzero(~fixed)[0]; print('MAILW', n, 'points', len(free), 'free, hem', int(hem.sum()), 'frames', len(FR))
Eu = E[long]; Lu = L[long]; e0, e1 = Eu.T; deg = np.bincount(E.ravel(), minlength=n)
outer = np.zeros(n)
for s, k in (('L', 1), ('R', -1)):
    m = side == s; p0, p1 = B[ix[f'B_{s}_UpperArm']], B[ix[f'B_{s}_Forearm']]; d = (p1 - p0) / np.linalg.norm(p1 - p0); r_ = V[m] - p0; r_ -= np.outer(r_ @ d, d); r_ /= np.linalg.norm(r_, axis=1)[:, None] + 1e-9; o_ = np.array([k, 0, 0]) - d * d[0] * k; o_ /= np.linalg.norm(o_); outer[m] = ss(.45, .85, r_ @ o_) * ss(.245, .285, np.abs(V[m, 0])) * ss(.855, .885, V[m, 2])
free = np.nonzero(~fixed | (hem & (outer > .05)))[0]      # only the outer side of the sleeve goes with the shoulder lame above it, else it comes out through the plate
def full(x): s = np.stack([t0, a0, c0], 1).copy(); s[hem] = (0, 1, 0); s[free] = x.reshape(-1, 3); return s
def cost(x, hi=1.55, lo=.45):
    s = full(x); X = np.einsum('vh,hfva->fva', s, PO); D = X[:, e0] - X[:, e1]; l = np.sqrt((D ** 2).sum(-1) + 1e-10); r = l / Lu; up = np.maximum(0, r - hi); dn = np.maximum(0, lo - r); J = (up ** 2).sum() + .15 * (up ** 4).sum() + .5 * (dn ** 2).sum(); dr = (2 * up + .6 * up ** 3 - 1. * dn) / Lu; gD = D / l[..., None] * dr[..., None]; G = np.zeros_like(X); idx = np.arange(n); [np.add.at(G[f], e0, gD[f]) or np.add.at(G[f], e1, -gD[f]) for f in range(len(G))]; gs = np.einsum('fva,hfva->vh', G, PO)
    ds = s[E[:, 0]] - s[E[:, 1]]; J += .6 * (ds ** 2).sum(); q = np.zeros_like(s); np.add.at(q, E[:, 0], 1.2 * ds); np.add.at(q, E[:, 1], -1.2 * ds); gs += q; w = 25 * cov * ss(.17, .15, np.abs(V[:, 0])); J += (w * (1 - s[:, 0]) ** 2).sum(); gs[:, 0] -= 2 * w * (1 - s[:, 0]); wo = 3 * outer; J += (wo * (1 - s[:, 2]) ** 2).sum(); gs[:, 2] -= 2 * wo * (1 - s[:, 2]); sm = s.sum(1) - 1; J += 400 * (sm ** 2)[free].sum(); gs += 800 * sm[:, None]; return J, gs[free].ravel()
def report(s, nm): X = np.einsum('vh,hfva->fva', s, PO); r = np.linalg.norm(X[:, e0] - X[:, e1], axis=2) / Lu; f, e = np.unravel_index(r.argmax(), r.shape); print('MAILW', nm, 'worst x%.2f' % r.max(), FR[f], 'at', ((V[e0[e]] + V[e1[e]]) / 2).round(2).tolist(), 'edges over 2.5:', int((r.max(0) > 2.5).sum()), 'over 2:', int((r.max(0) > 2).sum()))
s0 = np.stack([t0, a0, c0], 1); s0[hem] = (0, 1, 0); report(s0, 'before'); x = s0[free].ravel()
for hi in (1.9, 1.5): r = minimize(cost, x, args=(hi,), jac=True, method='L-BFGS-B', bounds=[(0, 1)] * len(x), options=dict(maxiter=500, maxfun=700)); x = r.x
s = full(x); s = np.clip(s, 0, 1); s /= s.sum(1)[:, None]; report(s, 'after'); W = s[:, :1] * T + s[:, 1:2] * A + s[:, 2:] * C; o = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, o, 0, 1); W[W < .01] = 0; W /= W.sum(1)[:, None]; g['w'][ids] = W[b]; np.savez_compressed(P / 'work/rig.npz', **g)
