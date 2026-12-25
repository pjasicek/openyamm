"""Contacts of one posed figure, used by gate.py (tests) and fixup.py (corrects the cloth joints). Tests by crossing: a limb is 'through' a cloth if the line from its own axis to its skin crosses it; a cloth
point is 'in' the dress or the body if the line from the trunk's or legs' axis to it does NOT cross that surface."""
import numpy as np, fast
from pose import Fig
G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; fb = np.array([p.split('.')[0] for p in G.fp]); vb = np.array([p.split('.')[0] for p in G.vp]); vL = np.char.endswith(G.vp.astype(str), '.L'); foll = G.g['follow']; gR, gC, nz, nu = (int(x) for x in G.g['grid']); start = dict(zip(G.PT, G.g['start'])); own = foll == np.arange(len(V)); outer = own[F].all(1)
MF = {s: F[(G.fp == f'Mantle.{s}') & outer] for s in 'LR'}; SK = F[(fb == 'Skirt') & outer]; TR = np.concatenate([SK, F[np.isin(fb, ('Bodice', 'Cord'))]]); SHF = F[fb == 'Shoe']; SHO = np.flatnonzero(vb == 'Shoe'); SHAFT = SHO[V[SHO][:, 2] > .10]
FRV = np.flatnonzero(np.char.startswith(G.vp.astype(str), 'Front') & own & (V[:, 2] < 1.06)); MV = {s: start[f'Mantle.{s}'] + np.arange(gC * 2, gR * gC) for s in 'LR'}; SV = start['Skirt'] + np.arange(nz * nu); SKT = start['Skirt'] + np.arange(nu * 8); SVL = start['Skirt'] + np.arange((nz - 5) * nu, nz * nu); ARM = {s: np.flatnonzero(np.isin(vb, ('Arm', 'Cuff')) & (vL == (s == 'L'))) for s in 'LR'}; BO = np.flatnonzero(np.isin(vb, ('Bodice', 'Cord')) & (V[:, 2] < 1.42)); HEADF = F[np.isin(fb, ('Mask', 'Cap', 'Skin'))]; HEADV = np.unique(HEADF)
def shoe_points(s):
    f = F[G.fp == f'Shoe.{s}']; e = fast.edges(f); t = np.concatenate([np.repeat(np.unique(f)[:, None], 3, 1), np.c_[e, e[:, 0]], np.c_[e, e[:, 1]], f]); return t, V[t].mean(1)[:, 2] > .10
SHT = {s: shoe_points(s) for s in 'LR'}
def axis(Y, a, z): t = np.clip((Y - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); return a + t[:, None] * (z - a)
def crosses(Y, Q, X, f): k = len(Y); return fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, f)
def bary(P, A): a, b, c = A[:, 0], A[:, 1], A[:, 2]; u, v, w = b - a, c - a, P - a; uu, uv, vv, wu, wv = (np.einsum('ij,ij->i', x, y) for x, y in ((u, u), (u, v), (v, v), (w, u), (w, v))); d = np.maximum(uu * vv - uv * uv, 1e-14); s, t = (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d; q = np.clip(np.c_[1 - s - t, s, t], 0, 1); return q / q.sum(1)[:, None]
def limb(s, p, Y):
    j = lambda x: p[ix[f'B_{s}_{x}']]; tip = j('Hand') + (j('Finger31') - j('Hand')) * 1.6; Q = np.stack([axis(Y, j('UpperArm'), j('Forearm')), axis(Y, j('Forearm'), j('Hand')), axis(Y, j('Hand'), tip)]); return Q[np.linalg.norm(Q - Y, axis=2).argmin(0), np.arange(len(Y))]
def trunk(p, Y):
    """Nearest point of the line neck, hips, middle between the feet."""
    m = (p[ix['B_L_Calf']] + p[ix['B_R_Calf']]) / 2; e = (p[ix['B_L_Foot']] + p[ix['B_R_Foot']]) / 2; h = p[ix['B_Pelvis']]; Q = np.stack([axis(Y, p[ix['B_Neck']], h), axis(Y, h, m), axis(Y, m, e)]); return Q[np.linalg.norm(Q - Y, axis=2).argmin(0), np.arange(len(Y))]
PAD = 0.                                                   # fixup.py clears the arms with a few mm to spare, the gate measures the skin itself
def contacts(X, p):
    """[(name, limit mm, depth m, cloth vertices (n x 3), their weights (n x 3), direction out (n x 3))]; depth 0 entries are left out."""
    o = []
    def limb_out(name, lim, Y, Q, f):                      # limb skin outside the cloth: the cloth has to go out
        m = crosses(Y, Q, X, f)
        if m.any(): d, h = fast.nearest(Y[m], X, f, .15); k = h >= 0; T = f[h[k]]; o.append((name, lim, np.abs(d[k]), T, bary(Y[m][k], X[T]), un((Y - Q)[m][k])))
    def cloth_in(name, lim, ids, Q, f, full, R=.15):             # cloth points inside a body: they have to go out themselves
        Y = X[ids]; d, h = fast.nearest(Y, X, f, R); m = (h >= 0) & ~crosses(Y, Q, X, full) & (np.abs(d) < .06)
        if m.any(): T = np.repeat(ids[m][:, None], 3, 1); q = bary(Y[m], X[f[h[m]]]); c = (X[f[h[m]]] * q[..., None]).sum(1); o.append((name, lim, np.abs(d[m]), T, np.tile([1., 0, 0], (m.sum(), 1)), un(c - Y[m])))
    for s, t in (('L', 'R'), ('R', 'L')):
        a = ARM[s]; Y = X[a]; Q = limb(s, p, Y); m = V[a][:, 2] < 1.43; limb_out(f'arm {s} through its mantle half', 3, Y[m] + un(Y[m] - Q[m]) * PAD, Q[m], MF[s]); limb_out(f'arm {s} through the other half', 3, Y, Q, MF[t])
        Y = X[BO]; limb_out(f'body through mantle {s}', 3, Y, trunk(p, Y), MF[s]); Y = X[SKT]; limb_out(f'dress through mantle {s}', 2, Y, trunk(p, Y), MF[s]); m = MV[s]; m = m[(m - start[f'Mantle.{s}']) // gC >= 6]; m = m[np.linalg.norm(X[m] - trunk(p, X[m]), axis=1) < .25]; cloth_in(f'mantle {s} in the dress', 6, m, trunk(p, X[m]), SK, TR)
        t3, hi = SHT[s]; Y = X[t3].mean(1); limb_out('shin through the dress', 3, Y[hi], axis(Y[hi], p[ix[f'B_{s}_Calf']], p[ix[f'B_{s}_Foot']]), SK); Y = Y[~hi]; a_, b_ = p[ix[f'B_{s}_Foot']], p[ix[f'B_{s}_Toe0']]; Q = axis(Y, a_ - (b_ - a_) * .4 * np.array([1, 1, 0]), b_); c_ = len(o); limb_out('foot through the dress', 5, Y, Q, SK)
        if len(o) > c_:                                    # a toe that stands out UNDER the hem is no fault: only shallow points well inside the cloth count
            n_, l_, d_, T_, q_, u_ = o.pop(); k = (d_ < .022) & ((T_ - start['Skirt']) // nu < nz - 1).all(1)
            if k.any(): o.append((n_, l_, d_[k], T_[k], q_[k], u_[k]))
    cloth_in('front cloth in the dress', 4, FRV, trunk(p, X[FRV]), SK, TR)
    Y = X[SVL]; d, h = fast.nearest(Y, X, SHF, .05); Q = np.stack([axis(Y, a, z) for s in 'LR' for a, z in ((p[ix[f'B_{s}_Calf']] * .4 + p[ix[f'B_{s}_Foot']] * .6, p[ix[f'B_{s}_Foot']]), (p[ix[f'B_{s}_Foot']], p[ix[f'B_{s}_Toe0']]))]); Q = Q[np.linalg.norm(Q - Y, axis=2).argmin(0), np.arange(len(Y))]; m = (h >= 0) & (d < 0) & (d > -.035) & ~crosses(Y, Q, X, SHF)                  # hem points inside a shoe: up and out of it, the hem lies on the instep
    if m.any(): t = X[SHF[h[m]]]; q = bary(Y[m], t); c = (t * q[..., None]).sum(1); u = un(c - Y[m]); u[:, 2] = np.maximum(u[:, 2], .2); o.append(('hem in the shoe', 4, np.abs(d[m]), np.repeat(SVL[m][:, None], 3, 1), np.tile([1., 0, 0], (m.sum(), 1)), un(u)))
    for n, lim, ids, fl in (('floor dress', 3, SV, .001), ('floor mantle', 3, np.r_[MV['L'], MV['R']], .001), ('floor front', 3, FRV, .001)):
        z = X[ids][:, 2]; m = z < fl
        if m.any(): k = ids[m]; o.append((n, lim, fl - z[m], np.repeat(k[:, None], 3, 1), np.tile([1., 0, 0], (len(k), 1)), np.tile([0, 0, 1.], (len(k), 1))))
    return o
def un(v): return v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
