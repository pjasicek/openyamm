"""mend.py go: small moves of points after the freeze (same points, same triangles, same UVs): the lining goes back where it came through the cloth, and the trousers' hole for the tail closes round the tail. Written into work/frozen/rig.npz and the v of geo_*.npz; always starts from rig_1.npz (reshape.py), so it may be run again."""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from motion import *
from nb import Tree
import shutil
Z = P / 'work/frozen'; src = Z / 'rig_1.npz'; V00 = np.load(Z / 'rig_0.npz')['v'].astype(float)      # rig_0 = as frozen, rig_1 = after reshape.py
r = dict(np.load(src)); F = r['f']; fp = r['fpart'].astype(str); mat = r['mat'].astype(str); v = r['v'].astype(float).copy(); v0 = v.copy()
def close(p, tri):
    """nearest point of the triangles for every p: (distance, point, triangle)"""
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; best = np.full(len(p), 9.); pt = np.zeros((len(p), 3)); ti = np.zeros(len(p), int); G = np.linspace(0, 1, 9); W = np.array([[1 - i - j, i, j] for i in G for j in G if i + j <= 1.0001])
    from scipy.spatial import cKDTree
    S = np.einsum('kc,fcx->fkx', W, np.stack([a, b, c], 1)); t = cKDTree(S.reshape(-1, 3)); d, i = t.query(p); return d, S.reshape(-1, 3)[i], i // len(W)
for o_, i_ in (('vest', 'vestin'), ('pants', 'pantsin')):
    out = F[mat == o_]; inn = np.setdiff1d(np.unique(F[mat == i_]), np.unique(out))
    for _ in range(6):
        n = np.cross(v[out[:, 1]] - v[out[:, 0]], v[out[:, 2]] - v[out[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; T = v[F[mat == i_]]; d, q, t = close(v[inn], out); s = ((v[inn] - q) * n[t]).sum(1); m = np.clip(s + .0055, 0, .012) * (d < .02); v[inn] -= n[t] * m[:, None] * .7
    print(o_, 'lining points moved', int((np.linalg.norm(v[inn] - v0[inn], axis=1) > 5e-4).sum()), 'most mm', round(np.linalg.norm(v[inn] - v0[inn], axis=1).max() * 1e3, 1))
rim = np.intersect1d(np.unique(F[mat == 'pants']), np.unique(F[mat == 'pantsin'])); d, q, qt = close(v[rim], F[fp == 'Tail']); k = (d < .034) & (v[rim][:, 1] > .17); u = (q - v[rim])[k]; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]; v[rim[k]] = q[k] + u * .012; print('hole of the tail: points', int(k.sum()), 'most mm', round(np.linalg.norm(v - v0, axis=1)[rim[k]].max() * 1e3, 1))
# whiskers: three rows of three on each cheek, 11 mm apart, nearly side by side (not out of one point), thin
rng = np.random.default_rng(5); wk = np.unique(F[fp == 'Whiskers']).reshape(18, 7); hd = F[(fp == 'Head') & (mat == 'skin')]
import body, head
for i, W_ in enumerate(wk):
    sd = np.sign(v0[W_[0], 0]); row, colm = divmod(i % 9, 3); y = -.590 + .0125 * colm + .005 * (row % 2) + rng.uniform(-.0012, .0012); z = 1.3285 - .0105 * row + .0015 * colm; h = head.H if hasattr(head, 'H') else None
    xs = np.linspace(.062, .004, 240); ins = np.array(head.field(head.to(np.c_[xs, np.full(240, y), np.full(240, z)]))); x = xs[np.argmax(ins < 0)]; p_ = head.to(np.array([[x, y, z]]))[0] * [1, -1, 1]; a_, b_, c_ = (v0[hd[:, j]] for j in range(3)); dn_ = np.cross(b_ - a_, c_ - a_); den = dn_[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); tt = ((a_ - p_) * dn_).sum(1) / den; hit = p_ + tt[:, None] * [1., 0, 0]; ok = np.minimum.reduce([(np.cross(b_ - a_, hit - a_) * dn_).sum(1), (np.cross(c_ - b_, hit - b_) * dn_).sum(1), (np.cross(a_ - c_, hit - c_) * dn_).sum(1)]) >= 0; tt = tt[ok & (tt > -.06) & (tt < .03)]; dx_ = float(tt.max()) if len(tt) else 0.; L_ = (.098, .112, .104)[colm] * rng.uniform(.9, 1.08); az = np.radians((62, 74, 88)[colm] + rng.uniform(-4, 4)); el = np.radians((13, -3, -20)[row] + rng.uniform(-3, 3)); dr = np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el) * .55, np.sin(el)]); dr /= np.linalg.norm(dr)
    t_ = np.array([0, .47, 1.]); c = np.array([x, y, z]) + np.outer(t_ * L_ - .004, dr) + np.outer(L_ * t_ ** 2.1, [0, .30, -.16 - .05 * row]); c = head.to(c) * [1, -1, 1]; c[:, 0] += dx_ - .001; c = c * [sd, 1, 1]; d_ = c[2] - c[0]; d_ /= np.linalg.norm(d_); e1 = np.cross(d_, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, d_); a0 = np.arange(3) * 2 * np.pi / 3; tri_ = F[(F == W_[6]).any(1)][0]
    for flip in (1, -1):                                   # the way round that shows the tube from outside
        for j, rr in ((0, .00125), (1, .00085)): v[W_[j * 3:j * 3 + 3]] = c[j] + rr * (np.outer(np.cos(a0 * flip), e1) + np.outer(np.sin(a0 * flip), e2))
        v[W_[6]] = c[2]; t3 = v[tri_]; nn = np.cross(t3[1] - t3[0], t3[2] - t3[0])
        if nn @ (t3.mean(0) - (c[1] * .667 + c[2] * .333)) > 0: break
# boots: the edge of the leather lies down on the toes, heel and sole are rounded
from scipy.spatial import cKDTree
GW = np.array([[1 - i - j, i, j] for i in np.linspace(0, 1, 11) for j in np.linspace(0, 1, 11) if i + j <= 1.0001]); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for sd in (1, -1):
    B = F[fp == 'Boots']; B = B[v0[B].mean(1)[:, 0] * sd > 0]; e = np.sort(np.r_[B[:, [0, 1]], B[:, [1, 2]], B[:, [2, 0]]], 1); u, cn = np.unique(e, axis=0, return_counts=True); op = np.unique(u[cn == 1]); allb = np.unique(B); inner = np.zeros(len(v), bool); inner[allb[allb >= op.min()]] = True if op.min() > allb.min() + 50 else False; assert inner.any() and inner[op].all()
    T_ = F[fp == 'Toes']; T_ = T_[v0[T_].mean(1)[:, 0] * sd > 0]; tn = np.cross(v0[T_[:, 1]] - v0[T_[:, 0]], v0[T_[:, 2]] - v0[T_[:, 0]]); tn /= np.linalg.norm(tn, axis=1)[:, None]; S = np.einsum('kc,fcx->kfx', GW, v0[T_]); fi = np.tile(np.arange(len(T_)), len(GW)); S = S.reshape(-1, 3); tr = cKDTree(S); near_ = lambda p: (lambda i: (S[i], tn[fi[i]]))(tr.query(p)[1])
    pr = u[inner[u[:, 0]] != inner[u[:, 1]]]; rim_ = np.unique(pr); rim_ = rim_[v0[rim_, 2] < .13]; q, nq = near_(v0[rim_]); dist = np.linalg.norm(v0[rim_] - q, axis=1); tg = q + nq * np.where(inner[rim_], -.0012, .0022)[:, None]; dv = tg - v0[rim_]; low = sm(.012, .030, v0[rim_, 2]); dv *= (low * (dist < .034))[:, None]; dv *= np.minimum(1, .024 / np.maximum(np.linalg.norm(dv, axis=1), 1e-9))[:, None]
    for g_ in (True, False):
        R_ = rim_[inner[rim_] == g_]; dr_ = dv[inner[rim_] == g_]; o = allb[(inner[allb] == g_) & (v0[allb, 2] < .16)]; d = np.linalg.norm(v0[o][:, None] - v0[R_][None], axis=2); w_ = np.exp(-(d / .012) ** 2) + 1e-12; w_ /= w_.sum(1)[:, None]; v[o] = v0[o] + (w_ @ dr_) * (1 - sm(.004, .040, d.min(1)))[:, None]; v[R_] = v0[R_] + dr_
    out_ = allb[~inner[allb] & (v0[allb, 2] < .16) & (v0[allb, 1] < .10)]
    for _ in range(4): q, nq = near_(v[out_]); s_ = ((v[out_] - q) * nq).sum(1); m = np.clip(.0028 - s_, 0, .012) * (np.linalg.norm(v[out_] - q, axis=1) < .012) * sm(.012, .03, v0[out_, 2]); v[out_] += nq * m[:, None]
    fn = lambda x, k: np.cross(x[B[k][:, 1]] - x[B[k][:, 0]], x[B[k][:, 2]] - x[B[k][:, 0]]); s_l = allb[v0[allb, 2] < .060]; x = v0[s_l]; ax0, ax1 = np.array([.172 * sd, .150]), np.array([.225 * sd, .040]); t_ = np.clip(((x[:, :2] - ax0) @ (ax1 - ax0)) / ((ax1 - ax0) @ (ax1 - ax0)), 0, 1); c = ax0 + t_[:, None] * (ax1 - ax0); r_ = x[:, :2] - c; l = np.linalg.norm(r_, axis=1); r_ /= np.maximum(l, 1e-6)[:, None]; edge = sm(.012, .032, l) * sm(-.0, .06, x[:, 1]); heel = sm(.10, .16, x[:, 1]); base = v[s_l].copy(); low = sm(.018, .006, x[:, 2]); amt = np.ones(len(s_l))
    go_ = lambda a: base + np.c_[-r_ * (a * edge * (.0085 * low + .0028 * sm(.060, .02, x[:, 2]) * (1 - low)))[:, None], a * edge * low * (.0022 + .0030 * heel) + inner[s_l] * low * .0035]; k_ = np.isin(B, s_l).any(1)
    for _ in range(25):                                    # no face may turn over: there the move is made smaller
        v[s_l] = go_(amt); n0_, n1_ = fn(v0, k_), fn(v, k_); bad = (n0_ * n1_).sum(1) < .35 * np.linalg.norm(n0_, axis=1) * np.linalg.norm(n1_, axis=1)
        if not bad.any(): break
        amt[np.isin(s_l, np.unique(B[k_][bad]))] *= .75
    print('sole: faces still turned', int(bad.sum()), 'share of the move', round(float(amt[edge > .5].mean()), 2))
    vv = np.unique(B); print('boot', sd, 'rim off the toes mm before', (dist[inner[rim_]] * 1e3).round(0).astype(int).tolist(), 'moved most', round(np.linalg.norm(v[vv] - v0[vv], axis=1).max() * 1e3, 1), 'lowest', round(v[vv, 2].min() * 1e3, 1))
# lower half of the arm holes: the cloth lies on the ribs, so nobody looks into the vest past its edge
sk_ = F[np.isin(fp, ('Head', 'Arms')) & (mat == 'skin')]; sn_ = np.cross(v0[sk_[:, 1]] - v0[sk_[:, 0]], v0[sk_[:, 2]] - v0[sk_[:, 0]]); sn_ /= np.maximum(np.linalg.norm(sn_, axis=1), 1e-12)[:, None]; S = np.einsum('kc,fcx->kfx', GW, v0[sk_]).reshape(-1, 3); tr = cKDTree(S); vb = v.copy(); rh = np.intersect1d(np.unique(F[mat == 'vest']), np.unique(F[mat == 'vestin'])); rh = rh[(v0[rh, 2] > 1.26) & (v0[rh, 2] < 1.352) & (np.abs(v0[rh, 0]) > .135) & (v0[rh, 1] > -.125)]; al_ = np.unique(F[fp == 'Vest']); lin_ = np.setdiff1d(np.unique(F[mat == 'vestin']), np.unique(F[mat == 'vest'])); dr_ = np.linalg.norm(v0[al_][:, None] - v0[rh][None], axis=2).min(1); f_ = 1 - sm(.025, .085, dr_); d_, i_ = tr.query(v[al_]); n_ = sn_[i_ % len(sk_)]; s_ = ((v[al_] - S[i_]) * n_).sum(1); want = np.where(np.isin(al_, lin_), .0012, .0032); mv = np.clip(s_ - want, 0, .014) * f_ * (d_ < .03); v[al_] -= n_ * mv[:, None]; print('arm holes: points', int((mv > .001).sum()), 'most mm', round(mv.max() * 1e3, 1))
cw = np.unique(F[fp == 'HandClaws']); assert len(cw) == 128; cw = cw.reshape(8, 16)      # the root of each claw stays inside the finger: it came out below as a splinter
for c in cw: m = v0[c[:5]].mean(0); assert np.linalg.norm(v0[c[:5]] - m, axis=1).max() < .012; v[c[:5]] = m + (v0[c[:5]] - m) * .45
def smooth(x, k): a = np.cross(x[F[k][:, 1]] - x[F[k][:, 0]], x[F[k][:, 2]] - x[F[k][:, 0]]); n = np.zeros((len(x), 3)); [np.add.at(n, F[k][:, c], a) for c in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def turn(n, a, b):
    """n turned as a was turned into b (per corner)"""
    ax = np.cross(a, b); c = (a * b).sum(-1, keepdims=True); return n * c + np.cross(ax, n) + ax * (ax * n).sum(-1, keepdims=True) / np.maximum(1 + c, .05)
nm = [str(x) for x in r['names']]; w0 = r['w'].copy(); wn = r['w'].astype(float).copy(); bt = np.zeros(len(v), bool); bt[np.unique(F[np.isin(fp, ('Boots', 'Laces', 'Toes'))])] = True
for s_ in 'LR':                                            # the boot's upper over the toes, and the toes, hung on the shin and stood up as a flap: below the ankle it goes with the foot
    j, k_ = nm.index(f'B_{s_}_Calf'), nm.index(f'B_{s_}_Foot'); t_ = np.clip((.175 - v0[:, 2]) / .075, 0, 1); t_ = t_ * t_ * (3 - 2 * t_) * bt; m = wn[:, j] * t_; wn[:, j] -= m; wn[:, k_] += m; print('upper', s_, 'points', int((m > .02).sum()))
wn[rim[k]] = w0[F[fp == 'Tail'][qt[k]]].mean(1); tz = np.unique(F[fp == 'Tail'])      # the hole's rim goes with the tail it touches, so no gap opens when the tail swings
wsk = w0[sk_[i_ % len(sk_)]]; bc_ = GW[i_ // len(sk_)]; f2 = (f_ * (d_ < .03))[:, None]; wn[al_] = wn[al_] * (1 - f2) + np.einsum('kc,kcj->kj', bc_, wsk) * f2      # and hangs on the ribs there
r['w'] = wn.astype(w0.dtype)
r['w'] /= r['w'].sum(1)[:, None]
def poke(v, name):
    """places where a lining lies in front of its own cloth, over the poses"""
    c = np.load(Z / 'clips.npz')
    if c['Standing|R'].shape[1] != NJ: return print('clips of another skeleton: not looked at')
    w = r['w'].astype(float); tot = []; I = {'vestin': 'vest', 'pantsin': 'pants'}
    for cl, f in (('Standing', 0), ('Walking', 6), ('Running', 5), ('Sprint', 2), ('Attack', 14), ('Attack', 24), ('Hit', 6), ('Dead', 0)):
        Q = c[cl + '|R'][f] @ BR.transpose(0, 2, 1); t_ = c[cl + '|p'][f] - np.einsum('jab,jb->ja', Q, Bp); x = np.einsum('vj,jab,vb->va', w, Q, v, optimize=True) + w @ t_; n = np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]]); T = Tree(x, F); ln = np.isin(mat, list(I)); hits = 0
        for az in range(0, 360, 45):
            for el in (0, 35):
                a, e = math.radians(az), math.radians(el); dd = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); k = np.flatnonzero(ln & (n @ dd < 0)); g = x[F[k]].mean(1)      # the lining's outer side is turned away from the cloth: seen from outside it is a back face... so look at its front faces turned out
                k = np.flatnonzero(ln & (n @ dd > 0)); g = x[F[k]].mean(1); free = T.rays(g + dd * 5e-4, np.repeat(dd[None], len(k), 0), 3.)[1] < 0; b = T.rays(g[free] - dd * 5e-4, np.repeat(-dd[None], int(free.sum()), 0), .02)[1]; hits += int(((b >= 0) & np.isin(mat[b], list(I.values())) & (n[b] @ dd > 0)).sum())
        tot.append(f'{cl}{f}:{hits}')
    print(name, *tot)
poke(v0, 'lining before cloth, was'); poke(v, 'now')
def corners(q):
    n = q['n0'].astype(float).copy(); pt = q['part'].astype(str); k = pt == 'Whiskers'; n[k] = smooth(v, fp == 'Whiskers')[q['f'][k]]
    for x in np.unique(pt):                                # turned as the surface was turned by reshape.py and by the moves here
        if x in ('Whiskers', 'Sword'): continue
        k = pt == x; a, b = smooth(V00, fp == x)[q['f'][k]], smooth(v, fp == x)[q['f'][k]]; o = b if x == 'Laces' else turn(n[k], a, b); l_ = np.linalg.norm(o, axis=2, keepdims=True); bad = (l_ < .5) | ((a * b).sum(2, keepdims=True) < 0); n[k] = np.where(bad & (np.linalg.norm(b, axis=2, keepdims=True) > .5), b, np.where(bad, n[k], o)); print(x, 'corners laid anew', int(bad.sum()))
    k = pt == 'Boots'
    if k.any(): b = smooth(v, fp == 'Boots')[q['f'][k]]; lo_ = (np.linalg.norm((v - v0)[:, :2], axis=1) > .002) & (v0[:, 2] < .016); m = lo_[q['f'][k]]; t_ = n[k]; t_[m] = b[m]; n[k] = t_      # round heel and sole: one normal over the edge
    k = (pt == 'Vest') & ~q['lin']
    if k.any():                                            # the vest's light follows its broad shape, not each small dent of the game mesh; the folds come from the normal map (folds.py)
        c = q['f'][k].ravel(); x = v[c]; m = n[k].reshape(-1, 3); t = cKDTree(x); o = m.copy()
        for i, nb in enumerate(t.query_ball_point(x, .045)): nb = np.array(nb); u = m[nb] @ m[i]; g_ = np.exp(-((x[nb] - x[i]) ** 2).sum(1) / (2 * .018 ** 2)) * np.clip(u - .3, 0, 1); o[i] = g_ @ m[nb]
        n[k] = (o / np.linalg.norm(o, axis=1)[:, None]).reshape(-1, 3, 3)
    return (n / np.linalg.norm(n, axis=2, keepdims=True)).astype(q['n0'].dtype)
if sys.argv[1:] == ['go']:
    vq = v.copy()      # two points of fur hidden under the cloth of his left shoulder came through it when the arm lies out on the ground (panel 2, T3): drawn in, light and all other points as they were
    for i, w_, d_ in ((2784, (-.179, -.956, -.233), .005), (2818, (-.229, -.895, .383), .007)): assert set(mat[(F == i).any(1)]) == {'skin'}; vq[i] -= np.array(w_) * d_
    import elbow; vt = vq.copy(); EF = F[fp == 'Arms']; vq = elbow.relax(vq, EF, r); print('left elbow: points', int((np.abs(vq - v).max(1) > 1e-7).sum()), 'most mm', round(float(np.linalg.norm(vq - v, axis=1).max()) * 1e3, 1))      # panel 3, W1
    r['v'] = vq.astype(r['v'].dtype); np.savez(Z / 'rig.npz', **r)
    for s in ('Body', 'Head'): f = Z / f'geo_{s}.npz'; q = dict(np.load(f)); q['v'] = vq; q['v_paint'] = v; q['v_tone'] = vt; q.setdefault('n0', q['n'].copy()); q['n'] = corners(q); q['n_paint'] = q['n'].copy(); ak = q['part'].astype(str) == 'Arms'; q['n'][ak] = elbow.light(q['n'][ak], q['f'][ak], vq, EF, r) if ak.any() else q['n'][ak]; os.chmod(f, 0o644); np.savez(f, **q); os.chmod(f, 0o444)
    k = dict(np.load(P / 'work/rig.npz')); k.update({x: r[x] for x in ('v', 'w', 'names', 'parent', 'pos', 'R')}); np.savez_compressed(P / 'work/rig.npz', **k)      # clips.py and the gates stand on the final shape
    print('written')
