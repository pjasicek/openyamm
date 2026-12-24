"""Step 2g: no body through the cloak, on the finished skinned mesh. The weights stay; in every frame the places where body or clothes stand out of the outer sheet (a ray from the body inwards meets the sheet
before it leaves the body again) push the sheet outwards, the push is spread over the neighbouring vertices and frames, and the cloak's joints are solved again; repeated until nothing is left. The cloak
also stays above the floor. Reads work/clips.npz as cloak_fit.py wrote it (kept as work/sim/fit_clips.npz), writes work/clips.npz.
cloak_settle.py [rounds=24] [check] [again] [only=Hit,Death] [step=.8] [fit=2] [cap=.09]: check only measures, again starts from the kept file, only works on from the settled result for the clips named. Prints per clip: frames in which something can be SEEN from front, sides, back or above, its worst depth, the worst hidden depth."""
import ctypes, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[1:]; CHECK = 'check' in A_; kw = dict(x.split('=') for x in A_ if '=' in x); ROUNDS = int(kw.get('rounds', 24)); STEP, FITN, CAP = float(kw.get('step', .8)), int(kw.get('fit', 2)), float(kw.get('cap', .09)); FIT = P / 'work/sim/fit_clips.npz'
g = np.load(P / 'work/rig.npz'); c = dict(np.load(FIT if 'again' in A_ or 'part=' in ' '.join(A_) or 'join' in A_ else kw.get('clips', P / 'work/clips.npz'))); SO = ctypes.CDLL(str(P / 'work/rays.so')); fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
PART = kw.get('part')      # part=<clip>: this clip alone from the kept file into work/sim/set_<clip>.npz; join: puts them together
if not CHECK and 'again' not in A_ and 'only' not in kw and not PART: assert 'settled' not in c, 'work/clips.npz is settled already: use again'; np.savez_compressed(FIT, **c)
PT = np.array([str(x) for x in g['parts']]); NM = [str(x) for x in g['names']]; V, W, Bp, BR = g['v'].astype(float), g['w'].astype(float), g['pos'], g['R']; ck = np.nonzero(g['part'] == list(PT).index('Cloak'))[0]; nO = int(g['src'].max()) + 1; F = g['f'][np.isin(g['f'][:, 0], ck)] - ck[0]; F = F[(F < nO).all(1)]; CB = np.array([i for i, n in enumerate(NM) if n.startswith('Cloak')]); WT = W[ck[:nO]][:, CB]; X0 = V[ck[:nO]]
pf = PT[g['part'][g['f'][:, 0]]]; skip = np.array([x in ('Cloak', 'Hood', 'Skin', 'Cap', 'Beard') or x.startswith(('Dagger', 'Strand', 'Ring', 'Fringe', 'Eye')) for x in pf]); BF = g['f'][~skip]; use = np.unique(BF); re = -np.ones(len(V), int); re[use] = np.arange(len(use)); BF = re[BF]; VB, WB = V[use], W[use]; pv = PT[g['part'][use]]; ed = np.unique(np.sort(np.r_[BF[:, [0, 1]], BF[:, [1, 2]], BF[:, [2, 0]]], 1), axis=0); hoodF = g['f'][pf == 'Hood']; hu = np.unique(hoodF); hr = -np.ones(len(V), int); hr[hu] = np.arange(len(hu)); hoodF = hr[hoodF]
e_ = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); NN = np.zeros((nO, nO)); NN[e_[:, 0], e_[:, 1]] = NN[e_[:, 1], e_[:, 0]] = 1; NN /= NN.sum(1, keepdims=True); ALLF = g['f'][~np.isin(pf, ('Dagger.L', 'Dagger.R'))]; SEE = np.array([[0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, 0, 1], [.707, -.707, 0], [-.707, -.707, 0], [.707, .707, 0], [-.707, .707, 0]], 'f4')
def cast(o, d, tri, a, b, sign, mc=.15):
    o, d, tri = (np.ascontiguousarray(x, 'f4') for x in (o, d, tri)); n = len(o); t, i, uv = np.empty(n, 'f4'), np.empty(n, 'i4'), np.zeros((n, 2), 'f4'); SO.rays(fp(o), fp(d), n, fp(tri), len(tri), ctypes.c_float(a), ctypes.c_float(b), sign, ctypes.c_float(mc), fp(t), i.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), fp(uv), 1); return t, i, uv
def lbs(R, p, V, W): A = R @ BR.transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp))
def nrm(X, F): a = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); n = np.zeros_like(X); [np.add.at(n, F[:, k], a) for k in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12), a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-12)
DEEP = np.where(np.char.startswith(pv, 'Skirt') | np.char.startswith(pv, 'Tunic'), .014, 1.)      # open sheets: a ray through them can meet the far side of the cloak
AIR, NEAR = .006, .046      # deeper hits are other folds of the cloak seen through an open jerkin, not a place that stands out
def probe(B, C):
    """Places of the body that stand out of the sheet C: (place, depth, triangle of the sheet, u, v, part vertex)."""
    nv, nf = nrm(B, BF); q = np.r_[B, B[BF].mean(1), B[ed].mean(1)]; ne = nv[ed].sum(1); n = np.r_[nv, nf, ne / (np.linalg.norm(ne, axis=1, keepdims=True) + 1e-12)]; own = np.r_[np.arange(len(B)), BF[:, 0], ed[:, 0]]; t, i, uv = cast(q + n * AIR, -n, C[F], 0, NEAR, 1, .35); k = np.nonzero((t >= 0) & (t - AIR < DEEP[own]) & ~((n[:, 2] < .45) & (q[:, 2] < .13)))[0]      # the dead man lies on his cloak: there only his upper side counts
    if not len(k): return q[:0], t[:0], i[:0], uv[:0], own[:0]
    out, _, _ = cast(q[k] - n[k] * .0015, -n[k], B[BF], .0005, .10, -1, .05); s = t[k] - AIR; ok = (out < 0) | (s < out + .0015); k = k[ok]; return q[k], t[k] - AIR, i[k], uv[k], own[k]
TURNS = [(y, p_) for p_ in (0, 20, -8) for y in (0, 40, -40)]; NK, HD = NM.index('Bip01 Neck'), NM.index('Bip01 Head'); fF = g['f'][np.isin(pf, ('Skin', 'Beard')) & (W[:, HD][g['f']].min(1) > .5)]; fF = fF[V[fF][..., 2].mean(1) < Bp[HD][2] + .035]; fu = np.unique(fF); r_ = -np.ones(len(V), int); r_[fu] = np.arange(len(fu)); fF = r_[fF]; VF, WF = V[fu], W[fu]
def heads(k, f):
    """The lower face with the head turned to the look limits (neck and head share the turn, as in the game)."""
    for y, p_ in TURNS if k in ('Standing', 'Walk2', 'Fidget', 'Attack', 'Attack2', 'AttackRanged') else TURNS[:1]:
        R, q = c[k + '|R'][f].copy(), c[k + '|p'][f].copy(); h = Ro.from_rotvec((Ro.from_rotvec([0, 0, np.radians(y)]) * Ro.from_rotvec([-np.radians(p_), 0, 0])).as_rotvec() / 2).as_matrix(); q[HD] = q[NK] + h @ (q[HD] - q[NK]); R[NK] = h @ R[NK]; R[HD] = h @ h @ R[HD]; yield lbs(R, q, VF, WF)
def chin(k, f, C):
    """Places of the face that dip into the mantle from outside: (depth, triangle, u, v, way out)."""
    S, I, U, N = [], [], [], []
    for X in heads(k, f):
        nv, nf = nrm(X, fF); q, n = np.r_[X, X[fF].mean(1)], np.r_[nv, nf]; m = np.abs(q[:, None] - C[None, ::7]).sum(2).min(1) < .25; q, n = q[m], n[m]
        if len(q): t, i, uv = cast(q + n * AIR, -n, C[F], 0, .034, -1, .1); j = t >= 0; S.append(t[j] - AIR); I.append(i[j]); U.append(uv[j]); N.append(n[j])
    return tuple(np.concatenate(x) for x in (S, I, U, N)) if S else (np.zeros(0), np.zeros(0, int), np.zeros((0, 2)), np.zeros((0, 3)))
def fit(Y, om, R, t, n):
    """Joints of all frames for the targets Y (f, v, 3) with weights om (f, v)."""
    Q = np.einsum('fbij,vj->fbvi', R, X0) + t[:, :, None]; tot = np.einsum('vb,fbvi->fvi', WT, Q)
    for _ in range(n):
        for b in range(len(CB)):
            w = WT[:, b]; m = np.nonzero(w > 0)[0]; wm = w[m]; res = Y[:, m] - (tot[:, m] - wm[None, :, None] * Q[:, b][:, m]); q = res / wm[None, :, None]; a = om[:, m] * wm ** 2; s = a.sum(1)[:, None]; c0 = np.einsum('fv,va->fa', a, X0[m]) / s; c1 = np.einsum('fv,fva->fa', a, q) / s; H = np.einsum('fv,fva,fvb->fab', a, X0[m] - c0[:, None], q - c1[:, None]); U, _, Vt = np.linalg.svd(H); E = np.repeat(np.eye(3)[None], len(Y), 0); E[:, 2, 2] = np.sign(np.linalg.det(np.einsum('fba,fcb->fac', Vt, U))); r = np.einsum('fba,fbc,fdc->fad', Vt, E, U); t_ = c1 - np.einsum('fab,fb->fa', r, c0); q = np.einsum('fij,vj->fvi', r, X0) + t_[:, None]; tot += w[None, :, None] * (q - Q[:, b]); Q[:, b], R[:, b], t[:, b] = q, r, t_
    return tot
def seen(q, X, tri_all):
    """Can the place be seen from outside? Several directions; the ray starts just off the surface."""
    v = np.zeros(len(q), bool)
    for d in SEE: t, _, _ = cast(q + d * .0025, np.repeat(d[None], len(q), 0), tri_all, 0, 4, 1, .02); v |= t < 0      # only faces that look towards the eye hide it (back faces are culled)
    return v
def measure(k, C):
    see, hid, fr, who, at = 0., 0., 0, {}, []; dip = max([0.] + [float(chin(k, f, C[f])[0].max(initial=0)) for f in range(len(C))])
    for f in range(len(C)):
        q, s, *_ , own = probe(BODY[k][f], C[f]); m = s > .001
        if not m.any(): continue
        X = lbs(c[k + '|R'][f], c[k + '|p'][f], V, W); X[ck[:nO]] = C[f]; inner = ck[nO:]; X[inner] = X[inner]; v = seen(q[m], X, X[ALLF]); a = s[m]
        if v.any(): fr += 1; at.append(f); see = max(see, a[v].max()); [who.__setitem__(str(x), who.get(str(x), 0) + 1) for x in np.unique(pv[own[m][v]])]
        if (~v).any(): hid = max(hid, a[~v].max())
    return f'{k:13s} seen in {fr:2d} of {len(C)} frames, worst {see * 1000:4.1f} mm, hidden worst {hid * 1000:4.1f} mm, lowest point {C[..., 2].min() * 1000:5.1f} mm, turned face in the mantle {dip * 1000:4.1f} mm {who or ""} {at or ""}'
clips = [k[:-2] for k in c if k.endswith('|R') and not k.startswith('Dead') and k[:-2] in kw.get('only', PART or k[:-2]).split(',')]; BODY = {k: np.stack([lbs(c[k + '|R'][f], c[k + '|p'][f], VB, WB) for f in range(len(c[k + '|R']))]) for k in clips}; res = {}; SOLID = {k: [lbs(c[k + '|R'][f], c[k + '|p'][f], V, W) for f in range(len(c[k + '|R']))] for k in clips}
def run(k):
    R, p = c[k + '|R'][:, CB].copy(), c[k + '|p'][:, CB].copy(); t = p - np.einsum('fbij,bj->fbi', R, Bp[CB]); C = np.einsum('vb,fbvi->fvi', WT, np.einsum('fbij,vj->fbvi', R, X0) + t[:, :, None]); n = len(C); loop = k in ('Standing', 'Walk2', 'Jog', 'Running'); mo = 'wrap' if loop else 'nearest'; first = measure(k, C)
    if CHECK: return first
    Y0 = C.copy(); push = np.zeros_like(C); hot = np.zeros((n, nO)); best = (1e9,)
    for r in range(ROUNDS):
        D = np.zeros_like(C); a = np.zeros((n, nO)); cnt = 0
        for f in range(n):
            q, s, i, uv, own = probe(BODY[k][f], C[f]); T = C[f][F]; nf = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12; m_ = s > .001
            if m_.any(): X = SOLID[k][f].copy(); X[ck[:nO]] = C[f]; vis = seen(q[m_], X, X[ALLF]); cnt += s[m_][vis].max(initial=0) + .05 * s[m_].max()      # what can be seen decides which round is kept
            for s_, i_, (u, v) in zip(s, i, uv):
                for x, w in zip(F[i_], (1 - u - v, u, v)):
                    z = (s_ + .0065) * min(1., w * 2 + .3)
                    if z > a[f, x]: a[f, x] = z; D[f, x] = nf[i_] * z
            s2, i2, uv2, n2 = chin(k, f, C[f]); cnt += max(0., s2.max() - .001) if len(s2) else 0.
            for s_, i_, (u, v), w_ in zip(s2, i2, uv2, n2):
                for x, w in zip(F[i_], (1 - u - v, u, v)):
                    z = (s_ + .0065) * min(1., w * 2 + .3)
                    if z > a[f, x]: a[f, x] = z; D[f, x] = w_ * z
            dn = np.maximum(0, .003 - C[f][:, 2]); D[f, :, 2] = np.where(dn > 0, np.maximum(D[f, :, 2], dn), D[f, :, 2]); a[f] = np.maximum(a[f], dn)
        cnt += max(0., .001 - C[..., 2].min()) * n
        if cnt < best[0]:
            if 'only' in kw: print(k, r, round(cnt * 1000, 2), flush=True)
            best = (cnt, R.copy(), t.copy(), C.copy(), r, np.linalg.norm(push, axis=2).max())
        if a.max() < 1e-4 or r == ROUNDS - 1: break
        for _ in range(3): D2 = np.einsum('uv,fva->fua', NN, D); a2 = a @ NN.T; up = a2 * .85 > a; D[up] = D2[up] * .85; a = np.where(up, a2 * .85, a)
        l = np.linalg.norm(D[:-1] if loop else D, axis=2); G = D[:-1] if loop else D; lm = maximum_filter1d(l, 3, axis=0, mode=mo); g_ = gaussian_filter1d(G, 1.0, axis=0, mode=mo); gl = np.linalg.norm(g_, axis=2); G = g_ * np.clip(lm / np.maximum(gl, 1e-6), 1, 2.0)[..., None] * (lm > 0)[..., None]
        if loop: G = np.r_[G, G[:1]]
        push += G * (STEP if r < 20 else STEP * .6); push *= np.minimum(1, CAP / np.maximum(np.linalg.norm(push, axis=2, keepdims=True), 1e-9)); hot = np.maximum(hot * .97, np.minimum(1, np.linalg.norm(G, axis=2) / .006)); C = fit(Y0 + push, 1 + 7 * hot, R, t, FITN)
        if loop: R[-1], t[-1], C[-1] = R[0], t[0], C[0]
    _, R, t, C, r, far = best; dz = np.maximum(0, .0004 - C[..., 2].min(1)); t[..., 2] += dz[:, None]; C = C + dz[:, None, None] * [0, 0, 1.]; res[k] = (R, np.einsum('fbij,bj->fbi', R, Bp[CB]) + t); return first + '\n     -> ' + measure(k, C)[14:] + f' (round {r}, largest push {far * 1000:.0f} mm)'
if 'join' in A_: clips = []; [res.__setitem__(k[:-2], (lambda q: (q['R'], q['p']))(np.load(P / f'work/sim/set_{k[:-2]}.npz'))) for k in c if k.endswith('|R') and not k.startswith('Dead')]
with ThreadPoolExecutor(5) as ex: [print(x, flush=True) for x in ex.map(run, clips)]
if PART: np.savez(P / f'work/sim/set_{PART}.npz', R=res[PART][0], p=res[PART][1]); sys.exit(0)
if not CHECK:
    for k, (R, p) in res.items(): c[k + '|R'][:, CB], c[k + '|p'][:, CB] = R, p
    for q in 'RpS': c['Dead|' + q] = np.repeat(c['Death|' + q][-1:], 11, 0)
    c['settled'] = np.array(1); np.savez_compressed(P / 'work/clips.npz', **c)
