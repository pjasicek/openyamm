"""Game mesh of the skin -> parts/Skin.npz (with the detailed one). What the vest hides deeper than 7 cm behind its edges is left out. skin_low.py [target]"""
import sys
from skin import *
from nb import load, Tree, tris, thin, Part
from garment import border, biggest
import eyelid
def hidden(v, T):
    p = load('Vest'); PT, s = tris(p.lf); o = np.array([str(x) for x in p.lm])[s] == 'vest'; t = Tree(p.lv, PT[o]); b = p.lv[np.unique(border(PT[o]))]; c = v[T].mean(1); n = unit(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])); q = B.sp(c); far = cKDTree(b).query(c)[0] > .095; ax = np.c_[0 * c[:, 0], np.interp(c[:, 2], [.9, .985, 1.115, 1.245, 1.34], [.122, .118, .088, .018, -.09]), c[:, 2] - .02]; d = unit(c - ax); hit = t.rays(c - d * .004, d, .10)[1] >= 0; hn = t.rays(c, n, .10)[1] >= 0; return (far & (hit | hn) & (q[:, 0] < .20)) | (c[:, 2] < 1.02) & (q[:, 0] < .16) & (q[:, 1] < .10)
def inclump(p, far=.004):
    """points on the big clumps"""
    c = dict(np.load(W / 'clumps.npz')); f = Fur(c, fill=1.5, crown=.62); f.r += .02; return f(p, np.full(len(p), .05), .004) < far
def dens(p):
    q = B.sp(p); h = ss(.36, .44, q[:, 1]) * (q[:, 0] < .16); eye = np.exp(-(np.linalg.norm(q - H.to(H.EYE) * [1, -1, 1], axis=1) / .034) ** 4); nose = ss(.585, .605, q[:, 1]); ear = np.exp(-(np.linalg.norm(q - H.to(H.EAR + [0, 0, .035]) * [1, -1, 1], axis=1) / .055) ** 4); hd = np.linalg.norm(np.maximum(0, np.maximum(HANDPTS.min(0) - q, q - HANDPTS.max(0))), axis=1) < .02; arm_ = q[:, 0] > .22; return np.clip(.29 + .38 * h + .10 * eye + .20 * nose + .18 * ear + .42 * hd + .02 * arm_ + .17 * inclump(p), 0, 1)
if __name__ == '__main__':
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 5000; t = dict(np.load(W / 'tufts.npz')); lo, hi = [-.62, -.67, .78], [.62, .34, 1.60]; fu = Fur(t, .12); c_l = dict(np.load(W / 'clumps.npz')); fc = Fur(c_l, fill=1.5, crown=.62)
    D = np.load(W / 'skin_d.npz'); T, _ = tris(pad(D['f'])); v = D['v'].astype(float); k = ~hidden(v, T); DV, DT = biggest(v, T[k])
    import os; c_ = W / 'tmp/low_fine.npz'
    if os.environ.get('REUSE') == '1': z_ = np.load(c_); V, T = z_['V'], z_['T']
    else: V, F = surface(lambda p: fc(p, base(p) - .0030 * furry(B.sp(p)) * ss(.33, .27, B.sp(p)[:, 1]), .004), lo, hi, .0034, verbose='low'); V = relax(V, F, 1); T, _ = tris(pad(F)); k = ~hidden(V, T); V, T = biggest(V, T[k]); np.savez(c_, V=V, T=T)
    CV, CT = eyelid.cut_open(V, T); u, t_, _ = thin(CV, CT, target - 260, dens); P_ = lambda T: np.c_[T, np.full(len(T), -1)]
    vv, tt = eyelid.sew(CV[u], t_, V, T); t_ = tt; tr_ = Tree(V, T); q0 = B.sp(vv); free = ((q0[:, 1] < .33) & (q0[:, 0] < .2) & (np.linalg.norm(q0 - H.to(H.EAR + [0, 0, .035]) * [1, -1, 1], axis=1) > .075)) | (q0[:, 0] >= .2) & (np.linalg.norm(np.maximum(0, np.maximum(HANDPTS.min(0) - q0, q0 - HANDPTS.max(0))), axis=1) > .02)
    for it in range(12):                                       # triangles of the thinned mesh that lie the wrong way round: their corners go to the middle of their neighbours and back onto the skin
        fn = np.cross(vv[tt[:, 1]] - vv[tt[:, 0]], vv[tt[:, 2]] - vv[tt[:, 0]]); q_, j_, _ = tr_.near(vv[tt].mean(1)); bad = (fn * tr_.N[j_]).sum(1) < .15 * np.linalg.norm(fn, axis=1); bad &= free[tt].any(1)
        if not bad.any(): break
        b_ = np.unique(tt[bad]); b_ = b_[free[b_]]; e_ = np.vstack([tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]); e_ = np.vstack([e_, e_[:, ::-1]]); s_ = np.zeros_like(vv); n_ = np.zeros(len(vv)); np.add.at(s_, e_[:, 0], vv[e_[:, 1]]); np.add.at(n_, e_[:, 0], 1); m_ = s_ / np.maximum(n_, 1)[:, None]; vv[b_] = vv[b_] * .4 + m_[b_] * .6; q_ = tr_.near(vv[b_])[0]; vv[b_] = q_ if it < 6 else vv[b_] * .5 + q_ * .5
    PV = load('Vest'); PT, s_ = tris(PV.lf); PT = PT[np.array([str(x) for x in PV.lm])[s_] == 'vest']; tv = Tree(PV.lv, PT); nn = normals(vv, tt); dc = cKDTree(PV.lv[np.unique(border(PT))]).query(vv)[0]; cov = (tv.rays(vv, nn, .035)[1] >= 0) & (np.abs(vv[:, 0]) < .27) & (vv[:, 2] > 1.05); cov &= ~(inclump(vv) & (dc < .024)); vv = vv - nn * (.012 * ss(.012, .034, dc) * cov)[:, None]; print('skin under the vest drawn in:', int(cov.sum()))      # so that a turned neck does not come through
    VT, sv = tris(PV.f); VT = VT[np.array([str(x) for x in PV.m])[sv] == 'vest']; t_o = Tree(PV.v, VT); db = cKDTree(PV.v[np.unique(border(VT))]); i_ = np.flatnonzero((DV[:, 2] > 1.02) & (np.abs(DV[:, 0]) < .27)); icl = inclump(DV[i_]); up_ = 0      # detailed skin: no tuft comes through the cloth
    for _ in range(3):
        qv, jv, dv_ = t_o.near(DV[i_]); s_v = ((DV[i_] - qv) * t_o.N[jv]).sum(1); w_v = ss(.0015, .008, db.query(qv)[0]); m_v = (dv_ < .03) & (s_v > -.007) & (w_v > 0) & ~icl; DV[i_[m_v]] -= (t_o.N[jv] * ((s_v + .008) * w_v)[:, None])[m_v]; up_ = max(up_, int((m_v & (s_v > 0)).sum()))
    print('tufts through the vest, points put back:', up_)
    print('turned triangles left', int(bad.sum())); Part('Skin', DV, P_(DT), ['skin'] * len(DT), vv, P_(t_), ['skin'] * len(t_)).save(); print('Skin: detailed', len(DT), 'game', len(t_))
