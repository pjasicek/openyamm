"""Hanging cloth on the finished body motion: position-based particles for all chains at once (skirt ring, two banners, two sleeve bells, hair,
pendant), with body capsules, a back plane for the banners and the floor. Used by clips.py."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from rt import ss, unit, outer
DT, SUB, IT = 1 / 30, 4, 7
class Sim:
    def __init__(s, r):
        s.r = r; NM = r.NM; ix = r.ix; tips = dict(zip([str(x) for x in r.g['tip_names']], r.g['tips'])); s.ch = []
        fam = [('skirt', [f'Skirt{c}_' for c in range(10)], 3), ('banL', [f'BannerL{c}_' for c in range(3)], 3), ('banR', [f'BannerR{c}_' for c in range(3)], 3), ('sleL', ['SleeveL'], 2), ('sleR', ['SleeveR'], 2), ('hair', ['Hair'], 2), ('pend', ['Pendant'], 1)]
        for f, pre, n in fam:
            for q in pre: b = [ix[q] if n == 1 else ix[f'{q}{i + 1}'] for i in range(n)]; s.ch.append((f, b, np.array([r.Bp[i] for i in b] + [tips[NM[b[-1]]]])))
        C = len(s.ch); s.B0 = np.zeros((C, 4, 3)); s.on = np.zeros((C, 4), bool); s.par = np.array([r.par[c[1][0]] for c in s.ch]); s.fam = np.array([c[0] for c in s.ch]); s.is_ = lambda *k: np.isin(s.fam, k)
        for i, (_, b, p) in enumerate(s.ch): s.B0[i, :len(p)] = p; s.on[i, :len(p)] = True; s.B0[i, len(p):] = p[-1]
        s.L = np.linalg.norm(np.diff(s.B0, axis=1), axis=2); s.off = np.einsum('cba,ckb->cka', r.BR[s.par], s.B0 - r.Bp[s.par][:, None])      # bind shape in the parent's frame
        s.pairs = [(c, (c + 1) % 10, .74) for c in range(10)] + [(10 + k, 11 + k, .5) for k in (0, 1)] + [(13 + k, 14 + k, .5) for k in (0, 1)]
        s.pa = np.array([p[0] for p in s.pairs]); s.pb = np.array([p[1] for p in s.pairs]); s.pl = np.linalg.norm(s.B0[s.pa] - s.B0[s.pb], axis=2); s.pmin = np.array([p[2] for p in s.pairs])[:, None] * s.pl
        s.caps = []                                        # (a, b, ra, rb, families)
        for q in 'LR': s.caps += [(f'B_{q}_Thigh', f'B_{q}_Calf', .090, .082, ('skirt',)), (f'B_{q}_Calf', f'B_{q}_Foot', .085, .070, ('skirt',)), (f'B_{q}_UpperArm', f'B_{q}_Forearm', .125, .150, ('banL', 'banR')), (f'B_{q}_Forearm', f'B_{q}_Hand', .150, .130, ('banL', 'banR'))]
        s.caps += [('B_Pelvis', 'B_Spine1', .155, .165, ('skirt', 'sleL', 'sleR', 'banL', 'banR')), ('B_Spine1', 'B_Neck', .150, .11, ('sleL', 'sleR', 'hair')), ('B_Neck', 'B_Head', .070, .075, ('hair', 'sleL', 'sleR'))]
        s.goal = {'skirt': (.10, .035, .018), 'banL': (.02, .008, .004), 'banR': (.02, .008, .004), 'sleL': (.10, .045, .045), 'sleR': (.10, .045, .045), 'hair': (.16, .08, .08), 'pend': (.25, .25, .25)}
        s.drag = {'skirt': .955, 'banL': .960, 'banR': .960, 'sleL': .94, 'sleR': .94, 'hair': .93, 'pend': .90}
    def run(s, R, p, loop, limp=None):
        """limp (n): 1 where the figure lies: the kept shape of the cloth lets go."""
        r = s.r; ix = r.ix; n = len(R); C = len(s.ch); limp = np.zeros(n) if limp is None else limp; Rp = R[:, s.par]; an = np.einsum('ncab,cb->nca', Rp, s.off[:, 0]) + p[:, s.par]; full = np.einsum('ncab,ckb->ncka', Rp, s.off) + p[:, s.par][:, :, None]
        up = np.einsum('nab,b->na', R[:, ix['B_Pelvis']] @ r.BR[ix['B_Pelvis']].T, np.array([0, -1., 0])); yaw = np.arctan2(up[:, 0], -up[:, 1])       # hanging shape: the bind shape turned with the figure about the vertical
        cz, sz = np.cos(yaw), np.sin(yaw); O = np.zeros((n, 3, 3)); O[:, 0, 0] = cz; O[:, 0, 1] = -sz; O[:, 1, 0] = sz; O[:, 1, 1] = cz; O[:, 2, 2] = 1; hang = np.einsum('nab,ckb->ncka', O, s.B0 - s.B0[:, :1]) + an[:, :, None]
        kv = np.array([.75 if f in ('skirt',) else .85 if f.startswith('ban') else .35 if f.startswith('sle') else .3 for f in s.fam]); G = hang * kv[None, :, None, None] + full * (1 - kv)[None, :, None, None]
        lay = np.clip(limp, 0, 1); gk = np.zeros((C, 4)); gk[:, 1:] = np.array([s.goal[f] for f in s.fam]); dr = np.array([s.drag[f] for f in s.fam])[:, None, None]; W = s.on.copy(); W[:, 0] = False; W = W[..., None].astype(float)
        cap = [(ix[a], ix[b], ra, rb, np.nonzero(np.isin(s.fam, f))[0]) for a, b, ra, rb, f in s.caps]; bn = np.nonzero(s.is_('banL', 'banR'))[0]; hr = np.nonzero(s.is_('hair'))[0]; sp1 = ix['B_Spine1']; S0 = R[:, sp1] @ r.BR[sp1].T; bkn = S0 @ np.array([0, 1., 0]); bkp = np.einsum('nab,b->na', S0, np.array([0, .150, 1.52]) - r.Bp[sp1]) + p[:, sp1]
        legs = [(ix[f'B_{q}_Thigh'], ix[f'B_{q}_Calf'], ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0']) for q in 'LR']; sk = np.nonzero(s.is_('skirt'))[0]; skn = np.roll(sk, -1); FA = np.array([0., .33, .67]); FB = np.array([.33, .67, 1.]); an_ = np.radians(270 + 36. * (np.arange(10)[None] + FA[:, None])); U0 = np.stack([np.cos(an_), np.sin(an_), 0 * an_], -1)
        order = ([*range(n - 1)] * 3 + [n - 1]) if loop else [*range(n)]; x = G[order[0]].copy(); xo = x.copy(); out = np.zeros((n, C, 4, 3))
        def step(f0, f1, u, x, xo):
            m = lambda A: A[f0] * (1 - u) + A[f1] * u
            v = (x - xo) * dr; v *= np.minimum(1, .055 / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-9)); xn = x + v + np.array([0, 0, -9.8]) * (DT / SUB) ** 2; g = m(G); lk = 1 - m(lay); xn += (g - xn) * (gk * lk)[..., None]; xn[:, 0] = g[:, 0]; pj = m(p); bp, bb = m(bkp), m(bkn)
            LC = []; uu = (U0 @ (R[f1, ix['B_Pelvis']] @ r.BR[ix['B_Pelvis']].T).T)[:, None, :, None, :]
            for t_, c_, f_, o_ in legs: tv = pj[o_] - pj[f_]; LC += [(pj[t_] * .45 + pj[c_] * .55, pj[c_], .088), (pj[c_], pj[f_], .092), (pj[f_] - tv * .35, pj[o_] + tv * .55, .088)]
            for it in range(IT):
                for k in range(3):                         # length along the chain, parent side heavier
                    d = xn[:, k + 1] - xn[:, k]; l = np.maximum(np.linalg.norm(d, axis=1), 1e-9); q = d * ((l - s.L[:, k]) / l)[:, None] * s.on[:, k + 1][:, None]; wa = .3 if k else 0; xn[:, k + 1] -= q * (1 - wa); xn[:, k] += q * wa
                d = xn[s.pb, 1:] - xn[s.pa, 1:]; l = np.maximum(np.linalg.norm(d, axis=2), 1e-9); t = np.clip(l, s.pmin[:, 1:], s.pl[:, 1:] * 1.06); q = d * ((l - t) / l)[..., None] * .5; np.add.at(xn, (s.pa, slice(1, None)), q); np.add.at(xn, (s.pb, slice(1, None)), -q)
                for a, b, ra, rb, w in cap:
                    A, B = pj[a], pj[b]; ab = B - A; X = xn[w, 1:]; h = np.clip((X - A) @ ab / (ab @ ab), 0, 1); e = X - A - h[..., None] * ab; l = np.maximum(np.linalg.norm(e, axis=2), 1e-9); rr = ra + (rb - ra) * h; push = np.maximum(rr - l, 0) * s.on[w, 1:]; xn[w, 1:] += e / l[..., None] * push[..., None]
                # the skirt also has to clear the legs between its particles: sample points on the sheet, pushes shared by their corners
                a_ = xn[sk]; b_ = xn[skn]; row = a_[None] * (1 - FA)[:, None, None, None] + b_[None] * FA[:, None, None, None]; q = row[:, None, :, :-1] * (1 - FB)[None, :, None, None, None] + row[:, None, :, 1:] * FB[None, :, None, None, None]; add = np.zeros_like(q)
                for A, B, rr in LC: ab = B - A; h = np.clip((q - A) @ ab / (ab @ ab), 0, 1); e = q - A - h[..., None] * ab; eu = (e * uu).sum(-1); pen = np.minimum(np.sqrt(np.maximum(rr * rr - (e * e).sum(-1) + eu * eu, 0)) - eu, .06); pen = np.where((e * e).sum(-1) - eu * eu < rr * rr, np.maximum(pen, 0), 0); add += uu * pen[..., None]      # outward of the column, never back through the cloth
                if add.any():
                    lo_ = (add * (.5 + .5 * FB)[None, :, None, None, None]).sum(1) * .8; up_ = (add[:, :, :, 1:] * (1 - FB)[None, :, None, None, None]).sum(1) * .5
                    for ids_, w_ in ((sk, 1 - FA), (skn, FA)): xn[ids_, 1:] += np.einsum('akcd,a->kcd', lo_, w_); xn[ids_, 1:3] += np.einsum('akcd,a->kcd', up_, w_)
                h = (xn[bn] - bp) @ bb; need = np.where(np.arange(4)[None] > 0, np.maximum((.028 if 1 else 0) - h, 0), 0) * s.on[bn]; xn[bn] += need[..., None] * bb; h = (xn[hr] - bp) @ bb; xn[hr] -= (np.where(np.arange(4)[None] > 0, np.maximum(h + .030, 0), 0) * s.on[hr])[..., None] * bb      # hair stays in front of the crescent
                xn[:, 1:, 2] = np.maximum(xn[:, 1:, 2], .012); xn[:, 0] = g[:, 0]
            # cloth lying on the floor does not slip
            fl = xn[..., 2] < .016; xo2 = x.copy(); xo2[fl, :2] = xo2[fl, :2] * .5 + xn[fl, :2] * .5; return xn, xo2
        for _ in range(60 * SUB): x, xo = step(order[0], order[0], 0, x, xo)
        s.start = x.copy()
        for c, f in enumerate(order):
            if c:
                f0 = order[c - 1]
                for q in range(SUB): x, xo = step(f0, f if f > f0 else n - 1, (q + 1) / SUB, x, xo)
            out[f] = x
        rel = out - out[:, :, :1]; rel = gaussian_filter1d(rel[:-1], 1.2, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else np.concatenate([gaussian_filter1d(rel, 1.1, axis=0, mode='nearest')]); return an[:, :, None] + rel
    def settle_in(s, X, X0, t, k=.22, end=True):
        """Every clip starts (and ends) with the cloth of the standing pose."""
        w = 1 - ss(0, k, t); w = np.maximum(w, ss(t[-1] - k, t[-1], t)) if end else w; rel = X - X[:, :, :1]; r0 = X0 - X0[:, :1]; return X[:, :, :1] + rel * (1 - w)[:, None, None, None] + r0[None] * w[:, None, None, None]
    def refine(s, R, root, X, loop, it=16, gap=.013, sel=None):
        """Mesh against mesh: the skirt outside the shins and shoes, everything hanging above the floor. Moves the particles, not the skin."""
        r = s.r; g = r.g; PT = np.array([str(x) for x in g['parts']])[g['part']]; F = g['f']; fp = PT[F[:, 0]]; hangp = np.isin(PT, ('Skirt', 'Banner.L', 'Banner.R', 'Tunic', 'Hair', 'Rope_end.L', 'Rope_end.R')); VS = np.nonzero(PT == 'Skirt')[0]; FS = F[fp == 'Skirt']; VL = np.nonzero(np.char.startswith(PT, 'Shoe') | np.char.startswith(PT, 'Shin'))[0]
        from scipy.spatial import cKDTree
        n = len(R); bones = [(c, k, i) for c, ch in enumerate(s.ch) for k, i in enumerate(ch[1])]; B = np.array([b[2] for b in bones]); WB = r.W[:, B]; hv = np.nonzero(hangp & (WB.sum(1) > .3))[0]; lut = np.zeros(len(r.V), int); lut[VS] = np.arange(len(VS)); log = []
        bz_ = r.V[VS][:, 2]; hiS, loS = bz_ > bz_.max() - .15, bz_ < bz_.min() + .10; VB = np.nonzero(np.char.startswith(PT, 'Banner'))[0]; o_ = np.isin(fp, ('Tunic', 'Skirt', 'Hair', 'Collar', 'Hand.L', 'Hand.R')) & (~np.isin(fp, ('Collar', 'Hair')) | outer(r.V, F)); VO, FO = np.unique(F[o_], return_inverse=True); FO = FO.reshape(-1, 3)
        for q in range(it):
            R = s.write(R, X); p = r.fk(R, root); push = np.zeros_like(X); worst = [0, 0, 0]; back = R[:, r.ix['B_Spine1']] @ r.BR[r.ix['B_Spine1']].T @ np.array([0, 1., 0])
            for f in range(n):
                v = r.skin(R[f:f + 1], p[f:f + 1])[0]; low = np.maximum(.004 - v[hv, 2], 0); worst[0] = max(worst[0], low.max())
                for b, (c, k, i) in enumerate(bones):
                    w = WB[hv, b]; m = (w > .15) & (low > 0)
                    if m.any(): push[f, c, k + 1, 2] = max(push[f, c, k + 1, 2], low[m].max())
                    if m.any() and c < 10: o_ = X[f, c, k + 1] - X[f, :10, k + 1].mean(0); o_[2] = 0; push[f, c, k + 1] += 1.5 * low[m].max() * o_ / max(np.linalg.norm(o_), 1e-6)      # a stiff length only leaves the floor by swinging out
                S = v[VS]; T = S[lut[FS]]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ctr = T.mean(1); ax = S.mean(0)
                L = v[VL]; top, hem = S[hiS].mean(0), S[loS].mean(0); ax = hem - top; ax /= np.linalg.norm(ax); hS = (S - top) @ ax; hk = np.linspace(hS.min(), hS.max(), 9); cen = np.array([S[np.abs(hS - h_) < .09].mean(0) for h_ in hk]); e1 = unit(np.cross(ax, [1., .1, 0])); e2 = np.cross(ax, e1)
                def cyl(Q): h_ = (Q - top) @ ax; d_ = Q - np.stack([np.interp(h_, hk, cen[:, a]) for a in range(3)], 1); d_ -= np.outer(d_ @ ax, ax); return h_, np.linalg.norm(d_, axis=1), np.arctan2(d_ @ e2, d_ @ e1), d_
                D3 = np.vstack([S, ctr, (T[:, 0] + T[:, 1]) / 2, (T[:, 1] + T[:, 2]) / 2, (T[:, 2] + T[:, 0]) / 2]); own = np.r_[VS, FS[:, 0], FS[:, 0], FS[:, 1], FS[:, 2]]; h1, r1, a1, _ = cyl(D3); h2, r2, a2, dd = cyl(L); q3 = lambda h_, a_: np.c_[h_, .22 * np.cos(a_), .22 * np.sin(a_)]; d, i = cKDTree(q3(h1, a1)).query(q3(h2, a2), k=3); rk = np.where(d < .05, r1[i], 9.); rs = rk.min(1); i = i[np.arange(len(i)), rk.argmin(1)]; dep = r2 + gap - rs; nr = dd / np.maximum(r2, 1e-6)[:, None]; m = (dep > 0) & (d[:, 0] < .06); worst[1] = max(worst[1], (dep[m] - gap).max() if m.any() else 0)
                A = v[VO]; Tn = A[FO]; fo = np.cross(Tn[:, 1] - Tn[:, 0], Tn[:, 2] - Tn[:, 0]); co = Tn.mean(1); fo /= np.maximum(np.linalg.norm(fo, axis=1), 1e-12)[:, None]; H = v[VB]; d2, i2 = cKDTree(co).query(H); de = ((co[i2] - H) * fo[i2]).sum(1) + .022; mb = (de > 0) & (d2 < .16) & (de - .022 > .7 * d2 - .022); worst[2] = max(worst[2], (de[mb] - .022).max() if mb.any() else 0)
                for c, k, bi_ in bones:
                    w = r.W[VB, bi_]; q_ = mb & (w > .2)
                    if q_.any(): e = back[f] * min(de[q_].max(), .06); push[f, c, k + 1] = e if np.linalg.norm(e) > np.linalg.norm(push[f, c, k + 1]) else push[f, c, k + 1]
                for a in np.nonzero(m)[0]:
                    w = WB[own[i[a]]]
                    for b in np.nonzero(w > .12)[0]:
                        c, k, _ = bones[b]; e = nr[a] * min(dep[a], .05) * min(1, 1.3 * w[b] + .2)
                        if np.linalg.norm(e) > np.linalg.norm(push[f, c, k + 1]): push[f, c, k + 1] = e
            sc_ = 2 * worst[0] + .5 * min(worst[1], .06) + .5 * worst[2]
            if q == 0 or sc_ < best[0]: best = (sc_, X.copy())
            log.append(tuple(round(1000 * x) for x in worst))
            if max(worst) < 5e-4 and not (push > 6e-3).any(): break
            sm = gaussian_filter1d(push[:-1], 1.0, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(push, 1.0, axis=0, mode='nearest'); m_ = np.linalg.norm(push, axis=3) > np.linalg.norm(sm, axis=3); X = X + np.where(m_[..., None], .5 * push + .5 * sm, sm) * 1.15
            for k in range(3): d = X[:, :, k + 1] - X[:, :, k]; l = np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); X[:, :, k + 1] = X[:, :, k] + d / l * s.L[None, :, k, None]
            if loop: X[-1] = X[0]
        s.log = log; return best[1]
    def frames_of(s, X, side):
        """Rotation per segment (n,C,3,3,3): x back along the segment, z from the sideways tangent."""
        d = X[:, :, 1:] - X[:, :, :-1]; l = np.linalg.norm(d, axis=3, keepdims=True); d = np.where(l > 1e-6, d / np.maximum(l, 1e-9), np.array([0, 0, -1.])); x = -d; t = side - x * (side * x).sum(-1, keepdims=True); t = unit(t); return np.stack([x, t, np.cross(x, t)], -1)
    def sides(s, X, R):
        n = len(X); C = len(s.ch); T = np.zeros((n, C, 3, 3)); m = (X[:, :, 1:] + X[:, :, :-1]) / 2
        for c in range(10): T[:, c] = m[:, (c + 1) % 10] - m[:, (c - 1) % 10]
        for g in (10, 13):
            for k in range(3): T[:, g + k] = m[:, g + min(k + 1, 2)] - m[:, g + max(k - 1, 0)]
        for c in range(16, C): T[:, c] = np.einsum('nab,b->na', R[:, s.par[c]] @ s.r.BR[s.par[c]].T, s.side0[c])[:, None]
        return T
    def write(s, R, X):
        r = s.r
        if not hasattr(s, 'Q'):
            s.side0 = {}
            for c in range(16, len(s.ch)): b = s.ch[c][1][0]; s.side0[c] = r.BR[b][:, 1]
            B = s.B0[None]; F0 = s.frames_of(B, s.sides(B, r.BR[None]))[0]; s.Q = {}
            for c, (_, b, _) in enumerate(s.ch):
                for k, i in enumerate(b): s.Q[i] = F0[c, k].T @ r.BR[i]
        F = s.frames_of(X, s.sides(X, R))
        for c, (_, b, _) in enumerate(s.ch):
            for k, i in enumerate(b): R[:, i] = F[:, c, k] @ s.Q[i]
        return R
