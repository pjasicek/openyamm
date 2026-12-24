"""death_lead.py <out clips.npz> [a=11] [b=34] [step=.3] [rounds=24] [cap=.05] [aR= bR= uR= vR=: window and reach on his right side]: Death with the front of the mantle led. In the solved cloak the front edge caught on the raised left arm and folded over (frames 16 to 32); here the
mantle over both arms (the right side rolled up at the collar) is carried by chest, collarbone and upper arm from its clean place in frame a, cross-faded to its clean place in frame b; the rest of the cloak keeps its motion. Then the settling of cloak_settle.py in small steps;
the round kept has the least body outside the cloak and the least lining on top of the mantle. Reads work/frozen, writes only the named file. Run with claude_shared/gltf_venv."""
import sys; from pathlib import Path
A0 = sys.argv[1:]; kw0 = dict(x.split('=') for x in A0[1:]); src = (Path(__file__).with_name('cloak_settle.py')).read_text(); __file__ = str(Path(__file__).with_name('cloak_settle.py')); sys.argv = ['x', 'check', 'only=Death']; exec(src[:src.index("clips = [k[:-2]")])
from scipy.spatial import cKDTree
K = 'Death'; c = dict(np.load(P / 'work/frozen/clips.npz')); g = np.load(P / 'work/frozen/rig.npz'); a_, b_ = int(kw0.get('a', 11)), int(kw0.get('b', 34)); STEP, ROUNDS, CAP = float(kw0.get('step', .3)), int(kw0.get('rounds', 24)), float(kw0.get('cap', .05)); UV = np.load(P / 'work/cloak_low.npz')['UV'][:nO]
R, p = c[K + '|R'], c[K + '|p']; n = len(R); BODY = [lbs(R[f], p[f], VB, WB) for f in range(n)]; SOLID = [lbs(R[f], p[f], V, W) for f in range(n)]; C0 = np.stack([S[ck[:nO]] for S in SOLID]); AM = np.einsum('fjab,jcb->fjac', R, BR); AT = p - np.einsum('fjab,jb->fja', AM, Bp)
REL = int(kw0.get('relax', 4))
def bound(f0, s):
    """The sheet of frame f0 carried by chest, collarbone and upper arm of side s through all frames."""
    use3 = [NM.index('Bip01 ' + x) for x in ('Spine3', f'{s} Clavicle', f'{s} UpperArm')]; W3 = np.zeros((len(WB), 3)); arm = [i for i, x in enumerate(NM) if x.startswith(tuple(f'Bip01 {s} {q}' for q in ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb')))]; W3[:, 1] = WB[:, use3[1]]; W3[:, 2] = WB[:, arm].sum(1); W3[:, 0] = 1 - W3[:, 1:].sum(1)
    d, i = cKDTree(BODY[f0]).query(C0[f0], k=16); w = (W3[i] / (d[..., None] + .02) ** 2).sum(1); w /= w.sum(1, keepdims=True)
    for _ in range(25): w = .5 * w + .5 * NN @ w
    X = [(C0[f0] - AT[f0, j]) @ AM[f0, j] for j in use3]; return np.stack([sum(w[:, k, None] * (X[k] @ AM[f, j].T + AT[f, j]) for k, j in enumerate(use3)) for f in range(n)])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); u, v = UV[:, 0] % 1, UV[:, 1]; Y0 = C0.copy(); t = np.arange(n)
A_0, B_0 = a_, b_
for s in kw0.get('sides', 'LR'):
    a_, b_ = (int(kw0.get('aR', A_0)), int(kw0.get('bR', B_0))) if s == 'R' else (A_0, B_0); uu, vv = (float(kw0.get('uR', .30)), float(kw0.get('vR', .70))) if s == 'R' else (.30, .70)
    us = u if s == 'L' else 1 - u; us = np.where(us > .75, us - 1, us); area = ss(-.10, -.02, us) * (1 - ss(uu, uu + .12, us)) * ss(.06, .16, v) * (1 - ss(vv, vv + .25, v)); w_t = ss(a_ - 1, a_ + 3, t) * (1 - ss(b_ - 3, b_ + 1, t)); m = ss(a_ + 3, b_ - 3, t)[:, None, None]; LED = bound(a_, s) * (1 - m) + bound(b_, s) * m
    for _ in range(REL): LED = LED + (.5 * (np.einsum('uv,fva->fua', NN, LED) - LED)) * area[None, :, None]
    mix = (w_t[:, None] * area[None])[..., None]; Y0 = Y0 * (1 - mix) + LED * mix
Y0[..., 2] = np.maximum(Y0[..., 2], .004); print('largest move mm', round(1000 * float(np.linalg.norm(Y0 - C0, axis=2).max())))
Rj, tj = R[:, CB].copy(), None; tj = p[:, CB] - np.einsum('fbij,bj->fbi', Rj, Bp[CB]); C = fit(Y0, np.ones((n, nO)), Rj, tj, 30); print('fit error mm mean, 99 %', (1000 * np.percentile(np.linalg.norm(C - Y0, axis=2), [50, 99])).round(1))
import ctypes as ct
RAS = ct.CDLL(str(P / 'work/ras.so')); MT = (v[F].mean(1) < .62) & (v[F].mean(1) > .10); bodyF = g['f'][~np.isin(g['f'][:, 0], ck)]
def folded(f, X, px=140, size=1.0):
    """Lining of the mantle seen from above and all round, cm2, the worst of 8 sides."""
    c0 = p[f][NK]; T = np.r_[X[F], SOLID[f][bodyF]]; k = np.r_[np.where(MT, 1, 2), np.zeros(len(bodyF), int)]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); worst = 0
    for az in range(0, 360, 45):
        a, e = np.radians(az), np.radians(55); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); q = np.cross(d, r); Y = T - c0; xy = np.stack([Y @ r / size * px + px / 2, -(Y @ q) / size * px + px / 2], -1); z = Y @ d; e_ = (xy[:, 1, 0] - xy[:, 0, 0]) * (xy[:, 2, 1] - xy[:, 0, 1]) - (xy[:, 2, 0] - xy[:, 0, 0]) * (xy[:, 1, 1] - xy[:, 0, 1]); s = e_ < 0; xy[s], z[s] = xy[s][:, ::-1], z[s][:, ::-1]; xy, z = np.ascontiguousarray(xy, 'f8'), np.ascontiguousarray(z, 'f8'); D = np.full((px, px), -9., 'f4'); I = np.full((px, px), -1, 'i4')
        RAS.ras(len(xy), xy.ctypes.data_as(ct.POINTER(ct.c_double)), z.ctypes.data_as(ct.POINTER(ct.c_double)), px, px, D.ctypes.data_as(ct.POINTER(ct.c_float)), I.ctypes.data_as(ct.POINTER(ct.c_int))); h = I >= 0; worst = max(worst, float((h & (k[I] == 1) & ((nn @ d)[I] < 0)).sum()) * (100 * size / px) ** 2)
    return worst
push = np.zeros_like(C); hot = np.zeros((n, nO)); best = (1e9,); base = Y0
for r in range(ROUNDS):
    D = np.zeros_like(C); a = np.zeros((n, nO)); see = []
    for f in range(n):
        q, s, i, uv, own = probe(BODY[f], C[f]); T = C[f][F]; nf = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12; m_ = s > .001
        if m_.any(): X = SOLID[f].copy(); X[ck[:nO]] = C[f]; vis = seen(q[m_], X, X[ALLF]); see.append(s[m_][vis].max(initial=0) + .05 * s[m_].max())
        for s_, i_, (u_, v_) in zip(s, i, uv):
            for x, w in zip(F[i_], (1 - u_ - v_, u_, v_)):
                z = (s_ + .005) * min(1., w * 2 + .3)
                if z > a[f, x]: a[f, x] = z; D[f, x] = nf[i_] * z
        dn = np.maximum(0, .003 - C[f][:, 2]); D[f, :, 2] = np.where(dn > 0, np.maximum(D[f, :, 2], dn), D[f, :, 2]); a[f] = np.maximum(a[f], dn)
    fo = np.array([folded(f, C[f]) for f in range(n)]); cnt = sum(see) + fo.sum() / 20000; print(r, 'body outside mm (sum over frames)', round(1000 * sum(see)), 'lining on top cm2', round(fo.sum()), 'worst', round(fo.max()), 'in frame', int(fo.argmax()), flush=True)
    if cnt < best[0]: best = (cnt, Rj.copy(), tj.copy(), C.copy(), r, fo)
    if r == ROUNDS - 1: break
    for _ in range(6): D2 = np.einsum('uv,fva->fua', NN, D); a2 = a @ NN.T; up = a2 * .92 > a; D[up] = D2[up] * .92; a = np.where(up, a2 * .92, a)      # spread wider than in cloak_settle.py: a narrow push folds the edge
    G = gaussian_filter1d(D, 1.2, axis=0, mode='nearest'); l = maximum_filter1d(np.linalg.norm(D, axis=2), 3, axis=0, mode='nearest'); gl = np.linalg.norm(G, axis=2); G = G * np.clip(l / np.maximum(gl, 1e-6), 1, 2.)[..., None] * (l > 0)[..., None]; push += G * STEP; push *= np.minimum(1, CAP / np.maximum(np.linalg.norm(push, axis=2, keepdims=True), 1e-9)); hot = np.maximum(hot * .97, np.minimum(1, np.linalg.norm(G, axis=2) / .006)); C = fit(base + push, 1 + 5 * hot, Rj, tj, 3)
_, Rj, tj, C, r, fo = best; dz = np.maximum(0, .0004 - C[..., 2].min(1)); tj[..., 2] += dz[:, None]; c[K + '|R'][:, CB], c[K + '|p'][:, CB] = Rj, np.einsum('fbij,bj->fbi', Rj, Bp[CB]) + tj
for q in 'RpS': c['Dead|' + q] = np.repeat(c[K + '|' + q][-1:], 11, 0)
np.savez_compressed(A0[0], **c); print('kept round', r, 'lining per frame', ' '.join(f'{x:.0f}' for x in fo))
