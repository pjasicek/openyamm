"""shape.py <level 1|2|3> <config.json|-> <out.npz>: the shape of a far level from the frozen rig: pieces chosen, collapse (qem2.py), stiff pieces moved back onto the real surface (fit.py), backs added where one could look through.
Out: v, f, lab (piece names in `parts`), w (weights, at most 4), n (corner normals), src (the LOD0 pieces a face reads its paint from), twin."""
import sys, json, re, ctypes, subprocess, time
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem2, fit as FT; from solid import *      # V, FC, FN, W, ix, skin, P
U = .00955; T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
D = json.loads((H / 'levels.json').read_text())
def cfg(level, f=None):
    c = json.loads(json.dumps(D[str(level)]))
    if f and f != '-':
        for k, v in json.loads(Path(f).read_text()).items(): c[k] = {**c[k], **v} if isinstance(v, dict) else v
    return c
def pick(t, n, d):                                         # first pattern that fits the piece's name
    return next((v for k, v in t.items() if re.match(k, n)), d)
CLP = np.load(P / 'work/clips.npz')
def poses(fine=False):
    o = [(None, 0)]
    for k in ('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
        n = len(CLP[k + '|R']); o += [(k, i) for i in (range(n) if fine else sorted({int(n * q) for q in ((.3,) if k == 'Standing' else (.1, .35, .6, .85))}))]
    return o
def posed(X, Wt, ps):
    o = []
    for k, i in ps:
        if k is None: o.append(X); continue
        R, p = CLP[k + '|R'][i], CLP[k + '|p'][i]; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); o.append(np.einsum('vj,jab,vb->va', Wt, A, X, optimize=True) + Wt @ t)
    return np.array(o)
def lib(name):
    so = P / f'work/reduce/tmp/{name}.so'
    if not so.exists() or so.stat().st_mtime < (H / f'{name}.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / f'{name}.c'), '-o', str(so), '-lm'], check=True)
    return ctypes.CDLL(str(so))
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); DIRS = []
for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
    z, e = np.radians(az), np.radians(el); d_ = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); u_ = np.cross(d_, [0, 0, 1]); u_ /= np.linalg.norm(u_); DIRS.append(np.concatenate([d_, u_, np.cross(u_, d_)]))
DIRS = np.array(DIRS)
def holes(X, F, Wt, ps, step=.006, cover=.025):
    L_ = lib('holes'); L_.holes.restype = ctypes.c_long; out = np.zeros(len(F), np.int32); F = np.ascontiguousarray(F, np.int32); tot = rays = 0; by = {}
    for q in ps:
        x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); r = ctypes.c_long(); h = L_.holes(ptr(x), ptr(F), len(F), ptr(DIRS), len(DIRS), ctypes.c_double(step), ctypes.c_double(cover), ptr(out), ctypes.byref(r)); tot += h; rays += r.value; by[q[0]] = by.get(q[0], 0) + h
    return out, tot, rays, by
def seen(X, F, Wt, ps, step):
    """pixels in which each face is the front one, over the poses, from 62 directions"""
    L_ = lib('seen'); a = []
    for e in (-60, -35, -12, 5, 25, 50):
        for az in range(0, 360, 36): z, q = np.radians(az + e), np.radians(e); d_ = -np.array([np.sin(z) * np.cos(q), -np.cos(z) * np.cos(q), np.sin(q)]); u_ = unit_(np.cross(d_, [0, 0, 1])); a.append(np.concatenate([d_, u_, np.cross(u_, d_)]))
    for s_ in (1, -1): a.append(np.array([0, 0, -s_, 1, 0, 0, 0, s_, 0], float))
    a = np.ascontiguousarray(a); F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32)
    for q in ps: x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); L_.seen(ptr(x), ptr(F), len(F), ptr(a), len(a), ctypes.c_double(step), ptr(out))
    return out
def strip(names, n, back, sign):
    """teeth as one bent band: n + 1 places along the arch, from the real teeth's front; lower and upper edge"""
    f = FC[np.isin(FN, names)]; q = V[np.unique(f)]; cx = q[:, 0].mean(); x = np.linspace(q[:, 0].min(), q[:, 0].max(), n + 1); o = []
    for i, c in enumerate(x):
        w = (q[:, 0].max() - q[:, 0].min()) / n * .75; k = q[np.abs(q[:, 0] - c) < w]; y = k[:, 1].min(); o.append((c, y, k[:, 2].min(), k[:, 2].max()))
    o = np.array(o); lo = np.c_[o[:, 0], o[:, 1], o[:, 2]]; hi = np.c_[o[:, 0], o[:, 1], o[:, 3]]; edge = hi if sign < 0 else lo; bk = edge + [0, back, 0]; X = np.r_[lo, hi, bk]; m = n + 1; F = []
    for i in range(n):
        F += [[i, i + 1, m + i + 1], [i, m + i + 1, m + i]]; a, b = (m + i, m + i + 1) if sign < 0 else (i, i + 1); F += [[a, b, 2 * m + i + 1], [a, 2 * m + i + 1, 2 * m + i]] if sign < 0 else [[b, a, 2 * m + i], [b, 2 * m + i, 2 * m + i + 1]]
    return X, np.array(F)
def outward(X, F, c):
    """faces of a hand-built piece turned to look away from c (a point per face)"""
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); m = X[F].mean(1) - c; k = (n * m).sum(1) < 0; F = F.copy(); F[k] = F[k][:, ::-1]; return F
def ring(n, K, closed=False):
    """a rolled rim: K places along the real loop, three edges each; the side that lies on the plate is left out unless closed"""
    q = np.unique(FC[FN == n]); _, first = np.unique((V[q] * 2e4).round().astype(int), axis=0, return_index=True); X = V[q[np.sort(first)]]; m = 6 if len(X) == 144 else 5; Y = X.reshape(-1, m, 3); b = n.split('.')[1]; c = Y.mean(1); i = int(np.argmax(c[:, 2]) if b == 'arm' else np.argmin(c[:, 1])); Y = np.roll(Y, -i, 0); c = np.roll(c, -i, 0); N = len(c); mid = c.mean(0); ax = np.linalg.svd(c - mid, full_matrices=False)[2][2]
    if b == 'arm': ax = ax * np.sign(ax[0]) * (1 if n.endswith('L') else -1)
    else: ax = ax * np.sign(ax[2])
    at = np.arange(K) * N / K; i0 = np.floor(at).astype(int); w = at - i0; P_ = c[i0 % N] * (1 - w)[:, None] + c[(i0 + 1) % N] * w[:, None]; rad = P_ - mid; rad -= (rad @ ax)[:, None] * ax; ln = np.linalg.norm(rad, axis=1, keepdims=True); ur = rad / ln; P_ = P_ + rad * (.5 / np.cos(np.pi / K) - .5); XX = []; CC = []
    for k in range(K):
        pts = Y[i0[k] % N] - c[i0[k] % N]; a = ax if b in ('neck', 'arm', 'boot', 'cuff') else ur[k]; o = ur[k] if a is ax else ax; h = lambda d: (pts @ d).max(); XX += [P_[k] + a * h(a) + o * h(o) * .85, P_[k] - a * h(-a) + o * h(o) * .95, P_[k] + a * h(a) * .85 - o * h(-o)] if a is ax else [P_[k] + a * h(a) * 1.02, P_[k] - a * h(-a) * .75 + o * h(o) * 1.04, P_[k] - a * h(-a) * .75 - o * h(-o) * 1.04]; CC.append(np.mean(XX[-3:], 0))      # openings: a flat face to the opening and one outside; belts: a ridge outside
    F = []; ce = []
    for k in range(K):
        j = (k + 1) % K
        for u, v in ((0, 1), (0, 2)) + (((1, 2),) if closed else ()): F += [[3 * k + u, 3 * j + u, 3 * j + v], [3 * k + u, 3 * j + v, 3 * k + v]]; ce += [(CC[k] + CC[j]) / 2] * 2
    X_ = np.array(XX); return X_, outward(X_, np.array(F), np.array(ce))
def lid(K):
    """the dark inside of the helmet as one sheet across its rim, facing down: closes the bowl when it flies off in Death"""
    X, F = ring('Rim.helm', K); c = X.reshape(K, 3, 3).mean(1); m = c.mean(0); p = m + (c - m) * .97 + [0, 0, .003]; f = np.array([[0, i, i + 1] for i in range(1, K - 1)]); n = np.cross(p[f[0, 1]] - p[f[0, 0]], p[f[0, 2]] - p[f[0, 0]]); return p, f if n[2] < 0 else f[:, ::-1]
def tube(n, st, M, grow=1., caps=(1, 1)):
    """a long bone as a bar of M edges: its real cuts at the places st (0 to 1 along its length), as wide as they are"""
    T_ = V[FC[FN == n]]; q = V[np.unique(FC[FN == n])]; mid = q.mean(0); a = np.linalg.svd(q - mid, full_matrices=False)[2][0]; a = a * np.sign(a[2]) * -1; t = (q - mid) @ a; lo, hi = t.min(), t.max(); cut = []
    for s in st:
        z = lo + (hi - lo) * np.clip(s, .035, .965); d = (T_ - mid) @ a - z; p = []
        for i, j in ((0, 1), (1, 2), (2, 0)): k = d[:, i] * d[:, j] < 0; u = d[k, i] / (d[k, i] - d[k, j]); p.append(T_[k][:, i] + (T_[k][:, j] - T_[k][:, i]) * u[:, None])
        p = np.concatenate(p); cut.append((p - mid - np.outer((p - mid) @ a, a), lo + (hi - lo) * s))
    big = max(cut, key=lambda c: np.ptp(c[0], 0).max())[0]; u = np.linalg.svd(big - big.mean(0), full_matrices=False)[2][0]; v = np.cross(a, u); X_ = []; ce = []
    for p, z in cut:
        x, y = p @ u, p @ v; c = np.array([(x.min() + x.max()) / 2, (y.min() + y.max()) / 2]); f = {3: 1.27, 4: 1.12, 5: 1.06}[M] * grow
        for i in range(M): th = 2 * np.pi * i / M; dr = np.array([np.cos(th), np.sin(th)]); h = ((np.c_[x, y] - c) @ dr).max(); e = c + dr * h * f; X_.append(mid + u * e[0] + v * e[1] + a * z)
        ce.append(mid + u * c[0] + v * c[1] + a * z)
    F = []; cf = []; S_ = len(st)
    for k in range(S_ - 1):
        for i in range(M): j = (i + 1) % M; F += [[M * k + i, M * k + j, M * (k + 1) + j], [M * k + i, M * (k + 1) + j, M * (k + 1) + i]]; cf += [(ce[k] + ce[k + 1]) / 2] * 2
    for k, on in ((0, caps[0]), (S_ - 1, caps[1])):
        if on:
            for i in range(1, M - 1): F.append([M * k, M * k + i, M * k + i + 1]); cf.append(ce[1 if k == 0 else S_ - 2])
    X_ = np.array(X_); return X_, outward(X_, np.array(F), np.array(cf))
def cheeks():
    """the dark red sinews between jaw and skull as one sheet a side, seen from both sides; the corners move with skull or jaw as the real ones do"""
    q = np.unique(FC[FN == 'Sinew.jaw']); X, F, Wq = [], [], []
    for sd in (1, -1):
        k = q[V[q, 0] * sd > 0]; p = V[k]; y0, y1 = np.quantile(p[:, 1], [.03, .97]); z0, z1 = p[:, 2].min(), p[:, 2].max(); o = len(X)
        for off in (1, -1):
            for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1)): i = np.argmin((p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2); X.append(p[i] + [off * sd * .0006, 0, 0]); Wq.append(W[k[i]])
        f = np.array([[0, 1, 2], [0, 2, 3]]); x = np.array(X[o:]); f = f if np.cross(x[1] - x[0], x[2] - x[0])[0] * sd > 0 else f[:, ::-1]; F += [f + o, f[:, ::-1] + o + 4]
    q = np.unique(FC[np.isin(FN, ['Lining.mouth', 'Jaw', 'Skull'])]); q0 = V[q]; o = len(X)      # and the dark throat: one sheet across the mouth, seen from the front and from behind
    for off in (-1, 1):
        for a, z, j in ((-6.3, 151.5, 'B_Jaw'), (6.6, 151.5, 'B_Jaw'), (6.8, 164.5, 'B_Head'), (-6.6, 164.5, 'B_Head')): X.append(np.array([a, -5.6 + off * .06, z]) * U); Wq.append(np.eye(W.shape[1])[ix[j]])
    f = np.array([[0, 1, 2], [0, 2, 3]]); F += [f + o, f[:, ::-1] + o + 4]
    return np.array(X), np.concatenate(F), np.array(Wq)
def core(zs, M=6, grow=.95):
    """one closed body in place of the rib cage (piece name Bone.core): cuts of the real cage at the heights zs (px); bake.py paints on it what LOD0 shows there, ribs before the dark lining"""
    q = V[np.unique(FC[np.isin(FN, ['Bone.ribs.L', 'Bone.ribs.R', 'Bone.breast', 'Bone.spine'])])]; X, F, cf, ce = [], [], [], []
    for z in np.array(zs) * U:
        k = q[np.abs(q[:, 2] - np.clip(z, 116 * U, 144 * U)) < 4 * U][:, :2]; c = (k.min(0) + k.max(0)) / 2; k = c + (k - c) * [1.16, 1]; th = np.pi / M + 2 * np.pi * np.arange(M) / M + (np.pi / 2 if M % 4 == 2 else 0) - np.pi / M; ce.append([c[0], c[1], z])
        th = 2 * np.pi * np.arange(M) / M + np.pi / 2; n0 = np.c_[np.cos(th + np.pi / M), np.sin(th + np.pi / M)]; h = ((k - c) @ n0.T).max(0) * grow
        for i in range(M): p = np.linalg.solve(np.array([n0[i - 1], n0[i]]), np.array([h[i - 1], h[i]])); X.append([c[0] + p[0], c[1] + p[1], z])
    ce = np.array(ce)
    for k in range(len(zs) - 1):
        for i in range(M): j = (i + 1) % M; F += [[M * k + i, M * k + j, M * (k + 1) + j], [M * k + i, M * (k + 1) + j, M * (k + 1) + i]]; cf += [(ce[k] + ce[k + 1]) / 2] * 2
    o = M * (len(zs) - 1); F += [[o, o + i, o + i + 1] for i in range(1, M - 1)]; cf += [ce[-2]] * (M - 2); F += [[0, i, i + 1] for i in range(1, M - 1)]; cf += [ce[1]] * (M - 2); X = np.array(X); return X, outward(X, np.array(F), np.array(cf))
def inside(X, F, A, M, gap=.005):
    """the rib body drawn in, corner by corner, until all of it lies `gap` behind the breastplate A (triangles)"""
    X = X.copy(); n = len(X) // M; c = X.reshape(n, M, 3).mean(1); B = np.array([[a, b, 1 - a - b] for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1 - a, 7)]); e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]
    for _ in range(60):
        bad = np.zeros(len(X), bool)
        for f in F[:2 * M * (n - 1)]:
            p = B @ X[f]; z = p[:, 2]; o = np.c_[np.interp(z, c[:, 2], c[:, 0]), np.interp(z, c[:, 2], c[:, 1]), z]; d = p - o; r = np.linalg.norm(d, axis=1); d /= r[:, None]; h = np.cross(d[:, None], e2[None]); det = (h * e1).sum(2); det = np.where(np.abs(det) < 1e-15, 1e-15, det); s = o[:, None] - A[None, :, 0]; u = (s * h).sum(2) / det; q = np.cross(s, e1[None]); v = (d[:, None] * q).sum(2) / det; t = (q * e2).sum(2) / det; hit = np.where((u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (t > .02), t, 9).min(1); k = r > hit - gap
            if k.any(): w = B[k].max(0); bad[f[w > .3]] = True
        if not bad.any(): break
        X[bad, :2] = np.repeat(c, M, 0)[bad, :2] + (X[bad, :2] - np.repeat(c, M, 0)[bad, :2]) * .97
    return X
def slab(names):
    """several finger bones side by side as one flat bar: the four long edges from the box of all their points along the bones, open at the root"""
    q = V[np.unique(FC[np.isin(FN, names)])]; ends = []
    for n in names: k = V[np.unique(FC[FN == n])]; j = ix['B_' + n[-1] + '_' + n[7:-2]] if 'B_' + n[-1] + '_' + n[7:-2] in ix else None; ends.append((k, j))
    ax = np.mean([np.linalg.svd(k - k.mean(0), full_matrices=False)[2][0] * np.sign(np.linalg.svd(k - k.mean(0), full_matrices=False)[2][0] @ (k.mean(0) - V[np.unique(FC[FN == f'Hand.plate.{names[0][-1]}'])].mean(0))) for k, _ in ends], 0); ax /= np.linalg.norm(ax); c = np.array([k.mean(0) for k, _ in ends]); sd = c[-1] - c[0]; sd -= ax * (sd @ ax); sd /= np.linalg.norm(sd); up = np.cross(ax, sd); m = q.mean(0); a, b, d = (q - m) @ ax, (q - m) @ sd, (q - m) @ up; X = []
    for e in (a.min(), a.max()): X += [m + ax * e + sd * x + up * y for x, y in ((b.min() * .88, d.min() * .72), (b.max() * .88, d.min() * .72), (b.max() * .88, d.max() * .72), (b.min() * .88, d.max() * .72))]
    F = [];
    for i in range(4): j = (i + 1) % 4; F += [[i, j, 4 + j], [i, 4 + j, 4 + i]]
    F += [[4, 5, 6], [4, 6, 7]]; X = np.array(X); F = np.array(F); vol = np.einsum('ij,ij->', X[F[:, 0]] - m, np.cross(X[F[:, 1]] - m, X[F[:, 2]] - m)); return X, F if vol > 0 else F[:, ::-1]
def build(level, c, verbose=True):
    names = sorted(set(FN)); keep = [n for n in names if not pick(c['drop'], n, False) and not pick(c.get('ring', {}), n, False) and not pick(c.get('tube', {}), n, False)]; grp = {n: next((i for i, g in enumerate(c['weld']) if re.match(g, n) and True), None) for n in keep}
    side = lambda n: n[-2:] if n.endswith(('.L', '.R')) else ''
    gid = {n: (grp[n], side(n)) if grp[n] is not None else n for n in keep}; gk = {g: i for i, g in enumerate(dict.fromkeys(gid.values()))}
    fs = np.isin(FN, keep); F = FC[fs]; N = FN[fs]; lab = np.array([keep.index(n) for n in N]); gf = np.array([gk[gid[n]] for n in N])
    corner = np.c_[np.repeat(gf, 3), (V[F.ravel()] * 2e4).round().astype(int)]; u, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; X = V[vi]; Wt = W[vi]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab = f[ok], lab[ok]
    softp = np.zeros(len(X), bool); nj = {}
    for g in np.unique(gf): k = np.flatnonzero(corner[first][:, 0] == g); softp[k] = np.ptp(Wt[k], 0).max() > .02
    wt = np.array([pick(c['weight'], n, 1.) for n in keep]) ** 2; least = np.array([pick(c['least'], n, 4) for n in keep]); PS = posed(X, Wt, poses()); PS[:, ~softp] = X[~softp]
    M = qem2.Mesh(X, f, lab, Wt, softp, PS, wt, least, comp_least=c.get('comp', 6), loose=np.array([bool(pick(c.get('loose', {}), n, False)) for n in keep])); n0 = M.n; made = sum(len(ring(n, *a_)[1]) for p_, a_ in c.get('ring', {}).items() for n in names if re.match(p_, n)) + sum(len(tube(n, *a_)[1]) for p_, a_ in c.get('tube', {}).items() for n in names if re.match(p_, n)) + (52 if c.get('slab') else 0) + (12 * len(c['core']) - 4 if c.get('core') else 0) + (12 if c.get('cheeks') else 0) + max(c.get('lid', 0) - 2, 0) + sum(4 * a_[1] for a_ in c.get('teeth', [])) + (c.get('twin_max', 0) if c.get('twins') else 0); target = c['target'] - made; cost = M.run(target); x, t, lb, w, idx = M.result(); soft = M.soft[idx]
    if verbose: print(f'LOD{level} {n0} -> {len(t)} (wanted {target}) last cost {cost:.2e} {time.time() - T0:.0f} s')
    # back onto the real surface, stiff pieces only
    for p, n in enumerate(keep):
        k = lb == p
        if not k.any() or pick(c['nofit'], n, False): continue
        us = np.unique(t[k])
        if soft[us].any(): continue
        src = V[FC[FN == n]]; a, b, d0, d1 = FT.fit(x, t[k], src, n=3000, rounds=6, stiff=c.get('stiff', .06), cap=c.get('cap', .02)); from scipy.spatial import cKDTree
        d, i = cKDTree(a).query(x[us]); x[us] = b[i]
        if verbose and d1 > .0025: print(f'   fit {n} {d0 * 1000:.1f} -> {d1 * 1000:.1f} mm')
    for n in [n for n in keep if re.match(c.get('swell', '$'), n)]:      # soft pieces lose width in the collapse: out along the normals until the real surface lies half inside, half outside
        k = lb == keep.index(n); us = np.unique(t[k]); T_ = V[FC[FN == n]]; q = np.concatenate([(T_ * np.array(b)[None, :, None]).sum(1) for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6))]); ar = np.tile(np.linalg.norm(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]), axis=1), 4); z0 = V[np.unique(FC[FN == n]), 2].min(); y0 = x[us].copy()
        for _ in range(4):
            a = x[t[k]]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); un = unit_(fn); vn = np.zeros_like(x); [np.add.at(vn, t[k][:, i], fn) for i in range(3)]; B, d = FT.closest(q, *[np.repeat(a[None, :, i], len(q), 0) for i in range(3)]); j = d.argmin(1); r_ = np.arange(len(q)); g_ = q - (B[r_, j][..., None] * a[j]).sum(1); off = ((g_ * un[j]).sum(1) * ar).sum() / ar.sum(); x[us] += unit_(vn[us]) * np.clip(off * 1.4, -.004, .01); x[us, 2] = np.maximum(x[us, 2], z0)
        if verbose: print(f'   {n} wider by {np.linalg.norm(x[us] - y0, axis=1).mean() * 1000:.1f} mm')
    lab_ = [keep[i] for i in lb]
    if c.get('tuck'): k = np.unique(t[lb == keep.index('Skull')]); k = k[x[k, 2] > 167.5 * U]; m = np.array([0, -4 * U]); x[k, :2] = m + (x[k, :2] - m) * .86; x[k, 2] -= 1.5 * U      # the crown stays inside the helmet
    for names_, n_, back, sign in c.get('teeth', []): X_, F_ = strip(names_, n_, back, sign); j = ix[{'Teeth.up': 'B_Head', 'Teeth.low': 'B_Jaw'}[names_[0]]]; F_ = F_ + len(x); x = np.r_[x, X_]; w = np.r_[w, np.eye(W.shape[1])[np.full(len(X_), j)]]; t = np.r_[t, F_]; lab_ += [names_[0]] * len(F_)
    for pt_, a_ in c.get('ring', {}).items():
        for n in names:
            if re.match(pt_, n): X_, F_ = ring(n, a_[0], a_[1]); j = W[np.unique(FC[FN == n])].mean(0); t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, np.repeat(j[None], len(X_), 0)]; lab_ += [n] * len(F_)
    for pt_, a_ in c.get('tube', {}).items():
        for n in names:
            if re.match(pt_, n): X_, F_ = tube(n, *a_); q_ = np.unique(FC[FN == n]); j = W[q_[((X_[:, None] - V[q_][None]) ** 2).sum(2).argmin(1)]]; t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, j]; lab_ += [n] * len(F_)
    if c.get('lid'): X_, F_ = lid(c['lid']); j = W[np.unique(FC[FN == 'Rim.helm'])].mean(0); t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, np.repeat(j[None], len(X_), 0)]; lab_ += ['Lining.helm'] * len(F_)
    if c.get('cheeks'): X_, F_, j = cheeks(); t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, j]; lab_ += ['Sinew.jaw'] * (len(F_) - 4) + ['Lining.mouth'] * 4
    if c.get('core'): X_, F_ = core(c['core']); X_ = inside(X_, F_, x[t[np.array(lab_) == 'Cuirass.plate']], 6); j = W[np.unique(FC[FN == 'Bone.ribs.L'])].mean(0); t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, np.repeat(j[None], len(X_), 0)]; lab_ += ['Bone.core'] * len(F_)
    for sd_ in 'LR' if c.get('slab') else '':
        bx, ws = [], []
        for sg in ('', '1', '2'): nm = [f'Finger.{k}{sg}.{sd_}' for k in ('Index', 'Middle', 'Ring', 'Pinky')]; bx.append(slab(nm)[0]); ws.append(W[np.unique(FC[FN == nm[1]])].mean(0))
        X_ = np.concatenate([bx[0][:4], (bx[0][4:] + bx[1][:4]) / 2, (bx[1][4:] + bx[2][:4]) / 2, bx[2][4:]]); w_ = np.repeat(np.array([ws[0], (ws[0] + ws[1]) / 2, (ws[1] + ws[2]) / 2, ws[2]]), 4, 0); F_, cf = [], []      # one bar through the knuckles
        for k in range(3):
            for i in range(4): j = (i + 1) % 4; F_ += [[4 * k + i, 4 * k + j, 4 * k + 4 + j], [4 * k + i, 4 * k + 4 + j, 4 * k + 4 + i]]; cf += [X_[4 * k:4 * k + 8].mean(0)] * 2
        F_ += [[12, 13, 14], [12, 14, 15]]; cf += [X_[8:16].mean(0)] * 2; F_ = outward(X_, np.array(F_), np.array(cf)) + len(x); x = np.r_[x, X_]; w = np.r_[w, w_]; t = np.r_[t, F_]; lab_ += [f'Finger.Middle{("", "1", "2")[k]}.{sd_}' for k in range(3) for _ in range(8)] + [f'Finger.Middle2.{sd_}'] * 2
    lab_ = np.array(lab_); twin = np.zeros(len(t), bool)
    if c.get('twins'):                                     # backs of open pieces, only where one would look through
        can = np.array([bool(pick(c['twins'], n, False)) for n in lab_]); lim = c.get('twin_px', 30); add = np.zeros(len(t), bool); ps = [q for q in poses() if q[0]] 
        if c.get('rim_backs'): from scipy.spatial import cKDTree; q_ = V[np.unique(FC[np.isin(FN, ['Rim.arm.L', 'Rim.arm.R'])])]; k = np.flatnonzero(lab_ == 'Cuirass.plate'); s_ = np.array([[a, b, 1 - a - b] for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1 - a, 5)]); near = np.array([(cKDTree(q_).query(s_ @ x[t[i]])[0] < c['rim_backs'] * U).mean() for i in k]); add[k[(near > .12) & (x[t[k]].mean(1)[:, 1] > -2 * U)]] = True      # the inside wall behind the armholes, always
        for r in range(4):
            tt = np.r_[t, t[add][:, ::-1]]; out, tot, rays, by = holes(x, tt, w, ps); new = can & ~add & (out[:len(t)] > lim); 
            if verbose: print(f'   see-through {1e6 * tot / rays:.0f} ppm with {int(add.sum())} backs')
            if not new.any(): break
            left = c.get('twin_max', 999) - int(add.sum()); k = np.flatnonzero(new); k = k[np.argsort(-out[k])][:max(left if r else int(left * .8), 0)]
            if not len(k): break
            add[k] = True
        tw = t[add]; us, i_ = np.unique(tw, return_inverse=True); vn = np.zeros_like(x); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); [np.add.at(vn, t[:, i], fn) for i in range(3)]; i_ = i_.reshape(-1, 3) + len(x); x = np.r_[x, x[us] - unit_(vn[us]) * .001]; w = np.r_[w, w[us]]
        t = np.r_[t, i_[:, ::-1]]; lab_ = np.r_[lab_, lab_[add]]; twin = np.r_[twin, np.ones(int(add.sum()), bool)]
    if c.get('prune'):                                     # what no camera ever sees goes
        o_ = seen(x, t, w, poses(True)[1::3], c['prune']); k = o_ > 0; import collections; print('   never seen', dict(collections.Counter(lab_[~k]).most_common(14)), int((~k).sum()), '| hardly seen', int((o_ < 40).sum())) if verbose else None; t, lab_, twin = t[k], lab_[k], twin[k]; us, i_ = np.unique(t, return_inverse=True); x, w, t = x[us], w[us], i_.reshape(-1, 3)
    top = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, top, 1); q[q < .02] = 0; q /= q.sum(1, keepdims=True); w = np.zeros_like(w); np.put_along_axis(w, top, q, 1)
    # corner normals: smooth inside a piece up to the angle, area weighted
    n = np.zeros((len(t), 3, 3)); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); key = np.unique(np.c_[t.ravel(), np.unique(np.c_[lab_, twin.astype(str)], axis=0, return_inverse=True)[1].ravel().repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}; cs = np.array([np.cos(np.radians(170 if n_.startswith(('Rim', 'Bone')) and level > 1 else c.get('angle', 75))) for n_ in lab_])
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] > cs[i]]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return dict(v=x, f=t, lab=lab_, w=w, n=n, twin=twin)
if __name__ == '__main__':
    lv = int(sys.argv[1]); c = cfg(lv, sys.argv[2]); r = build(lv, c); np.savez_compressed(sys.argv[3], **{**r, 'lab': r['lab'].astype('U20')}); import collections
    out, tot, rays, by = holes(r['v'], r['f'], r['w'], [q for q in poses() if q[0]]); cn = collections.Counter(); [cn.update({n + (' back' if z else ''): int(o)}) for n, z, o in zip(r['lab'], r['twin'], out)]; print('   looked through:', cn.most_common(9)); print(f"LOD{lv} {len(r['f'])} triangles, backs {int(r['twin'].sum())}, see-through {1e6 * tot / rays:.0f} ppm", by); fam = collections.Counter(re.sub(r'\d|\.[LR]$', '', n) for n in r['lab']); print('  ', dict(fam.most_common())); print(f'   {time.time() - T0:.0f} s')
