"""mouth.py shape|uv [level ...]: the mouth of the far levels (28 Dec). Level 1: rim = the oval that LOD0 shows from the front, own lining, all teeth of LOD0 (the four fangs WIDE times as wide); level 2: four short wedges in front of the painted mouth.
shape: work/tmp/r5/before/u<l>.npz -> work/reduce/m<l>.npz (Head without teeth and lining, for uv.py) and work/reduce/m<l>_add.npz (teeth, lining). uv: m<l>_uv.npz + add -> work/reduce/u<l>.npz; the added faces lie on flat colour in a strip at the top of the head sheet (bake.py paints it), wide enough for the small pictures."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
from geo import *; import src as S0
STRIP = {1: .07, 2: .10}; WIDE = {1: 1.1, 2: 1.2}; NP = 18; R5 = P / 'work/tmp/r5/before'
skin = np.flatnonzero(np.isin(S0.FN, ['Head'])); lin_ = np.flatnonzero(np.isin(S0.FN, ['Mouth'])); TS, TA = Tree(S0.V, S0.FC[skin]), Tree(S0.V, S0.FC[np.isin(S0.FN, ['Head', 'Mouth', 'GumUp', 'GumLow'])])
def wts(p, fs, T): d, i, _, b, n = T.near(p); return (S0.W[S0.FC[fs][i]] * b[..., None]).sum(1), un((S0.NR[fs][i] * b[..., None]).sum(1))
def oval(n):
    """n points of LOD0's lip edge as seen from the front, first one on top, then towards his left (+x)"""
    c = np.array([0, 1.671]); out = []
    for a in np.linspace(0, 2 * np.pi, 361)[:-1]:
        q = np.arange(.012, .05, .0001); o = np.c_[c[0] + q * np.sin(a), np.full(len(q), -.4), c[1] + q * np.cos(a)]; t, i, _ = TA.ray(o, [0, 1., 0]); lab = np.where(i >= 0, S0.FN[np.flatnonzero(np.isin(S0.FN, ['Head', 'Mouth', 'GumUp', 'GumLow']))[i]], ''); k = np.flatnonzero((lab == 'Head') & (t < .21))[0]; out.append(o[k] + [0, t[k], 0])
    p = np.array(out); p = (p + np.r_[p[:1], p[:0:-1]] * [-1, 1, 1]) / 2; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0)[:, [0, 2]], axis=1))]; g = np.linspace(0, s[-1], n + 1)[:-1]; pp = np.r_[p, p[:1]]; return np.stack([np.interp(g, s, pp[:, k]) for k in range(3)], 1)
def ring(p, r):
    """the points of p moved r outwards in the front view, on LOD0's skin"""
    c = np.array([0, 1.671]); d = un(p[:, [0, 2]] - c); q = p[:, [0, 2]] + d * r; o = np.c_[q[:, 0], np.full(len(p), -.4), q[:, 1]]; t = np.nanmin([TS.ray(o + [e, 0, 1e-5], [0, 1., 0])[0] for e in (-2e-4, 1.3e-4)], 0); return o + np.c_[np.zeros(len(p)), t, np.zeros(len(p))]
def pieces(name):
    """connected teeth of LOD0: list of face number arrays"""
    fs = np.flatnonzero(S0.FN == name); k = np.unique(np.round(S0.V * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()[S0.FC[fs]]; g = {}
    def fd(a):
        while g.setdefault(a, a) != a: a = g[a]
        return a
    for t in k: g[fd(t[0])] = fd(t[1]); g[fd(t[1])] = fd(t[2])
    c = np.array([fd(t[0]) for t in k]); return [fs[c == u] for u in np.unique(c)]
def flat(v, f, lab, w, n=None):
    x = v[f]; fn = un(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])); return dict(v=x.reshape(-1, 3), f=np.arange(3 * len(f)).reshape(-1, 3), lab=np.full(len(f), lab, 'U12'), w=w[f].reshape(-1, w.shape[1]), n=np.repeat(fn[:, None], 3, 1) if n is None else n)
def join(*p):
    o = 0; F = []
    for q in p: F.append(q['f'] + o); o += len(q['v'])
    return dict(v=np.concatenate([q['v'] for q in p]), f=np.concatenate(F), **{k: np.concatenate([q[k] for q in p]) for k in ('lab', 'w', 'n')})
def teeth(level, SK=None):
    out = []
    for nm in ('TeethUp', 'TeethLow'):
        for fs in pieces(nm):
            big = len(fs) > 4
            if level == 2 and not big: continue
            x = S0.V[S0.FC[fs]].copy(); w = S0.W[S0.FC[fs]].reshape(-1, S0.W.shape[1]); q = x.reshape(-1, 3); up = nm == 'TeethUp'; c = q.mean(0)
            if level == 1: q[:, 0] = c[0] + (q[:, 0] - c[0]) * (WIDE[1] if big else 1); out.append(dict(v=q, f=np.arange(len(q)).reshape(-1, 3), lab=np.full(len(fs), nm, 'U12'), w=w, n=S0.NR[fs])); continue
            zr, zt = (q[:, 2].max(), q[:, 2].min()) if up else (q[:, 2].min(), q[:, 2].max()); tip = q[q[:, 2].argmin() if up else q[:, 2].argmax()]; ro = q[np.abs(q[:, 2] - zr) < .3 * abs(zt - zr)]; h = np.ptp(ro[:, 0]) / 2 * WIDE[2]; cx = ro[:, 0].mean() * .86; y0, y1 = ro[:, 1].min(), ro[:, 1].max(); zc = 1.6955 if up else 1.6490
            v = np.array([[cx - h, y1, zc], [cx + h, y1, zc], [cx, y0 - .003, zc], [tip[0], tip[1] - .001, zt]]); dep = lambda q: SK.ray(np.c_[q[:, 0], np.full(len(q), -.4), q[:, 2]], [0, 1., 0])[0] - .4; v[:, 1] = dep(v) - [.0008, .0008, .003, .001]; q = np.concatenate([(v[[a, 3, 2]] * np.array(b)[:, None]).sum(0)[None] for a in (0, 1) for b in np.random.default_rng(1).dirichlet([1, 1, 1], 200)]); v[:, 1] -= max(0, np.nanmax(q[:, 1] - dep(q))) + .0004; print('wedge', nm, 'y mm', (v[:, 1] * 1e3).round(1).tolist()); f = np.array([[0, 3, 2], [2, 3, 1]]); f = f if up else f[:, ::-1]; ww, _ = wts(v, fs, Tree(S0.V, S0.FC[fs])); out.append(flat(v, f, nm, ww))
    return out
def shape(l):
    g = np.load(R5 / f'u{l}.npz'); v, f, lab, w, n = g['v'].copy(), g['f'], g['lab'].astype('U12'), g['w'].copy(), g['n'].copy(); add = teeth(l, Tree(v, f[lab == 'Head']))
    if l == 1:
        key = np.unique(np.round(v * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); hd = lab == 'Head'; K = key[f]; mouth = set(K[lab == 'Mouth'].ravel().tolist()); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f].mean(1); un_ = un(fn)
        # inside of the lips: head faces near the mouth that do not look forward and hang on the lining with two corners
        inner = hd & (np.abs(c[:, 0]) < .034) & (c[:, 2] > 1.625) & (c[:, 2] < 1.76) & (c[:, 1] < -.13) & (un_[:, 1] > -.35) & np.array([sum(int(x) in mouth for x in t) >= 1 for t in K]) & (np.abs(un_[:, 0]) < .5); print('inner lip faces', np.flatnonzero(inner).tolist())
        use = ~(inner | np.isin(lab, ['Mouth', 'TeethUp', 'TeethLow'])); H_ = np.flatnonzero(use & hd); cnt = {}
        for t in H_:
            for a in range(3): cnt[(K[t][a], K[t][(a + 1) % 3])] = (t, a)
        rim = {a: b for (a, b) in cnt if (b, a) not in cnt}; pos = {}; [pos.setdefault(int(k), v[i]) for i, k in enumerate(key)]
        s = min((a for a in rim if abs(pos[a][0]) < .03 and pos[a][1] < -.2 and 1.62 < pos[a][2] < 1.71), key=lambda a: abs(pos[a][0] + .0137) + abs(pos[a][2] - 1.696)); loop = [s]
        while rim[loop[-1]] != s: loop.append(rim[loop[-1]])
        O = oval(NP); M_ = O; O = ring(O, .0085); L = np.array([pos[a] for a in loop]); ang = lambda p: np.arctan2(p[:, 0], p[:, 2] - 1.671) % (2 * np.pi); print('rim', len(loop), (L * 1e3).round(1).tolist()); sg = np.sign(np.sum(np.sin(np.diff(np.r_[ang(L), ang(L)[:1]])))); O, M_ = (O, M_) if sg > 0 else (O[::-1], M_[::-1]); ao = ang(O); d = np.abs((ang(L)[:, None] - ao[None] + np.pi) % (2 * np.pi) - np.pi)
        # corners of the old rim to points of the oval, in order, no point twice
        best = None
        for st in range(NP):
            idx = [st]; ok = True; e = d[0, st]
            for i in range(1, len(loop)):
                r = [j for j in range(idx[-1] + 1, st + NP - (len(loop) - 1 - i))]; j = min(r, key=lambda j: d[i, j % NP]) if r else None
                if j is None: ok = False; break
                idx.append(j); e += d[i, j % NP]
            if ok and (best is None or e < best[0]): best = (e, idx)
        idx = best[1]; new_v, new_w = [], []; nv = len(v); OW, ON = wts(O, skin, TS); at = {}; print('oval points per corner', [j % NP for j in idx], 'moved mm', [round(float(np.linalg.norm(O[j % NP] - L[i])) * 1e3, 1) for i, j in enumerate(idx)])
        for i, a in enumerate(loop): m = key == a; v[m] = O[idx[i] % NP]; w[m] = OW[idx[i] % NP]
        F2, N2, B2 = f[use].tolist(), n[use].tolist(), lab[use].tolist(); back = {int(t): k for k, t in enumerate(np.flatnonzero(use))}; onrim = {}
        for i, a in enumerate(loop):
            b = loop[(i + 1) % len(loop)]; t, k = cnt[(a, b)]; j0, j1 = idx[i], idx[(i + 1) % len(loop)] + (NP if i == len(loop) - 1 else 0); r = back[t]; T_ = f[t]; ia, ib, ic = T_[k], T_[(k + 1) % 3], T_[(k + 2) % 3]; na, nb, nc = n[t][k], n[t][(k + 1) % 3], n[t][(k + 2) % 3]; chain = [ia]; cn = [ON[j0 % NP]]
            for j in range(j0 + 1, j1): new_v.append(O[j % NP]); new_w.append(OW[j % NP]); chain.append(nv + len(new_v) - 1); cn.append(ON[j % NP])
            chain.append(ib); cn.append(ON[j1 % NP])
            for q in range(len(chain) - 1):
                tri_, nn = [chain[q], chain[q + 1], ic], [cn[q], cn[q + 1], nc]
                if q == 0: F2[r], N2[r] = tri_, nn
                else: F2.append(tri_); N2.append(nn); B2.append('Head')
        F2 = [list(t) for t in F2]; jo = {}      # points of the outer ring by number, then the lip itself: outer ring to lip edge
        for i in range(len(loop)):
            jo[idx[i] % NP] = int(np.flatnonzero(key == loop[i])[0])
        k_ = 0
        for i in range(len(loop)):
            for j in range(idx[i] + 1, idx[(i + 1) % len(loop)] + (NP if i == len(loop) - 1 else 0)): jo[j % NP] = nv + k_; k_ += 1
        m0 = nv + len(new_v); MW, MN = wts(M_, skin, TS); new_v += list(M_); new_w += list(MW)
        for j in range(NP): a, b = jo[j], jo[(j + 1) % NP]; F2 += [[b, a, m0 + j], [m0 + (j + 1) % NP, b, m0 + j]]; N2 += [[ON[(j + 1) % NP], ON[j], MN[j]], [MN[(j + 1) % NP], ON[(j + 1) % NP], MN[j]]]; B2 += ['Head'] * 2
        O, OW = M_, MW
        v = np.r_[v, new_v]; w = np.r_[w, new_w]; f, n, lab = np.array(F2), np.array(N2), np.array(B2); fn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); bad = np.flatnonzero((fn * n.mean(1)).sum(1) < .2); print('faces against their normals', [(int(i), lab[i], (v[f[i]].mean(0) * 1e3).round().tolist()) for i in bad if lab[i] == 'Head'])
        # lining: lip edge, behind the lip, wide cave, end; it looks inwards
        ctr = np.array([0, 0, 1.671]); o = O - ctr; z = o[:, 2]; upw = np.clip(z / .027, 0, 1)
        A = O + np.c_[o[:, 0] * .12, np.full(NP, .005), z * .04 + .013 * upw]; B = np.c_[O[::2, 0] * 1.35, np.full(NP // 2, -.182), 1.671 + np.where(z[::2] > 0, z[::2] * 2.3, z[::2] * .62)]; E = np.array([[0, -.140, 1.700]]); X = np.r_[O, A, B, E]; t = []
        for i in range(NP): j = (i + 1) % NP; t += [[i, j, NP + j], [i, NP + j, NP + i]]
        for i in range(NP // 2): j = (i + 1) % (NP // 2); p, q, r_ = NP + 2 * i, NP + 2 * i + 1, NP + (2 * i + 2) % NP; b0, b1 = 2 * NP + i, 2 * NP + j; t += [[p, q, b0], [q, b1, b0], [q, r_, b1], [b0, b1, 2 * NP + NP // 2]]
        t = np.array(t); c = X[t].mean(1); m = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]); axis = np.c_[np.zeros(len(t)), c[:, 1], np.where(c[:, 1] > -.185, 1.700, 1.675)]; print('lining looks in', float(((m * (axis - c)).sum(1) > 0).mean()))
        if ((m * (axis - c)).sum(1) > 0).mean() < .5: t = t[:, ::-1]
        XW, _ = wts(X, lin_, Tree(S0.V, S0.FC[lin_])); XW[:NP] = OW; add.append(flat(X, t, 'Mouth', XW)); u0 = use
    else: u0 = np.ones(len(f), bool)
    ren = np.full(len(u0), -1); ren[u0] = np.arange(u0.sum()); a = join(*add); print('LOD', l, 'faces', len(f) + len(a['f']), 'before', len(u0), 'added', len(a['f'])); np.savez(P / f'work/reduce/m{l}.npz', v=v, f=f, lab=lab, w=w, n=n, twin=np.r_[g['twin'][u0], np.zeros(len(f) - int(u0.sum()), bool)], uv_Body=g['uv_Body'], fid_Body=ren[g['fid_Body']]); assert ren[g['fid_Body']].min() >= 0; np.savez(P / f'work/reduce/m{l}_add.npz', **a)
def uv(l):
    g, a = np.load(P / f'work/reduce/m{l}_uv.npz'), np.load(P / f'work/reduce/m{l}_add.npz'); s = STRIP[l]; b = np.load(P / f'work/reduce/m{l}.npz'); na = len(a['f']); X = a['v'][a['f']]; k = a['lab'].astype(str); U = np.zeros((na, 3, 2)); c = 1 - s / 2      # three fields of the strip: upper teeth, lower teeth, lining (dark above to red below)
    for nm, x0 in (('TeethUp', .15), ('TeethLow', .42)): m = k == nm; U[m] = np.array([[x0 - .04, c - s * .12], [x0 + .04, c - s * .12], [x0, c + s * .12]])
    m = k == 'Mouth'; z = np.clip((X[m][..., 2] - 1.645) / .06, 0, 1); U[m] = np.stack([.95 - z * .30, np.broadcast_to(c + np.array([-.12, .0, .12]) * s, z.shape)], -1)
    uh = g['uv_Head'].copy(); uh[..., 1] *= 1 - s; f = np.r_[b['f'], a['f'] + len(b['v'])]; np.savez_compressed(P / f'work/reduce/u{l}.npz', v=np.r_[b['v'], a['v']], f=f, lab=np.r_[b['lab'].astype('U12'), k.astype('U12')], w=np.r_[b['w'], a['w']], n=np.r_[b['n'], a['n']], twin=np.r_[b['twin'], np.zeros(na, bool)], uv_Body=b['uv_Body'], fid_Body=b['fid_Body'], uv_Head=np.r_[uh, U], fid_Head=np.r_[g['fid_Head'], np.arange(na) + len(b['f'])], strip=s); print('LOD', l, len(f), 'faces, head', len(uh) + na)
if __name__ == '__main__':
  for l in [int(x) for x in (sys.argv[2:] or ['1'])]: dict(shape=shape, uv=uv)[sys.argv[1]](l)
