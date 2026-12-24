"""The flesh of the right palm under the handle: where the wood of the closed fist presses into the skin (scripts/grip_fist.py), the skin lies hollow, .4 mm under the wood. Only places of vertices change, hidden inside
the fist; triangles, UVs and maps stay. hollow(v, w, g) -> v; g is work/rig.npz."""
import sys
from anim import *
def hollow(v, gap=.0004, most=.022):
    R0 = np.repeat(BR[None], 1, 0); R = fingers(BR[None].copy(), 'R', *FIST); p = r.fk(R, Bp[0][None]); X = r.skin(R, p)[0]; H = HV['R']; m = np.zeros(len(X), bool); m[H] = True; f = F[m[F].all(1)]; Rh, ph = R[0, ix['B_R_Hand']], p[0, ix['B_R_Hand']]
    C, o = Rh @ GR['R'], ph + Rh @ GR['p']; T_ = r.g['v'][XV]; xf = F[np.isin(F, XV).all(1)]; q = np.full(len(X), -1); q[XV] = np.arange(len(XV)); B0, b0 = BR[ix['Crossbow']], Bp[ix['Crossbow']]; Xt = Tree((T_ - b0) @ B0, q[xf]); n = Rh[:, 2]     # n: out of the palm
    L = lambda Y: (Y - o) @ C; Y = X.copy(); W_ = r.g['w']; soft = np.nonzero(m & (W_[:, [ix[f'B_R_Finger{i}{j}'] for i in range(1, 6) for j in (1, 2, 3) if f'B_R_Finger{i}{j}' in ix and j > 1]].sum(1) < .45))[0]; s = np.zeros(len(X), bool); s[soft] = True; add = np.zeros(len(X)); wb = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float); wb /= wb.sum(1)[:, None]
    dep = lambda Y: Xt.signed(L((Y[f][:, None] * wb[None, :, :, None]).sum(2).reshape(-1, 3))).reshape(-1, len(wb)); d0 = dep(Y)
    whole = s[f].all(1)
    for _ in range(140):
        D = dep(Y); bad = D < gap
        if not (bad & s[f].any(1)[:, None]).any(): break
        push = np.zeros(len(X))
        for k in range(3): np.maximum.at(push, f[:, k], np.where(whole, (np.where(bad, np.minimum(gap - D, .002), 0) * (wb[:, k] > .2)).max(1), 0))
        dv = Xt.signed(L(Y[soft])); push[soft] = np.maximum(push[soft], np.where(dv < gap, np.minimum(gap - dv, .002), 0)); push *= s; push = np.where(push > 0, np.maximum(push * .5, .0002), 0); push = np.minimum(push, most - add); add += push; Y = Y - push[:, None] * n
    D = dep(Y); mv = Y - X; J = np.einsum('v,vij->ij', np.ones(1), Rh[None]); wv = r.g['w']; M = np.einsum('vj,jab->vab', wv, np.einsum('jab,jcb->jac', R[0], BR)); out = v.copy(); k = np.nonzero(add > 0)[0]; out[k] += np.einsum('vba,vb->va', M[k], mv[k])
    if 'why' in sys.argv:
        L_ = lambda Z: (Z - ph) @ Rh * 1e3; j = np.argsort(D.min(1))[:14]
        for i in j: print(round(1e3 * float(D[i].min()), 1), 'was', round(1e3 * float(d0[i].min()), 1), 'centre in the hand', L_(Y[f[i]].mean(0)).round().tolist(), 'pushed', (1e3 * add[f[i]]).round(1).tolist(), 'free', s[f[i]].tolist())
    print('HOLLOW', len(k), 'vertices, most', round(1e3 * float(add.max()), 1), 'mm; wood in the skin, mm: before', round(-1e3 * float(d0.min()), 1), 'now', round(-1e3 * float(D.min()), 1), 'of it in fingers', round(-1e3 * float(D[~s[f].any(1)].min()), 1)); return out
if __name__ == '__main__': hollow(r.g['v'])
