"""After the freeze, positions and weights only (UVs, faces and order stay): breeches inside the boot cuff, hem of the torn leg folds with the shin, shoulder blades follow the chest by half. Always starts from work/frozen_before_panel/."""
import shutil
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; Z, O = P / 'work/frozen', P / 'work/frozen_before_panel'; O.mkdir(exist_ok=True)
for f in [Z / 'rig.npz', *Z.glob('geo_*.npz'), P / 'work/final.npz']:
    if not (O / f.name).exists(): shutil.copy2(f, O / f.name)
g = dict(np.load(O / 'rig.npz', allow_pickle=True)); V, W, F = g['v'].copy(), g['w'].copy(), g['f']; N = {str(n): i for i, n in enumerate(g['names'])}; PN = np.array([str(x) for x in g['parts']])[g['part']]; V0 = V.copy()
def turn(f, uv=None, a=638, c=647, p=639, q=646):          # his right chin: the common edge of two faces runs like the one on the left (no fold in the lower edge)
    k = [i for i in range(len(f)) if a in f[i] and c in f[i] and (p in f[i] or q in f[i])]; assert len(k) == 2, k; T = {}
    for i in k:
        for x, n in enumerate(f[i]):
            if uv is not None: assert np.linalg.norm(T.get(int(n), uv[i][x]) - uv[i][x]) < 1e-5; T[int(n)] = uv[i][x].copy()
    o = lambda t: [t[(list(t).index(p) + x) % 3] for x in range(3)]; first = next(o(list(f[i])) for i in k if p in f[i]); new = [[p, q, a], [p, c, q]] if first[1] == c else [[p, a, q], [p, q, c]]
    for i, t in zip(k, new): f[i] = t; uv is not None and uv.__setitem__(i, np.array([T[n] for n in t]))
F = F.copy(); turn(F); g['f'] = F
u = lambda *n: np.unique(F[[q.startswith(n) for q in PN]]); lerp = lambda x, a, b: np.interp(x, a, b); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def give(i, a, b, w): W[i] = 0; W[i, N[a]] = 1 - w; W[i, N[b]] = w                             # w to b
i = u('Breeches.R'); i = i[V[i, 2] < .66]; k = lerp(V[i, 2], [.55, .60, .645], [.86, .82, .95]); V[i, 0] = -.085 + (V[i, 0] + .085) * k; V[i, 1] *= k
for q, w in zip(i, lerp(V[i, 2], [.56, .60, .637, .66], [.82, .44, .18, 0])): give(q, 'B_R_Thigh', 'B_R_Calf', w)
i = u('Breeches.L', 'Lining.breeches'); i = i[V[i, 2] < .64]; w = .55 * ss(-.03, .05, V[i, 1]) * ss(.635, .565, V[i, 2])
for q, x in zip(i, w): give(q, 'B_L_Thigh', 'B_L_Calf', x)
import json, fitshape
for k_, T_, C_, pa, pb in (('cuff', 'B_R_Thigh', 'B_R_Calf', ('Breeches.R',), ('Boot.shaft',)), ('hem', 'B_L_Thigh', 'B_L_Calf', ('Breeches.L', 'Lining.breeches'), ('Bone.tibia.L',))):      # fitw.py: searched against every frame
    f_ = P / f'work/fit_{k_}.json'; ia, ib = u(*pa), u(*pb); ia = ia[V[ia, 2] < .80]; w_ = np.zeros(len(V)); al = np.r_[ia, ib]; w0 = W[al][:, N[C_]] / np.maximum(W[al][:, N[C_]] + W[al][:, N[T_]], 1e-6); w_[al] = w0
    if not f_.exists(): continue
    fitshape.apply(k_, json.loads(f_.read_text()), V, w_, ia, ib)
    for q in al[np.abs(w_[al] - w0) > 1e-6]: give(q, T_, C_, w_[q])
import seal; seal.apply(F, PN, V0, g['w'].copy(), V, W); seal.sockets(F, PN, V0, V)
for s in 'R':                                                # his left one stays with the shoulder: it closes the gap beside the arm in the stand
    for q in u(f'Bone.blade.{s}'): give(q, f'B_{s}_Clavicle', 'B_Spine2', .5)
import shape2; shape2.apply(F, PN, V0, V, W, N, g['pos'], g['names'])
import shape3; shape3.apply(F, PN, V0, V, W, N, g['pos']); XF = shape3.extra(F, PN, V, None); parts = [str(x) for x in g['parts']]; LC = parts.index('Lining.coat'); XH = shape3.hood(V); LH = parts.index('Lining.coif'); ADD = np.concatenate([XF, XH]); AP = np.r_[np.full(len(XF), LC), np.full(len(XH), LH)]; g['f'] = np.concatenate([F, ADD]); g['part'] = np.r_[g['part'], AP.astype(g['part'].dtype)]
import teeth; TT = teeth.build(V, W, g['f'], g['part'], parts); old = np.isin(g['part'], [parts.index('Teeth.U'), parts.index('Teeth.L')]); TF = np.concatenate([TT[k][0] for k in 'UL']); TP = np.concatenate([np.full(len(TT[k][0]), parts.index(f'Teeth.{k}')) for k in 'UL']); g['f'] = np.concatenate([g['f'][~old], TF]); g['part'] = np.r_[g['part'][~old], TP.astype(g['part'].dtype)]; print('teeth: faces', int(old.sum()), '->', len(TF))
g['v'], g['w'] = V, W; np.savez(Z / 'rig.npz', **g); print('moved', (np.abs(V - V0).max(1) > 0).sum(), 'points, up to', round(np.linalg.norm(V - V0, axis=1).max() * 1000), 'mm')
for f in ('geo_Body', 'geo_Head', 'geo_Bow'):
    q = dict(np.load(O / f'{f}.npz', allow_pickle=True)); assert np.array_equal(q['v'], V0); q['v'] = V
    if f == 'geo_Head': turn(q['f'], q['uv'])
    q['n'], k_ = shape3.normals(F, PN, V0, V, q['f'], q['n'], np.array(parts)[q['part']]); print(f, 'normals renewed on', k_, 'faces')
    if f != 'geo_Bow':
        LP_, XF, up_ = (LC, XF, [0, 0, -1.]) if f == 'geo_Body' else (LH, XH, None); dark = np.nonzero(q['part'] == LP_)[0]; dark = dark[np.argmax([abs(np.linalg.det(t[1:] - t[0])) for t in q['uv'][dark]])]; uv = q['uv'][dark]; uv = uv.mean(0) + (uv - uv.mean(0)) * .5; n_ = len(XF); add = dict(f=XF, uv=np.repeat(uv[None], n_, 0), n=np.repeat(shape3.unit(np.cross(V[XF[:, 1]] - V[XF[:, 0]], V[XF[:, 2]] - V[XF[:, 0]]))[:, None], 3, 1))
        for x in ('part', 'mat', 'lin', 'fid'): add[x] = np.repeat(q[x][dark:dark + 1], n_, 0)
        for x in add: q[x] = np.concatenate([q[x], np.asarray(add[x], q[x].dtype)])
        print('added lining', f, n_, 'faces')
    if f == 'geo_Head':
        o_ = np.isin(q['part'], [parts.index('Teeth.U'), parts.index('Teeth.L')]); one = {k: np.nonzero(q['part'] == parts.index(f'Teeth.{k}'))[0][0] for k in 'UL'}; pk = P / 'work/teeth_uv.npy'
        if not pk.exists(): sc_, rc_ = teeth.pack(q['uv'][~o_], TT); np.save(pk, dict(sc=sc_, rects=rc_), allow_pickle=True); print('teeth packed at', round(sc_, 2), 'px per mm')
        z_ = np.load(pk, allow_pickle=True).item(); add = {x: [] for x in q if x != 'v'}
        for k in 'UL':
            f_, L_, n_ = TT[k]; uv_ = np.zeros((len(f_), 3, 2)); mid_ = L_[:, :, 0].mean(1)
            for r_ in z_['rects']:
                m_ = (r_[0] == k) & (mid_ > r_[2]) & (mid_ < r_[3]); c_, w_ = teeth.place(z_['sc'], r_, L_[m_][:, :, 0], L_[m_][:, :, 1]); uv_[m_] = np.stack([c_ / 1024, 1 - w_ / 1024], -1)
            assert (uv_ > 0).all(); add['f'].append(f_); add['uv'].append(uv_); add['n'].append(n_)
            for x in ('part', 'mat', 'lin', 'fid'): add[x].append(np.repeat(q[x][one[k]:one[k] + 1], len(f_), 0))
        for x in add: q[x] = np.concatenate([q[x][~o_], *[np.asarray(a, q[x].dtype) for a in add[x]]])
    np.savez(Z / f'{f}.npz', **q)
q = dict(np.load(O / 'final.npz', allow_pickle=True)); turn(q['f']); assert np.allclose(q['v'], V0); q['v'], q['w'] = V.astype(q['v'].dtype), W.astype(q['w'].dtype); nf = len(q['f']); like = [np.nonzero(q['part'] == [str(x) for x in q['parts']].index(parts[i]))[0][0] for i in AP]; [q.__setitem__(x, np.concatenate([q[x], q[x][like]])) for x in list(q) if x not in ('f', 'part') and q[x].ndim and len(q[x]) == nf]; q['f'] = np.concatenate([q['f'], ADD.astype(q['f'].dtype)]); q['part'] = np.r_[q['part'], np.array([[str(x) for x in q['parts']].index(parts[i]) for i in AP], q['part'].dtype)]; fp_ = [str(x) for x in q['parts']]; o_ = np.isin(q['part'], [fp_.index('Teeth.U'), fp_.index('Teeth.L')]); lk_ = np.array([np.nonzero(q['part'] == fp_.index(parts[i]))[0][0] for i in TP]); nf = len(q['f']); [q.__setitem__(x, np.concatenate([q[x][~o_], q[x][lk_]])) for x in list(q) if x != 'f' and q[x].ndim and len(q[x]) == nf]; q['f'] = np.concatenate([q['f'][~o_], TF.astype(q['f'].dtype)]); np.savez(P / 'work/final.npz', **q)
