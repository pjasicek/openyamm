"""After the freeze: the skirt's black lining lies behind the mail in every frame of every clip. It stood 18 to 35 mm inside, measured across the body; when a strip of the skirt turns (corpse) that offset
swung round to the outside and the lining's closed top showed as a black slit. The depth of a skinned point under the mail is linear in its place at rest, so the places are solved: lining points, and the
middles of their edges, at least GAP under the mail's own plane at the same column and row in all frames, otherwise as near as possible to IN under it. The closed top moves from the
middle of the skirt up to the mail's row TOP under the belt: at mid skirt the cap spanned the dent between the thighs and came through it. Weights of each point = the mail's at its row; same faces; the hem strip's inner ring
follows. Writes work/rig.npz and the frozen files; run it again after a change of the clips, then export."""
import sys; from pathlib import Path
import numpy as np; from scipy.optimize import minimize, nnls
P = Path(__file__).resolve().parents[1]; IN, GAP, TOP, MID, SH, HUB, PIN, BACK, TAN, KS, OPP, DM, SO = .007, .004, 4, 7, 8., -.09, 300., .05, 1., 300., 4, .05, 30.; exec(next((a[4:] for a in sys.argv if a.startswith('set=')), '')); g = dict(np.load(P / 'work/frozen/rig.npz', allow_pickle=True)); c = np.load(P / 'work/clips.npz'); PN = [str(x) for x in g['parts']]; part = g['part']; V, W, BR, Bp = g['v'], g['w'], g['R'], g['pos']
O = np.nonzero(part == PN.index('Skirt'))[0].reshape(60, 10); L = np.nonzero(part == PN.index('SkirtIn'))[0].reshape(30, 4); E = np.nonzero(part == PN.index('SkirtEdge'))[0].reshape(60, 2)
def four(w): w = np.where(w >= np.sort(w)[-4], w, 0); return w / w.sum()
def nor(X): a = np.roll(X, -1, -3) - np.roll(X, 1, -3); b = np.concatenate([X[..., 1:2, :] - X[..., :1, :], X[..., 2:, :] - X[..., :-2, :], X[..., -1:, :] - X[..., -2:-1, :]], -2); n = np.cross(b, a); return n / np.linalg.norm(n, axis=-1, keepdims=True)
N0 = nor(V[O]); C = V[O].mean((0, 1)) * [1, 1, 0]; SG = np.sign(((V[O] - C) * [1, 1, 0] * N0).sum()); N0 = N0 * SG
A, T = [], []          # each point's matrix and shift per frame
CL = ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead'); FR = [(k[:-2], f) for k in c.files if k.endswith('|R') and k[:-2] in CL for f in range(0, len(c[k]), 1 if k[:-2] in ("Death", "Jog", "Hit", "Attack") else 2)]
M = np.array([np.einsum('jab,jcb->jac', c[k + '|R'][f], BR) for k, f in FR]); S = np.array([c[k + '|p'][f] for k, f in FR]) - np.einsum('fjab,jb->fja', M, Bp)
def bl(w): return np.einsum('vj,fjab->fvab', w, M, optimize=True), np.einsum('vj,fja->fva', w, S, optimize=True)
Ao, To = bl(W[O.ravel()]); X = (np.einsum('fvab,vb->fva', Ao, V[O.ravel()]) + To).reshape(len(FR), 60, 10, 3); N = nor(X) * SG
R3 = [TOP, MID, 9]; WL = W[O[::2][:, R3]]; Al, Tl = bl(WL.reshape(90, -1)); Al, Tl = Al.reshape(len(FR), 30, 3, 3, 3), Tl.reshape(len(FR), 30, 3, 3)
v0 = V[O[::2][:, R3]] - N0[::2][:, R3] * IN
def pairs():          # (weight a of point p, weight b of point q, column, row of the mail it lies under)
    for i in range(30):
        j = (i + 1) % 30
        for k, r in enumerate(R3):
            yield i, k, i, k, 2 * i, r; yield i, k, j, k, 2 * i + 1, r
            if k < 2: q = (R3[k] + R3[k + 1]) // 2; yield i, k, i, k + 1, 2 * i, q; yield i, k, j, k + 1, 2 * i + 1, q; yield j, k, i, k + 1, 2 * i + 1, q
I, K, J, Q, CO, RO = np.array(list(pairs())).T; Xp, Np = X[:, CO, RO], N[:, CO, RO]; RIM = (K == 0) & (Q == 0); PW = np.where(RIM, 1., SH)          # the rim of the closed top must never show; the sheets show only past the skirt's outline
def depth(v): Y = np.einsum('fikab,ikb->fika', Al, v) + Tl; return (((Y[:, I, K] + Y[:, J, Q]) / 2 - Xp) * Np).sum(-1), Y
g1 = np.einsum('fpab,fpa->fpb', Al[:, I, K], Np) / 2; g2 = np.einsum('fpab,fpa->fpb', Al[:, J, Q], Np) / 2
KEEP = np.array([1., 1., PIN])[None, :, None] * .0004 * KS          # the hem row stays 7 mm behind the mail: free, it went 98 mm away and drew spikes round the open hem (Death f14 to 23)
NR = N0[::2][:, R3]
OP = None          # the skirt pressed flat (Death f13 to 15): the lining of one side must not come through the mail of the OTHER side, the rim of the closed top neither (a black dash on the corpse); pairs (frame, sample, that mail's point and normal), found anew OPP times
def others(v):
    _, Y = depth(v); Z = (Y[:, I, K] + Y[:, J, Q]) / 2; o = []
    for f in range(len(FR)):
        x, n = X[f].reshape(-1, 3), N[f].reshape(-1, 3); t = Z[f][:, None] - x[None]; d = (t * n).sum(-1); lat = np.linalg.norm(t - d[..., None] * n, axis=-1); ok = (Np[f] @ n.T < -.3) & (lat < .035) & (d > -.03) & (d < DM) & (FR[f][0] in ("Death", "Dead")); lat = np.where(ok, lat, 9); b = lat.argmin(1); q = np.nonzero(ok[np.arange(len(b)), b])[0]; o.append(np.c_[np.full(len(q), f), q, b[q]])
    o = np.concatenate(o); f, q, b = o.T; n = N[f, b // 10, b % 10]; return f, q, X[f, b // 10, b % 10], n, np.einsum('pab,pa->pb', Al[f, I[q], K[q]], n) / 2, np.einsum('pab,pa->pb', Al[f, J[q], Q[q]], n) / 2
def cost(x):
    v = x.reshape(30, 3, 3); d, _ = depth(v); h = np.maximum(d + GAP, 0) * PW; e = v - v0; et = e - (e * NR).sum(-1, keepdims=True) * NR; G = 2 * (e + TAN * et) * KEEP * len(FR);          # sideways it may hardly go: 100 mm off its own column it was no longer under the place it was measured against, and came through the mail in the fall
    ho = 0.
    if OP is not None:
        f, s_, xo, no, a1, a2 = OP; Y = _; do = (((Y[f, I[s_], K[s_]] + Y[f, J[s_], Q[s_]]) / 2 - xo) * no).sum(-1); hh = np.maximum(do + GAP, 0) * SO; ho = (hh ** 2).sum(); q = 2 * (hh * SO)[:, None]; np.add.at(G, (I[s_], K[s_]), q * a1); np.add.at(G, (J[s_], Q[s_]), q * a2)
    q = 2 * (h * PW)[..., None]; np.add.at(G, (I, K), (q * g1).sum(0)); np.add.at(G, (J, Q), (q * g2).sum(0)); return ((h ** 2).sum() + ho) * 1e4 + ((e ** 2 + TAN * et ** 2) * KEEP).sum() * len(FR) * 1e4, G.ravel() * 1e4
def tell(v, what): d, _ = depth(v); o = d[:, RIM].max(1) * 1000; s_ = d[:, ~RIM].max(1) * 1000; print('   sheets', {k: round(float(max(s_[i] for i, q in enumerate(FR) if q[0] == k)), 1) for k in dict(FR)}); print(what, {k: round(float(max(o[i] for i, q in enumerate(FR) if q[0] == k)), 1) for k in dict(FR)}, 'mm outside the mail; moved from', IN, 'under it by mm', round(float(np.linalg.norm(v - v0, axis=-1).max()) * 1000, 1))
tell(v0, 'plain offset'); r = minimize(cost, v0.ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=1500)); v = r.x.reshape(30, 3, 3)
for _k in range(OPP): OP = others(v); d_ = (((lambda Y: (Y[OP[0], I[OP[1]], K[OP[1]]] + Y[OP[0], J[OP[1]], Q[OP[1]]]) / 2)(depth(v)[1]) - OP[2]) * OP[3]).sum(-1); print('   through the other side: pairs', len(d_), 'most mm', round(float(d_.max()) * 1000, 1)); r = minimize(cost, v.ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=800)); v = r.x.reshape(30, 3, 3)
tell(v, 'solved')
if '--dry' in sys.argv: raise SystemExit
top = v[:, 0].mean(0) + [0, BACK, -HUB]; h = v[:, 2]; edge = np.empty((60, 3)); edge[::2] = h; edge[1::2] = (h + np.roll(h, -1, 0)) / 2
# the hem strip has 60 points inside, the lining 30: each point between two of the lining's sits on the middle of their edge in all frames (four joints and a place solved for it), so no daylight stands between the two
from itertools import combinations
YH = depth(v)[1][:, :, 2]; WE = np.repeat(W[O[::2, 9]], 2, 0); far = []
for i in range(30):
    j = (i + 1) % 30; tg = (YH[:, i] + YH[:, j]) / 2; wa = (W[O[2 * i, 9]] + W[O[2 * j, 9]]) / 2; cd = np.nonzero(wa > 1e-4)[0]; x = edge[2 * i + 1].copy(); best = None
    for sub in combinations(cd, min(4, len(cd))):
        q, y = list(sub), x.copy()
        for _ in range(3):
            B = (np.einsum('fjab,b->fja', M[:, q], y) + S[:, q]).transpose(0, 2, 1).reshape(-1, len(q)); C_ = np.r_[B, np.full((1, len(q)), 300.)]; k = nnls(C_, np.r_[tg.ravel(), 300.])[0]; k /= k.sum(); Aq = np.einsum('fjab,j->fab', M[:, q], k); r_ = tg - np.einsum('fja,j->fa', S[:, q], k); y = np.linalg.lstsq(np.r_[Aq.reshape(-1, 3), np.eye(3) * .5], np.r_[r_.ravel(), x * .5], rcond=None)[0]
        e_ = np.linalg.norm(np.einsum('fab,b->fa', Aq, y) - r_, axis=1)
        if best is None or e_.max() < best[0]: best = (e_.max(), q, k, y)
    far.append(best[0] * 1000); edge[2 * i + 1] = best[3]; WE[2 * i + 1] = 0; WE[2 * i + 1, best[1]] = best[2]
print('hem strip off the lining edge, mm', 'most', round(max(far), 1), 'mean', round(float(np.mean(far)), 1))
for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Head.npz', 'work/frozen/geo_Body.npz'):
    z = dict(np.load(P / f, allow_pickle=True)); w = z['v']; assert len(w) == len(V), f; w[L[:, 1:]] = v; d_ = V[L[:, 0]] - V[L[:, 0]].mean(0); d_ = d_ * [1, 1, 0]; d_ *= .0003 / np.linalg.norm(d_, axis=1).max(); w[L[:, 0]] = top + d_ * [1, 1, 0]; w[E[:, 1]] = edge; z['v'] = w
    if 'w' in z and z['w'].shape == W.shape: x_ = z['w']; x_[L[:, 1:]] = WL; x_[L[:, 0]] = four(WL[:, 0].mean(0)); x_[E[:, 1]] = WE; z['w'] = x_
    t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f)
print('written')
