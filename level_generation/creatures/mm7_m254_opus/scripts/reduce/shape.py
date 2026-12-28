"""shape.py <level 1|2|3> <changes.json|-> <out.npz>: the shape of a far level from the frozen rig: skin that no camera ever sees goes first, thin sheets (aprons, collar, head cloth) keep only their outer side where the level says so, then one
collapse (qem3.py) with the weights and least numbers of levels.json, and exact backs (`twin`) behind open sheets where one could look through. Out: v, f, lab (piece per face), w, n (corner normals), twin."""
import sys, json, re, ctypes, subprocess, time, collections
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem3; from motion import *
T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); D = json.loads((H / 'levels.json').read_text()); FP = np.array(PARTS)[part[FC[:, 0]]]
LIN = np.zeros(len(FC), bool)
for k_ in ('Body', 'Head'): q_ = np.load(P / f'work/frozen/geo_{k_}.npz'); LIN[q_['fid']] = q_['lin']
SKIN = ('Trunk', 'ShoulderCap', 'UpperArm', 'Elbow', 'Forearm', 'Arm', 'Pelvis', 'Thigh', 'Knee', 'Shin', 'Leg.')
CLP = dict(np.load(P / 'work/frozen/clips.npz')); CLIPS = ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')
def one_shoulder(step=.012):
    """arm and shoulder cap of LOD0 cross each other, and the arm has no skin under the cap; for the far levels they become one: the arm is cut round just below the cap and a new top is sewn to the cut, row by row, each point where a ray from outside first
    meets arm or cap (rays towards the bone's axis, above the joint towards the joint)"""
    global V, W, FC, FP, LIN, BASE
    from nb import Tree
    f, fp, v, w, src = FC, FP, V, W, np.arange(len(FC))
    for s in 'LR':
        cap = fp == 'ShoulderCap.' + s; cv = v[np.unique(f[cap])]; o = Bp[ix[f'B_{s}_UpperArm']]; a = unit_(Bp[ix[f'B_{s}_Forearm']] - o); low = ((cv - o) @ a).max() + .008; arm = np.isin(fp, ['UpperArm.' + s, 'Elbow.' + s, 'Forearm.' + s, 'Arm.' + s]); both = f[arm | cap]; tr = Tree(v, both); uu, first, inv = np.unique(np.round(v[f[arm]].reshape(-1, 3) * 2e4).astype(int), axis=0, return_index=True, return_inverse=True); fa = inv.reshape(-1, 3); rep = f[arm].ravel()[first]; X, Wx = list(v[rep]), list(w[rep]); d = (v[rep] - o) @ a - low; af, an, asrc = [], [], []; cut = {}; seg = []
        def at(p, q):
            k = (min(p, q), max(p, q))
            if k not in cut: t = d[p] / (d[p] - d[q]); cut[k] = len(X); X.append(X[p] + (X[q] - X[p]) * t); Wx.append(Wx[p] * (1 - t) + Wx[q] * t)
            return cut[k]
        for t, n, r in zip(fa, fp[arm], src[arm]):
            up = [d[x] < 0 for x in t]
            if all(up): continue
            if not any(up): q = [list(t)]
            else:
                k = up.index(True) if sum(up) == 1 else up.index(False); x, y, z = np.roll(t, -k); A, B_ = at(x, y), at(x, z); q = [[A, y, z], [A, z, B_]] if sum(up) == 1 else [[x, A, B_]]; seg.append((A, B_))
            af += q; an += [n] * len(q); asrc += [r] * len(q)
        e1 = unit_(np.cross(a, [0, 0, 1.])); e2 = np.cross(a, e1); ring = np.unique(np.array(seg)); q = np.array(X)[ring] - o - a * low; th = np.arctan2(q @ e2, q @ e1); k = np.argsort(th); ring, th = ring[k], th[k]; N = len(ring); links = {frozenset(x) for x in seg}; assert all(frozenset((ring[i], ring[(i + 1) % N])) in links for i in range(N)) and len(links) == N, 'the cut is not one loop round the axis'
        dr = np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2); rows = [(o + a * t, dr) for t in np.arange(low - step, .010, -step)] + [(o + a * .005, unit_(dr * np.cos(z) - a * np.sin(z))) for z in np.radians(np.arange(0, 86, 14))]; last = ring; R0 = None; jw = np.eye(W.shape[1])[ix[f'B_{s}_UpperArm']]; miss = 0
        def tri(q): af.extend(q); an.extend(['UpperArm.' + s] * len(q)); asrc.extend([src[cap][0]] * len(q))
        for c, dd in rows:
            t, i, uv = tr.rays(c + dd * .3, -dd, np.full(N, .3)); r = .3 - t; bad = (i < 0) | (r < .015); miss += int(bad.sum())
            if bad.any(): r[bad] = np.interp(th[bad], th[~bad], r[~bad], period=2 * np.pi) if (~bad).any() else R0[bad]
            R0 = r; now = np.arange(len(X), len(X) + N); X.extend(c + dd * r[:, None]); hw = np.where(bad[:, None], jw, np.einsum('nk,nkj->nj', np.c_[1 - uv.sum(1), uv], w[both[np.maximum(i, 0)]])); Wx.extend(hw); tri([[last[m], last[(m + 1) % N], now[(m + 1) % N]] for m in range(N)] + [[last[m], now[(m + 1) % N], now[m]] for m in range(N)]); last = now
        top = len(X); X.append(np.array(X)[last].mean(0)); Wx.append(jw); tri([[last[m], last[(m + 1) % N], top] for m in range(N)]); X = np.array(X); af = np.array(af); new = np.array([r == src[cap][0] for r in asrc]); m = X[af[new]].mean(1); no = np.cross(X[af[new][:, 1]] - X[af[new][:, 0]], X[af[new][:, 2]] - X[af[new][:, 0]]); out = m - (o + a * np.maximum((m - o) @ a, .005)[:, None])
        if (no * out).sum() < 0: af[new] = af[new][:, ::-1]
        keep = ~(arm | cap); f = np.r_[f[keep], af + len(v)]; fp = np.r_[fp[keep], an]; src = np.r_[src[keep], asrc]; v = np.r_[v, X]; w = np.r_[w, np.array(Wx)]; print('   one shoulder', s, 'sewn to', N, 'points, rows', len(rows), 'rays without skin', miss)
    BASE = src; V, W, FC, FP, LIN = v, w, f, fp, LIN[src]
def clean_end(limb, cuff, depths=(.016, .012, .009, .006, .004, .002, 0, -.002, -.004)):
    """forearm and shin end ragged somewhere inside their cuffs: cut round as deep as the skin is whole inside the cuff and closed with a fan, so that the collapse finds a clean rim"""
    global V, W, FC, FP, LIN, BASE
    for s in 'LR':
        names = [n + '.' + s for n in limb]; m = np.isin(FP, names); cu = V[np.unique(FC[FP == f'{cuff}.{s}'])]; c = cu.mean(0); a = np.linalg.svd(cu - c, full_matrices=False)[2][0]; lp = V[np.unique(FC[FP == limb[0] + '.' + s])].mean(0); a = a * np.sign((c - lp) @ a); _, first, inv = np.unique(np.round(V[FC[m]].reshape(-1, 3) * 2e4).astype(int), axis=0, return_index=True, return_inverse=True); fa = inv.reshape(-1, 3); rep = FC[m].ravel()[first]; X, Wx = list(V[rep]), list(W[rep]);
        for depth in depths:
            X, Wx = list(V[rep]), list(W[rep]); d = ((cu - c) @ a).min() + depth - (V[rep] - c) @ a; cut, seg, af, an, asrc = {}, [], [], [], []; lost = 0
            def at(p, q):
                k = (min(p, q), max(p, q))
                if k not in cut: t = d[p] / (d[p] - d[q]); cut[k] = len(X); X.append(X[p] + (X[q] - X[p]) * t); Wx.append(Wx[p] * (1 - t) + Wx[q] * t)
                return cut[k]
            for t, n, r in zip(fa, FP[m], BASE[m]):
                up = [d[x] < 0 for x in t]
                if all(up): lost += 1; continue
                if not any(up): q = [list(t)]
                else: k = up.index(True) if sum(up) == 1 else up.index(False); x, y, z = np.roll(t, -k); A, B_ = at(x, y), at(x, z); q = [[A, y, z], [A, z, B_]] if sum(up) == 1 else [[x, A, B_]]; seg.append((A, B_) if sum(up) == 1 else (B_, A))
                af += q; an += [n] * len(q); asrc += [r] * len(q)
            nx = dict(seg); r0 = seg[0][0]; loop = [r0]
            while nx.get(loop[-1], r0) != r0 and len(loop) <= len(seg): loop.append(nx[loop[-1]])
            ok = len(loop) == len(seg) and nx.get(loop[-1]) == r0
            if ok: break
        print('   clean end', names[0], 'faces off', lost, 'cut', len(seg), f'{depth * 1000:.0f} mm inside' if ok else 'NOT one loop')
        if not ok: continue
        top = len(X); X.append(np.array(X)[loop].mean(0)); Wx.append(np.array(Wx)[loop].mean(0)); af += [[x, y, top] for x, y in seg]; an += [names[0]] * len(seg); asrc += [asrc[0]] * len(seg); af = np.array(af); k = len(seg); q = np.array(X)[af[-k:]]
        if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]).sum(0) @ a) < 0: af[-k:] = af[-k:][:, ::-1]
        FC = np.r_[FC[~m], af + len(V)]; FP = np.r_[FP[~m], an]; BASE = np.r_[BASE[~m], asrc]; LIN = np.r_[LIN[~m], np.zeros(len(af), bool)]; V = np.r_[V, np.array(X)]; W = np.r_[W, np.array(Wx)]
V0, W0, FC0, FP0 = V, W, FC, FP; BASE = np.arange(len(FC)); one_shoulder(); clean_end(('Forearm', 'Elbow', 'UpperArm'), 'Bracer'); clean_end(('Shin', 'Knee', 'Thigh'), 'Anklet')
def cfg(level, f=None):
    c = json.loads(json.dumps(D[str(level)]))
    if f and f != '-':
        for k, v in json.loads(Path(f).read_text()).items(): c[k] = {**c[k], **v} if isinstance(v, dict) and k in c else v
    return c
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
        o += [(k, int(n * q), 0, 0) for q in ((.3,) if k in ('Standing', 'Dead') else (.05, .3, .55, .8) if k != 'Attack' else (.1, .3, .42, .5, .6, .8))]
    return o + [('Standing', 20, 30, 0), ('Standing', 20, -30, 10), ('Attack', 27, 30, 0), ('Attack', 27, -30, 0)]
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
    """pixels in which each face is the front one, over the poses, from 60 directions"""
    l = lib('seen'); F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32)
    for q in ps: x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); l.seen(ptr(x), ptr(F), len(F), ptr(D60), len(D60), ctypes.c_double(step), ptr(out))
    return out
def seen0():
    """LOD0 faces that some camera sees in some frame (kept on disk)"""
    f = P / 'work/reduce/seen0.npy'; r = P / 'work/frozen/clips.npz'
    if not f.exists() or f.stat().st_mtime < r.stat().st_mtime: np.save(f, seen(V, FC, W, poses(True)[1::4] + poses()[-4:], .003))
    return np.load(f)
def normals_(x, t, lab, twin, angle):
    n = np.zeros((len(t), 3, 3)); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); key = np.unique(np.c_[np.unique(x[t.ravel()].round(6), axis=0, return_inverse=True)[1].ravel(), np.unique(np.c_[lab, twin.astype(str)], axis=0, return_inverse=True)[1].ravel().repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    cs = np.cos(np.radians([pick(angle, l, 80) for l in lab]))
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] >= cs[i]]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return n
def body(f):
    """points of the largest connected piece (the crown without its brooch)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); t = k[f]; l = connected_components(coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (k.max() + 1,) * 2))[1]; return l[k] == np.bincount(l[t[:, 0]]).argmax()
def prism(n, K, caps=(1, 1), rot=0., grow=1.):
    """a cuff, the belt or the crown as a bar of K sides from its own outline at both ends (as wide as it is on the average, not at the corners); caps close its ends"""
    f = FC[FP == n]; q = V[np.unique(f)]; q = q[body(f)[np.unique(f)]]; c = q.mean(0); u = np.linalg.svd(q - c, full_matrices=False)[2]; a = u[2] if n in ('Crown', 'Belt') else u[0]; a = a * np.sign(a[2] if abs(a[2]) > .3 else a[1]); fw = unit_(np.array([0, -1., 0]) - a * -a[1]); sd = np.cross(a, fw); q = q[~((np.abs((q - c) @ sd) < .036) & ((q - c) @ fw > 0))] if n == 'Crown' else q; h = (q - c) @ a; lo, hi = h.min(), h.max(); X = []      # the brooch is paint on the far crown
    th = 2 * np.pi * (np.arange(K) + rot) / K; nn = np.c_[np.cos(th), np.sin(th)]; fine = np.linspace(0, 2 * np.pi, 120, endpoint=False); nf = np.c_[np.cos(fine), np.sin(fine)]
    for z, k in ((lo, h < lo + .3 * (hi - lo)), (hi, h > hi - .3 * (hi - lo))):
        p = np.c_[(q[k] - c) @ fw, (q[k] - c) @ sd]; r = (p @ nf.T).max(0); m = p.mean(0); hull = np.array([np.linalg.solve(nf[[i, (i + 1) % 120]], r[[i, (i + 1) % 120]]) for i in range(120)]); area = lambda y: abs(np.cross(np.c_[y, 0 * y[:, 0]], np.c_[np.roll(y, -1, 0), 0 * y[:, 0]])[:, 2].sum()) / 2; s_ = ((p - m) @ nn.T).max(0); poly = np.array([np.linalg.solve(nn[[i, (i + 1) % K]], s_[[i, (i + 1) % K]]) for i in range(K)]); poly *= np.sqrt(area(hull - m) / area(poly)) * grow; X.append(c + a * z + np.outer(poly[:, 0] + m[0], fw) + np.outer(poly[:, 1] + m[1], sd))
    X = np.concatenate(X); F = []
    for i in range(K): j = (i + 1) % K; F += [[i, j, K + j], [i, K + j, K + i]]
    side = len(F)
    if caps[0]: F += [[0, i + 1, i] for i in range(1, K - 1)]
    if caps[1]: F += [[K, K + i, K + i + 1] for i in range(1, K - 1)]
    F = np.array(F); m = X[F].mean(1) - c; no = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); k = (no * m).sum(1) < 0; F[k] = F[k][:, ::-1]; w = W[np.unique(f)].mean(0); return X, F, np.repeat((w / w.sum())[None], len(X), 0)
def build(level, c, verbose=True):
    sk = np.array([n.startswith(SKIN) for n in FP]); LB = np.where(sk, 'Skin', FP).astype('U20'); s0 = seen0(); keep = np.array([not pick(c['drop'], n, False) for n in FP]) & (s0 > np.array([pick(c.get('unseen', {}), n, 0) for n in FP])); hand = [n for n in PARTS if pick(c.get('prism', {}), n, None) and (FP == n).any()]; keep &= ~np.isin(FP, hand); made = [prism(n, *pick(c['prism'], n, None)) for n in hand]; keep &= ~(LIN & np.array([bool(pick(c.get('sheet', {}), n, False)) for n in FP])); F, FL, WP = FC[keep], LB[keep], FP[keep]; names = sorted(set(WP)); lab = np.array([names.index(n) for n in WP]); gk = np.array([sorted(set(FL)).index(n) for n in FL])
    corner = np.c_[np.repeat(gk, 3), (V[F.ravel()] * 2e4).round().astype(int)]; _, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab, FL, WP = f[ok], lab[ok], FL[ok], WP[ok]
    wt = np.array([pick(c['weight'], n, 1.) for n in names]) ** 2; least = np.array([pick(c['least'], n, 4) for n in names]); vw = np.ones(len(f)); m_ = V[vi][f].mean(1)
    for box, z in c.get('focus', []): vw[(m_ > np.array(box[0])).all(1) & (m_ < np.array(box[1])).all(1)] *= z ** 2
    M = qem3.Mesh(V[vi], f, lab, W[vi], mats(poses()), wt, least, vw=vw); n0 = M.n; target = c['target'] - (c.get('twin_max', 0) if c.get('twins') else 0) - sum(len(m[1]) for m in made); cost = M.run(target); x, t, lb, w = M.result(); lab_ = np.array(names)[lb].astype('U20')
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
    if c.get('prune'):
        o_ = seen(x, t, w, poses(True)[1::4], c['prune']); k = o_ > 0
        if verbose: print('   never seen', dict(collections.Counter(lab_[~k]).most_common(9)), int((~k).sum()), '| hardly', int((o_ < 40).sum()))
        t, lab_, twin = t[k], lab_[k], twin[k]; us, i_ = np.unique(t, return_inverse=True); x, w, t = x[us], w[us], i_.reshape(-1, 3)
    n = normals_(x, t, np.array(['Skin' if q.startswith(SKIN) else q for q in lab_]), twin, c.get('angle', {})); return dict(v=x, f=t, lab=lab_, w=w, n=n, twin=twin)
if __name__ == '__main__':
    lv = int(sys.argv[1]); c = cfg(lv, sys.argv[2]); r = build(lv, c); np.savez_compressed(sys.argv[3], **r); out, tot, rays, by = holes(r['v'], r['f'], r['w'], [q for q in poses() if q[0]]); cn = collections.Counter(); [cn.update({n + (' back' if z else ''): int(o)}) for n, z, o in zip(r['lab'], r['twin'], out)]; print('   looked through:', cn.most_common(9)); print(f"LOD{lv} {len(r['f'])} triangles, backs {int(r['twin'].sum())}, see-through {1e6 * tot / rays:.0f} ppm", by); print('  ', dict(collections.Counter(re.sub(r'\.[LR]$', '', n) for n in r['lab']).most_common())); print(f'   {time.time() - T0:.0f} s')
