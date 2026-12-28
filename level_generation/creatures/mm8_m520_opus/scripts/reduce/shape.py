"""shape.py <level 1|2|3> <out.npz>: the shape of a far level from work/panel (LOD0 as it is exported). LOD1 keeps every part; from LOD2 on the belt rope and the wrist wraps are bars built from their own outline (`prism`) and cords, straps and laces are paint (bake.py).
Everything else goes through one collapse over posed frames (qem3.py) with the weights and least numbers of levels.json; exact backs (`twin`) stand behind open cloth where one could look through. Out: v, f, lab (piece per face), w, n (corner normals), twin, tex (0 Body, 1 Head, 2 Trim)."""
import os, sys, json, re, ctypes, subprocess, time, collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem3; from scipy.spatial.transform import Rotation as Ro
P = H.parents[1]; T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); D = json.loads((H / 'levels.json').read_text()); SRC = P / 'work/panel'
g_ = np.load(SRC / 'rig.npz'); V, W, FC = g_['v'].astype(float), g_['w'].astype(float), g_['f'].astype(int); PARTS = [str(x) for x in g_['parts']]; NM = [str(x) for x in g_['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g_['parent'].astype(int); Bp, BR = g_['pos'], g_['R']; NJ = len(NM)
# faces of LOD0 that lie hidden under straps, rope, wraps and hair (mouth.py left them out): the far levels, which lose those parts, need them again
a_ = np.load(P / 'work/fixed/rig.npz'); m_ = np.ones(len(a_['f']), bool); m_[g_['src'][g_['src'] >= 0]] = 0; pa_ = np.array([str(x) for x in a_['parts']]); m_ &= np.isin(pa_[a_['part'][a_['f'][:, 0]]], ('Skin', 'Boot', 'BootCuff', 'Hair')); f_ = a_['f'][m_]; assert [str(x) for x in a_['names']] == NM[:len(a_['names'])]
N0 = len(FC); PV = np.r_[g_['part'], [PARTS.index(x) for x in pa_[a_['part']]]]; FC = np.r_[FC, f_ + len(V)]; V = np.r_[V, a_['v']]; W = np.r_[W, np.pad(a_['w'].astype(float), ((0, 0), (0, NJ - a_['w'].shape[1])))]; UNDER = np.arange(len(FC)) >= N0
PAIR = ('Whisker', 'Wrap', 'WrapCord', 'Boot', 'BootCuff', 'BootIn', 'Sole', 'Strap', 'Lace'); C0 = V[FC].mean(1); FN = np.array(PARTS, 'U20')[PV[FC[:, 0]]]; pr_ = np.isin(FN, PAIR); FN[pr_] = np.char.add(FN[pr_], np.where(C0[pr_, 0] > 0, '.L', '.R'))
TEX0 = np.zeros(len(FC), int)
for i_, k_ in enumerate(('Body', 'Head', 'Trim')): TEX0[np.load(SRC / f'geo_{k_}.npz')['fid']] = i_
TEX0[UNDER] = 9
SKINNY = ('Skin',)
def regions():
    c = C0; s = lambda *k: W[:, [i for i, n in enumerate(NM) if any(q in n for q in k)]].sum(1)[FC].mean(1); o = np.full(len(FC), 'Skin', 'U20'); hd = TEX0 == 1; o[hd] = 'SkinHead'; fr = hd & (c[:, 1] < -.11) & (np.abs(c[:, 0]) < .10) & (c[:, 2] > 1.47) & (c[:, 2] < 1.76); o[fr] = 'SkinFace'; o[hd & (np.abs(c[:, 0]) > .098) & (c[:, 2] > 1.56) & (c[:, 2] < 1.70)] = 'SkinEar'
    o[fr & (np.abs(c[:, 0]) < .058) & (c[:, 1] < -.165) & (c[:, 2] > 1.518) & (c[:, 2] < 1.564)] = 'SkinLip'; e = V[np.unique(FC[FN == 'Eye'])]; lo, hi = e.min(0) - .016, e.max(0) + .016; o[fr & (c[:, 0] > lo[0]) & (c[:, 0] < hi[0]) & (c[:, 2] > lo[2]) & (c[:, 2] < hi[2])] = 'SkinLid'
    for q in 'LR': o[s(f'_{q}_Hand', f'_{q}_Finger') > .5] = 'SkinHand.' + q; o[s(f'_{q}_Foot', f'_{q}_Toe') > .5] = 'SkinFoot.' + q
    o[UNDER] = 'SkinUnder'; return np.where(FN == 'Skin', o, FN)
FP = regions(); JAW = W[:, [ix['B_Jaw'], ix['B_LipD']]].sum(1) > W[:, ix['B_LipU']] + .02
CLP = dict(np.load(SRC / 'clips.npz')); CLIPS = ('Standing', 'Walking', 'Jog', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')
def pick(t, n, d): return next((v for k, v in t.items() if re.match(k, n)), d)
def below(j): return [j] + [k for i in range(NJ) if par[i] == j for k in below(i)]
def turned(R, p, yaw, pitch):                              # the look of the game: half of the turn in the neck, half in the head
    q = Ro.from_rotvec((Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'): j = sorted(set(below(ix[n]))); o = p[ix[n]].copy(); R[j] = q @ R[j]; p[j] = o + (p[j] - o) @ q.T
    return R, p
def poses(fine=False):
    o = [(None, 0, 0, 0)]
    for k in CLIPS:
        n = len(CLP[k + '|R'])
        if fine: o += [(k, i, 0, 0) for i in range(n)]; continue
        o += [(k, int(n * q), 0, 0) for q in ((.3,) if k in ('Standing', 'Dead') else (.12, .16, .3, .38, .45, .6, .8) if k == 'Attack' else (.12, .3, .5, .8) if k == 'Death' else (.05, .3, .55, .8) if k != 'Fidget' else (.3, .6))]
    return o + [('Standing', 20, 30, 0), ('Standing', 20, -30, 10)]
def mats(ps):
    o = []
    for k, i, y, q in ps:
        if k is None: o.append(np.concatenate([np.tile(np.eye(3), (NJ, 1, 1)), np.zeros((NJ, 3, 1))], 2)); continue
        R, p = CLP[k + '|R'][i], CLP[k + '|p'][i]
        if y or q: R, p = turned(R, p, np.radians(y), np.radians(q))
        A = R @ BR.transpose(0, 2, 1); o.append(np.concatenate([A, (p - np.einsum('jab,jb->ja', A, Bp))[..., None]], 2))
    return np.array(o)
def posed(X, Wt, ps): h = np.c_[X, np.ones(len(X))]; return np.array([np.einsum('vj,jab,vb->va', Wt, m, h, optimize=True) for m in mats(ps)])
def lib(name):
    so = P / f'work/reduce/tmp/{name}.so'
    if not so.exists() or so.stat().st_mtime < (H / f'{name}.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / f'{name}.c'), '-o', str(so), '-lm'], check=True)
    return ctypes.CDLL(str(so))
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def dirs(az, el, ends=((0, -60), (0, 60))):
    o = []
    for a, e in [(a, e) for e in el for a in az] + list(ends): z, e = np.radians(a), np.radians(e); d = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); u = unit_(np.cross(d, [0, 0, 1])); o.append(np.concatenate([d, u, np.cross(u, d)]))
    return np.ascontiguousarray(o)
D14 = dirs(range(0, 360, 60), (-25, 15)); D60 = np.concatenate([dirs(range(e, 360 + e, 36), (e,), ()) for e in (-60, -35, -12, 5, 25, 50)])
def holes(X, F, Wt, ps, step=.006, cover=.025):
    l = lib('holes'); l.holes.restype = ctypes.c_long; out = np.zeros(len(F), np.int32); F = np.ascontiguousarray(F, np.int32); tot = rays = 0; by = {}
    for q in ps: x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); r = ctypes.c_long(); h = l.holes(ptr(x), ptr(F), len(F), ptr(D14), len(D14), ctypes.c_double(step), ctypes.c_double(cover), ptr(out), ctypes.byref(r)); tot += h; rays += r.value; by[q[0]] = by.get(q[0], 0) + h
    return out, tot, rays, by
def seen(X, F, Wt, ps, step):
    l = lib('seen'); F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32)
    for q in ps: x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); l.seen(ptr(x), ptr(F), len(F), ptr(D60), len(D60), ctypes.c_double(step), ptr(out))
    return out
def seen0():
    """LOD0 faces that some camera sees in some frame (kept on disk)"""
    f = P / 'work/reduce/seen0.npy'; r = SRC / 'clips.npz'
    if not f.exists() or f.stat().st_mtime < r.stat().st_mtime: np.save(f, seen(V, FC[:N0], W, poses(True)[1::4] + poses()[-2:], .003))
    return np.r_[np.load(f), np.ones(UNDER.sum(), int)]
def normals_(x, t, piece, twin, angle):
    n = np.zeros((len(t), 3, 3)); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); key = np.unique(np.c_[np.unique(x[t.ravel()].round(6), axis=0, return_inverse=True)[1].ravel(), np.unique(np.c_[piece, twin.astype(str)], axis=0, return_inverse=True)[1].ravel().repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    cs = np.cos(np.radians([pick(angle, l, 85) for l in piece]))
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] >= cs[i]]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return n
def prism(n, K, rows=2, caps=(1, 1), rot=0., grow=1.):
    """the belt rope or a wrist wrap as a bar of K sides in `rows` rings from its own outline (as wide as it is on the average, not at the corners), weights of the nearest points of LOD0"""
    src = [n] + ([n.replace('Wrap', 'WrapCord')] if n.startswith('Wrap') else []); u_ = np.unique(FC[FN == n]); q = V[u_]; c = (q.min(0) + q.max(0)) / 2 if n in ('Rope', 'Hide') else q.mean(0); u = np.linalg.svd(q - q.mean(0), full_matrices=False)[2]; a = np.array([0, 0, 1.]) if n == 'Hide' else u[2] if n == 'Rope' else u[0]; a = a * np.sign(a[2]); fw = unit_(np.array([0, -1., 0]) - a * -a[1]); sd = np.cross(a, fw); h = (q - c) @ a; lo, hi = h.min(), h.max(); X = []
    th = 2 * np.pi * (np.arange(K) + rot) / K; nn = np.c_[np.cos(th), np.sin(th)]; fine = np.linspace(0, 2 * np.pi, 120, endpoint=False); nf = np.c_[np.cos(fine), np.sin(fine)]
    for e in np.linspace(0, 1, rows):
        z = lo + e * (hi - lo); k = np.abs(h - z) < max(.3, .6 / rows) * (hi - lo); p = np.c_[(q[k] - c) @ fw, (q[k] - c) @ sd]; r = (p @ nf.T).max(0); m = (p.max(0) + p.min(0)) / 2; hull = np.array([np.linalg.solve(nf[[i, (i + 1) % 120]], r[[i, (i + 1) % 120]]) for i in range(120)]); area = lambda y: abs(np.cross(np.c_[y, 0 * y[:, 0]], np.c_[np.roll(y, -1, 0), 0 * y[:, 0]])[:, 2].sum()) / 2; s_ = ((p - m) @ nn.T).max(0); poly = np.array([np.linalg.solve(nn[[i, (i + 1) % K]], s_[[i, (i + 1) % K]]) for i in range(K)]); poly *= np.sqrt(area(hull - m) / area(poly)) * grow; X.append(c + a * z + np.outer(poly[:, 0] + m[0], fw) + np.outer(poly[:, 1] + m[1], sd))
    X = np.concatenate(X); F = []
    for b in range(rows - 1): F += [t for i in range(K) for j in [(i + 1) % K] for t in ([b * K + i, b * K + j, (b + 1) * K + j], [b * K + i, (b + 1) * K + j, (b + 1) * K + i])]
    if caps[0]: F += [[0, i + 1, i] for i in range(1, K - 1)]
    if caps[1]: t = (rows - 1) * K; F += [[t, t + i, t + i + 1] for i in range(1, K - 1)]
    F = np.array(F); m = X[F].mean(1) - X.mean(0); no = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); k = (no * m).sum(1) < 0; F[k] = F[k][:, ::-1]; w = W[u_][cKDTree(q).query(X, k=12)[1]].mean(1); return X, F, w / w.sum(1, keepdims=True)
def build(level, c, verbose=True):
    s0 = seen0(); dr = np.array([bool(re.match(c.get('drop') or '-', n)) for n in FN]); hand = [n for n in sorted(set(FN)) if pick(c.get('prism', {}), n, None)]; made = [prism(n, *pick(c['prism'], n, None)[:2], grow=(pick(c['prism'], n, None) + [1.])[2]) for n in hand]; keep = ~dr & (~UNDER | bool(c.get('under'))) & ~np.isin(FN, hand) & ((s0 > 0) | (FN == 'Skin')); F, WP = FC[keep], FP[keep]; FL = np.where(np.char.startswith(WP, 'Skin'), 'Skin', WP); names = sorted(set(WP)); lab = np.array([names.index(n) for n in WP]); gk = np.array([sorted(set(FL)).index(n) for n in FL])
    lip = JAW[F].any(1).repeat(3) & JAW[F.ravel()] & (FL.repeat(3) == 'Skin') & bool(c.get('mouth', True))      # the lips stay two edges where the mouth opens
    corner = np.c_[np.repeat(gk, 3), (V[F.ravel()] * 2e4).round().astype(int), lip]; _, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab = f[ok], lab[ok]
    wt = np.array([pick(c['weight'], n, 1.) for n in names]) ** 2; least = np.array([pick(c['least'], n, 4) for n in names]); target = c['target'] - (c.get('twin_max', 0) if c.get('twins') else 0) - sum(len(m[1]) for m in made); vw = np.ones(len(f)); m_ = V[vi][f].mean(1)
    for box, z in c.get('focus', []): vw[(m_ > np.array(box[0])).all(1) & (m_ < np.array(box[1])).all(1)] *= z ** 2
    M = qem3.Mesh(V[vi], f, lab, W[vi], mats(poses()), wt, least, vw=vw); n0 = M.n; cost = M.run(target); x, t, lb, w = M.result(); lab_ = np.array(names)[lb].astype('U20')
    if verbose: print(f'LOD{level} {len(FC)} seen {n0} -> {len(t)} (wanted {target}) last cost {cost:.2e} {time.time() - T0:.0f} s')
    for n, (X_, F_, w_) in zip(hand, made): t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, w_]; lab_ = np.r_[lab_, np.full(len(F_), n, 'U20')]
    for pt, mm in c.get('shrink', {}).items():             # what lies under others a little in
        k = np.array([bool(re.match(pt, n)) for n in lab_]); us = np.unique(t[k]); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); vn = np.zeros_like(x); [np.add.at(vn, t[k][:, i], fn[k]) for i in range(3)]; x[us] -= unit_(vn[us]) * mm / 1000
    twin = np.zeros(len(t), bool)
    if c.get('twins'):
        can = np.array([bool(pick(c['twins'], n, False)) for n in lab_]); add = np.array([pick(c['twins'], n, 0) == 2 for n in lab_]); ps = [q for q in poses() if q[0]]
        for r in range(4):
            out, tot, rays, by = holes(x, np.r_[t, t[add][:, ::-1]], w, ps); new = can & ~add & (out[:len(t)] > c.get('twin_px', 30))
            if verbose: print(f'   see-through {1e6 * tot / rays:.0f} ppm with {int(add.sum())} backs')
            if not new.any(): break
            left = c['twin_max'] - int(add.sum()); k = np.flatnonzero(new); k = k[np.argsort(-out[k])][:max(left if r else int(left * .8), 0)]
            if not len(k): break
            add[k] = True
        us, i_ = np.unique(t[add], return_inverse=True); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); vn = np.zeros_like(x); [np.add.at(vn, t[:, i], fn) for i in range(3)]; i_ = i_.reshape(-1, 3) + len(x); x = np.r_[x, x[us] - unit_(vn[us]) * .0002]; w = np.r_[w, w[us]]; t = np.r_[t, i_[:, ::-1]]; lab_ = np.r_[lab_, lab_[add]]; twin = np.r_[twin, np.ones(int(add.sum()), bool)]
    pc = np.where(np.char.startswith(lab_, 'Skin'), 'Skin', lab_); n = normals_(x, t, pc, twin, c.get('angle', {})); tex = np.zeros(len(t), int)
    for q in np.unique(pc): a = pc == q; b = (FN == q) & ~UNDER; tex[a] = TEX0[np.flatnonzero(b)[cKDTree(C0[b]).query(x[t[a]].mean(1))[1]]]
    if hand: tex[np.char.startswith(pc, 'Wrap')] = 2          # the cords on the far wraps are paint and carry the tier colour
    return dict(v=x, f=t, lab=pc, reg=lab_, w=w, n=n, twin=twin, tex=tex)
if __name__ == '__main__':
    lv = int(sys.argv[1]); c_ = D[str(lv)]; c_['target'] = int(os.environ.get('TARGET', c_['target'])); r = build(lv, c_); np.savez_compressed(sys.argv[2], **r); out, tot, rays, by = holes(r['v'], r['f'], r['w'], [q for q in poses() if q[0]]); cn = collections.Counter(); [cn.update({n + (' back' if z else ''): int(o)}) for n, z, o in zip(r['lab'], r['twin'], out)]; print('   looked through:', cn.most_common(9)); k_ = np.argsort(-out)[:14]; print('   places', [(str(r['lab'][i]), r['v'][r['f'][i]].mean(0).round(2).tolist(), int(out[i])) for i in k_]); print(f"LOD{lv} {len(r['f'])} triangles, backs {int(r['twin'].sum())}, see-through {1e6 * tot / rays:.0f} ppm", by); print('  ', dict(collections.Counter(re.sub(r'\.[LR]$', '', n) for n in r['reg']).most_common())); print(f'   {time.time() - T0:.0f} s')
