"""shape.py <level 1|2|3> <changes.json|-> <out.npz>: the shape of a far level from the frozen rig: skin that no camera ever sees goes first, thin sheets (aprons, collar, head cloth) keep only their outer side where the level says so, then one
collapse (qem3.py) with the weights and least numbers of levels.json, and exact backs (`twin`) behind open sheets where one could look through. Out: v, f, lab (piece per face), w, n (corner normals), twin."""
import sys, json, re, ctypes, subprocess, time, collections
from pathlib import Path
import numpy as np
FAR = 'far_' if sys.argv[1:2] and sys.argv[1] in ('2', '3') else ''      # LOD2, LOD3 and the shadows start from the first net of the head (lids and skin in one piece), LOD1 from LOD0 itself: face_in.py
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem3; from scipy.spatial.transform import Rotation as Ro; from scipy.spatial import cKDTree
P = H.parents[1]; T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); D = json.loads((H / 'levels.json').read_text()); Z_ = np.load(P / f'work/frozen/{FAR}rig.npz'); V, W, FC = Z_['v'].astype(float), Z_['w'].astype(float), Z_['f'].astype(int); NM = [str(x) for x in Z_['names']]; ix = {n: i for i, n in enumerate(NM)}; par = Z_['parent'].astype(int); Bp, BR = Z_['pos'], Z_['R']; NJ = len(NM)
FP = np.full(len(FC), '', 'U20'); LIN = np.zeros(len(FC), bool)
for k_ in ('Body', 'Head'): q_ = np.load(P / f'work/frozen/{FAR}geo_{k_}.npz'); FP[q_['fid']] = [str(x)[:-2] if str(x).endswith('In') else str(x) for x in q_['lab']]; LIN[q_['fid']] = q_['inn']; FC[q_['fid']] = q_['f']      # winding as exported
PARTS = sorted(set(FP.tolist())); SKIN = ('Arm.', 'Hand', 'Leg', 'Foot', 'Torso', 'Head')
CLP = dict(np.load(P / 'work/frozen/clips.npz')); CLIPS = ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')
V0, W0, FC0, FP0 = V, W, FC, FP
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
        o += [(k, int(n * q), 0, 0) for q in ((.3,) if k in ('Standing', 'Dead') else (.05, .3, .55, .8) if k != 'Attack' else (.1, .22, .36, .45, .5, .58, .68, .82))]
    return o + [('Standing', 20, 25, 0), ('Standing', 20, -25, 10)]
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
    f = P / f'work/reduce/{FAR}seen0.npy'; r = P / f'work/frozen/{FAR}rig.npz'
    if not f.exists() or f.stat().st_mtime < r.stat().st_mtime: np.save(f, seen(V, FC, W, poses(True)[1::4] + poses()[-2:], .003))
    return np.load(f)
def normals_(x, t, lab, twin, angle):
    n = np.zeros((len(t), 3, 3)); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); key = np.unique(np.c_[np.unique(x[t.ravel()].round(6), axis=0, return_inverse=True)[1].ravel(), np.unique(np.c_[lab, twin.astype(str)], axis=0, return_inverse=True)[1].ravel().repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    cs = np.cos(np.radians([pick(angle, l, 80) for l in lab]))
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] >= cs[i]]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return n
def strips(n, seg):
    """the hair locks as flat ribbons seen from both sides, running to a point: seg pieces along each lock"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    f = FC[FP == n]; k, inv = np.unique(V[np.unique(f)].round(5), axis=0, return_inverse=True); g = np.zeros(len(V), int); g[np.unique(f)] = inv.ravel(); f = g[f]; lb = connected_components(coo_matrix((np.ones(3 * len(f)), (f[:, [0, 1, 2]].ravel(), f[:, [1, 2, 0]].ravel())), (len(k),) * 2), False)[1]; tr = cKDTree(V[np.unique(FC[FP == n])]); own = np.unique(FC[FP == n]); X, F, R_ = [], [], []; hc = np.r_[V[np.unique(FC[FP == 'Head'])][:, :2].mean(0), 1.88]
    for q in range(lb.max() + 1):
        v = k[lb == q]; z1, z0 = v[:, 2].max(), v[:, 2].min(); t = (z1 - v[:, 2]) / (z1 - z0); c = [np.poly1d(np.polyfit(t, v[:, a], 3)) for a in (0, 1)]; C_ = lambda u: np.array([c[0](u), c[1](u), z1 - u * (z1 - z0)]); o = len(X)
        for i in range(seg + 1):
            u = i / seg; p = C_(u); d = unit_(C_(min(u + .1, 1.)) - C_(max(u - .1, 0.))); nr = unit_(p - hc); wd = unit_(np.cross(d, nr)); m = np.abs(t - u) < .6 / seg + .05; hw = np.percentile(np.abs((v[m] - np.array([C_(x) for x in t[m]])) @ wd), 80) if m.any() else .003; p = p + unit_(np.cross(wd, d)) * np.sign(np.cross(wd, d) @ nr) * (.0025 if seg < 4 and u < .5 else (0, .0045, .0045, .003, 0)[min(i, 4)] if seg > 3 else 0)
            for y in ((p,) if i == seg else (p - wd * hw, p + wd * hw)): X.append(y); w_, j_ = tr.query(y, 3); w_ = 1 / (w_ + 1e-4); R_.append((W[own[j_]] * (w_ / w_.sum())[:, None]).sum(0))
        for i in range(seg): a = o + 2 * i; T_ = [[a, a + 1, a + 2]] if i == seg - 1 else [[a, a + 1, a + 3], [a, a + 3, a + 2]]; F += [y for x in T_ for y in (x, x[::-1])]
    R_ = np.array(R_); top = np.argsort(-R_, 1)[:, 4:]; np.put_along_axis(R_, top, 0, 1); return np.array(X), np.array(F), R_ / R_.sum(1, keepdims=True)
def lidgrid(n):
    """an eyelid (6 rings of 20 points, inner to outer, face_trial/shape.py) with every second point on rings 0, 2, 3 and 5: the almond stays"""
    f = FC[FP == n]; u = np.unique(f); assert len(u) == 120; u = u.reshape(6, 20)[[0, 2, 3, 5]][:, ::2].ravel(); K = 10; F = np.array([t for i in (0, 1, 2) for k in range(K) for a, b, c_, d in [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k)] for t in ((a, b, c_), (a, c_, d))]); X = V[u]
    if np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])[:, 1].sum() > 0: F = F[:, ::-1]
    return X, F, W[u]
def build(level, c, verbose=True):
    sk = np.array([n.startswith(SKIN) for n in FP]); LB = np.where(sk, 'Skin', FP).astype('U20'); s0 = seen0(); keep = np.array([not pick(c['drop'], n, False) for n in FP]) & (s0 > np.array([pick(c.get('unseen', {}), n, 0) for n in FP])); hand = [n for n in PARTS if pick(c.get('prism', {}), n, None) and (FP == n).any()]; keep &= ~np.isin(FP, hand); made = [lidgrid(n) if n.startswith('Lid') else strips(n, int(pick(c['prism'], n, 2))) for n in hand]; keep &= ~(LIN & np.array([bool(pick(c.get('sheet', {}), n, False)) for n in FP])); F, FL, WP = FC[keep], LB[keep], FP[keep]; names = sorted(set(WP)); lab = np.array([names.index(n) for n in WP]); gk = np.array([sorted(set(FL)).index(n) for n in FL])
    corner = np.c_[np.repeat(gk, 3), (V[F.ravel()] * 2e4).round().astype(int)]; _, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab, FL, WP = f[ok], lab[ok], FL[ok], WP[ok]
    wt = np.array([pick(c['weight'], n, 1.) for n in names]) ** 2; least = np.array([pick(c['least'], n, 4) for n in names]); vw = np.ones(len(f)); m_ = V[vi][f].mean(1)
    for box, z in c.get('focus', []): vw[(m_ > np.array(box[0])).all(1) & (m_ < np.array(box[1])).all(1)] *= z ** 2
    M = qem3.Mesh(V[vi], f, lab, W[vi], mats(poses()), wt, least, vw=vw, pinch=[i for i, n in enumerate(names) if pick(c.get('pinch', {}), n, False)]); n0 = M.n; target = c['target'] - (c.get('twin_max', 0) if c.get('twins') else 0) - sum(len(m[1]) for m in made); cost = M.run(target); x, t, lb, w = M.result(); lab_ = np.array(names)[lb].astype('U20')
    if verbose: print(f'LOD{level} {len(FC)} seen {n0} -> {len(t)} (wanted {target}) last cost {cost:.2e} {time.time() - T0:.0f} s')
    for n, (X_, F_, w_) in zip(hand, made): t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, w_]; lab_ = np.r_[lab_, np.full(len(F_), n, 'U20')]
    for pt, mm in c.get('shrink', {}).items():             # what lies under others a little in
        k = np.array([bool(re.match(pt, n)) for n in lab_]); bx = c.get('shrink_box'); k &= np.ones(len(t), bool) if not bx else ((x[t].mean(1) > np.array(bx[0])) & (x[t].mean(1) < np.array(bx[1]))).all(1); us = np.unique(t[k]); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); vn = np.zeros_like(x); [np.add.at(vn, t[k][:, i], fn[k]) for i in range(3)]; x[us] -= unit_(vn[us]) * mm / 1000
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
