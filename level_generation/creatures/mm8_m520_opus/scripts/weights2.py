"""weights2.py: repairs after panel 1 in the weights. work/fixed/{rig,clips}.npz in and out (after shape2.py).
V1 shoulders: two helper joints a side (B_L_Delt1, B_L_Delt2) stand on the shoulder joint and carry a third and two thirds of the arm's turn; the weights of cap, armpit and ribs are fitted, over moments of every clip, to a surface that keeps its own shape (ARAP on the skin plus spokes to the shoulder joint, which keep the cap round)
V2 cords: weights of the arm skin below   V5 seam of the rear hide: points of the pieces that lie together at rest share weights"""
import os
from geo import *
from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro; from scipy.sparse import coo_matrix, csr_matrix, diags; from scipy.sparse.linalg import splu; from scipy.optimize import nnls
FX = P / 'work/fixed'; g = dict(np.load(FX / 'rig.npz')); c = dict(np.load(P / 'work/fixed/clips0.npz')); nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; V, W, F, PART = g['v'], g['w'].copy(), g['f'].astype(int), g['part']; SK = PART == pn.index('Skin'); ix = {n: i for i, n in enumerate(nm)}; CL = sorted({k.split('|')[0] for k in c if k.endswith('|R')})
# ---- helper joints
n0 = len(nm); par = g['parent'].tolist(); pos = g['pos'].tolist(); RR = list(g['R'])
for s in 'LR':
    for k in (1, 2): nm.append(f'B_{s}_Delt{k}'); par.append(ix[f'B_{s}_Clavicle']); pos.append(g['pos'][ix[f'B_{s}_UpperArm']]); RR.append(g['R'][ix[f'B_{s}_UpperArm']])
ix = {n: i for i, n in enumerate(nm)}
for n in CL:
    R, p = c[n + '|R'].astype(float), c[n + '|p'].astype(float); ar, ap = [], []
    for s in 'LR':
        a, b = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; da, db = R[:, a] @ g['R'][a].T, R[:, b] @ g['R'][b].T; v = Ro.from_matrix(da.transpose(0, 2, 1) @ db).as_rotvec()
        for k in (1, 2): ar.append(da @ Ro.from_rotvec(v * k / 3).as_matrix() @ g['R'][b]); ap.append(p[:, b])
    c[n + '|R'] = np.concatenate([R, np.stack(ar, 1)], 1); c[n + '|p'] = np.concatenate([p, np.stack(ap, 1)], 1)
W = np.hstack([W, np.zeros((len(W), 4))]); g.update(names=np.array(nm), parent=np.array(par), pos=np.array(pos), R=np.array(RR)); W0 = W.copy(); W0_ = W0
if 'donor' in g and len(g['donor']) == n0: g['donor'] = np.concatenate([g['donor'], [g['donor'][ix[f'B_{s}_UpperArm']] for s in 'LLRR']])
def mats(n, k): R, p = c[n + '|R'][k], c[n + '|p'][k]; M = R @ g['R'].transpose(0, 2, 1); return M, p - np.einsum('jab,jb->ja', M, g['pos'])
def skin(M, t, i, w): return np.einsum('vj,jab,vb->va', w, M, V[i]) + w @ t
FR = [('Standing', 0), ('Fidget', 20), ('Fidget', 40), ('Hit', 5), ('Hit', 9)] + [('Walking', k) for k in (4, 13, 22, 31)] + [('Jog', k) for k in (3, 9, 16, 22)] + [('Sprint', k) for k in (2, 7, 12, 17)] + [('Death', k) for k in (6, 11, 16, 20, 26, 34, 42, 54)] + [('Attack', k) for k in list(range(3, 40, 2)) + [30, 32]]; MT = [mats(*f) for f in FR]
allf = F[SK[F].all(1)]; KX = [float(x) for x in os.environ.get('KX', '.125,.18').split(',')]
for s in 'LR':
    J = {k: ix[f'B_{s}_{k}'] for k in ('Clavicle', 'UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Delt1', 'Delt2')}; S = g['pos'][J['UpperArm']]; E_ = g['pos'][J['Forearm']]; u = un(E_ - S); aw = W0[:, [J['UpperArm'], J['UpperArmTwist'], J['Forearm'], J['ForearmTwist']]].sum(1); hand = W0[:, [i for i, x in enumerate(nm) if f'B_{s}_Hand' in x or f'B_{s}_Finger' in x]].sum(1); sg = 1 if s == 'L' else -1
    # region: the skin round the shoulder, handles: the trunk further in and the lower half of the upper arm
    d = np.linalg.norm(V - S, axis=1); t = (V - S) @ u; reg = np.flatnonzero(SK & (d < .34) & (V[:, 0] * sg > -.02) & (hand < .01) & (t < .22)); lim = SK[reg]; at = np.full(len(V), -1); at[reg] = np.arange(len(reg)); f = at[allf]; f = f[(f >= 0).all(1)]; m = len(reg); arm_ = aw[reg] > .98
    edge = np.zeros(m, bool); fc = allf[(at[allf] >= 0).any(1) & (at[allf] < 0).any(1)]; q = at[fc].ravel(); edge[q[q >= 0]] = 1; r_ = V[reg] - S - np.outer(t[reg], u); med = np.array([-sg, 0, 0.]); med = un(med - u * (med @ u)); inner = (un(r_) @ med)      # 1 = towards the trunk (armpit), -1 = the outer cap
    HOLD = float(os.environ.get('HOLD', .045)); rigid = (t[reg] > HOLD + .075 * ss(-.35, .55, inner)) & (aw[reg] > np.where(t[reg] > .12, .75, .6)); fixed = edge | (d[reg] > .27) | rigid; Wt = W0[reg].copy(); q = rigid & ~edge; Wt[q] = 0; two = W0[reg][q][:, [J['UpperArm'], J['UpperArmTwist'], J['Forearm'], J['ForearmTwist']]] + 1e-9; Wt[np.ix_(np.flatnonzero(q), [J['UpperArm'], J['UpperArmTwist'], J['Forearm'], J['ForearmTwist']])] = two / two.sum(1)[:, None]
    # cotangent-like edges plus spokes: a point in the middle of the shoulder
    e = np.unique(np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=0); cot = np.zeros((m, m)) if m < 1500 else None; X = V[reg]
    for a, b, o in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): A, B, C = X[f[:, a]], X[f[:, b]], X[f[:, o]]; co = ((A - C) * (B - C)).sum(1) / np.maximum(np.linalg.norm(np.cross(A - C, B - C), axis=1), 1e-9); np.add.at(cot, (f[:, a], f[:, b]), co / 2); np.add.at(cot, (f[:, b], f[:, a]), co / 2)
    we = np.clip(cot[e[:, 0], e[:, 1]], .08, 4); cap = np.exp(-(np.linalg.norm(X - S, axis=1) / .15) ** 2); sp = np.flatnonzero((np.linalg.norm(X - S, axis=1) < .2) & ~fixed); ws = float(os.environ.get('SPOKE', .5)) * cap[sp]
    I = np.r_[e[:, 0], e[:, 1], sp, np.full(len(sp), m)]; K = np.r_[e[:, 1], e[:, 0], np.full(len(sp), m), sp]; w_ = np.r_[we, we, ws, ws]; n = m + 1; X_ = np.vstack([X, S]); fx = np.r_[fixed, True]; L = coo_matrix((-w_, (I, K)), (n, n)).tocsr(); L = L + diags(-np.asarray(L.sum(1)).ravel()); fr = np.flatnonzero(~fx); fi = np.flatnonzero(fx); lu = splu(L[fr][:, fr].tocsc()); Lf = L[fr][:, fi]; E0 = X_[I] - X_[K]; T = []
    for (M, tt) in MT:
        Y = np.vstack([skin(M, tt, reg, Wt), M[J['UpperArm']] @ S + tt[J['UpperArm']]]); fixp = Y[fi]
        dt = M[J['UpperArm']]; dc = M[J['Clavicle']]; half = dc @ Ro.from_rotvec(Ro.from_matrix(dc.T @ dt).as_rotvec() * .5).as_matrix(); 
        for it in range(60):
            Eh = Y[I] - Y[K]; C = np.zeros((n, 3, 3)); np.add.at(C, I, w_[:, None, None] * E0[:, :, None] * Eh[:, None, :]); C[m] = C[m] * .02 + half.T * 2; U_, _, Vt = np.linalg.svd(C); D = np.sign(np.linalg.det(np.einsum('nab,nbc->nac', Vt.transpose(0, 2, 1), U_.transpose(0, 2, 1)))); Vt[:, 2] *= D[:, None]; Rn = np.einsum('nba,ncb->nac', Vt, U_)
            rhs = np.zeros((n, 3)); np.add.at(rhs, I, w_[:, None] * np.einsum('eab,eb->ea', (Rn[I] + Rn[K]) / 2, E0)); Y[fr] = lu.solve(rhs[fr] - Lf @ fixp)
        T.append(Y[:m])
    T = np.array(T)
    # weights that follow the target: few joints, neighbours alike
    B = [ix['B_Spine'], ix['B_Spine1'], ix['B_Neck'], J['Clavicle'], J['Delt1'], J['Delt2'], J['UpperArm'], J['UpperArmTwist'], J['Forearm'], J['ForearmTwist']]; nb = [[] for _ in range(m)]; [(nb[a].append(b), nb[b].append(a)) for a, b in e]; free = np.flatnonzero(~fixed); G_ = np.stack([np.einsum('jab,vb->vja', M[B], X) + tt[B] for M, tt in MT], 0); wf = np.array([1.6 if a == 'Attack' and 24 <= b <= 34 else 1. for a, b in FR]); Wn = Wt.copy()
    def solve(prev, lam, keep=None):
        o = Wn.copy()
        for v in free:
            js = np.arange(len(B)) if keep is None else keep[v]; A = (G_[:, v][:, js] * wf[:, None, None]).transpose(0, 2, 1).reshape(-1, len(js)); y = (T[:, v] * wf[:, None]).ravel(); one = np.full((1, len(js)), 30.); A = np.vstack([A, one] + ([lam * np.eye(len(js))] if lam else [])); y = np.r_[y, 30.] if not lam else np.r_[y, 30., lam * prev[v][np.array(B)[js]]]; x, _ = nnls(A, y); o[v] = 0; o[v, np.array(B)[js]] = x / x.sum()
        return o
    err = lambda w: np.linalg.norm(np.einsum('vj,fvja->fva', w[:, B], G_) - T, axis=2)[:, free]
    e0 = err(Wn); Wn = solve(None, 0); e1 = err(Wn)
    for lam in (.25, .35):
        A_ = np.array([np.mean([Wn[q] for q in nb[v]] + [Wn[v]], 0) for v in range(m)]); Wn = solve(A_, lam)
    keep = {v: np.argsort(-Wn[v][B])[:4] for v in free}; A_ = Wn.copy(); Wn = solve(A_, .15, keep); e2 = err(Wn); ax_ = abs(X[:, 0]); kp_ = np.maximum((1 - ss(*KX, ax_)) * (1 - ss(-.11, -.05, X[:, 1])), (1 - ss(.12, .17, ax_)) * ss(1.45, 1.48, X[:, 2]))[:, None]; W[reg] = W0[reg] * kp_ + Wn * (1 - kp_)      # the breast under the discs and the neck under the locks stay with the trunk as before
    print(s, 'region', m, 'free', len(free), 'distance from the round shoulder mm, mean / 95 % / most: before', (np.r_[e0.mean(), np.percentile(e0, 95), e0.max()] * 1e3).round(1), 'free fit', (np.r_[e1.mean(), np.percentile(e1, 95), e1.max()] * 1e3).round(1), 'four joints, smooth', (np.r_[e2.mean(), np.percentile(e2, 95), e2.max()] * 1e3).round(1)); np.savez(P / f'work/tmp/arap_{s}.npz', T=T, reg=reg, f=f, free=free)
# ---- what lies on the skin there follows it (necklace stays with its own)
sh, el = g['pos'][ix['B_R_UpperArm']], g['pos'][ix['B_R_Forearm']]; u = un(el - sh); armj = [ix[f'B_R_{x}'] for x in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Delt1', 'Delt2')]; aw = W[:, armj].sum(1); f = allf[(aw[allf].min(1) > .85) & (((V[allf].mean(1) - sh) @ u) > .04)]; tr_ = Tree(V, f); q = np.flatnonzero(PART == pn.index('ArmCord')); _, w = np.unique(V[q].round(5), axis=0, return_inverse=True); w = w.ravel(); ctr = V[q]; dd, ti, pt, bc, _ = tr_.near(ctr, .3); W[q] = (W[tr_.f[ti]] * bc[..., None]).sum(1)
# ---- V5 patches of the hide move as the sheet below them
z = np.load(FX / 'patches.npz'); tr_ = Tree(V, F[z['main']])
for i in range(3): q = z[f'p{i}']; dd, ti, pt, bc, _ = tr_.near(V[q], .1); wn = (W[tr_.f[ti]] * bc[..., None]).sum(1); print('hide patch', i, 'weights changed by at most', round(float(np.abs(wn - W[q]).sum(1).max() / 2), 2)); W[q] = wn
W[W < .004] = 0; o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W /= W.sum(1)[:, None]; g['w'] = W; np.savez(FX / 'rig.npz', **g); np.savez(FX / 'clips.npz', **c); print('joints', len(nm), 'influences', int((W > 0).sum(1).max()))
