"""shape.py <level 1|2|3> <changes.json|-> <out.npz>: the shape of a far level from the frozen rig: skin that no camera ever sees goes first, thin sheets (aprons, collar, head cloth) keep only their outer side where the level says so, then one
collapse (qem3.py) with the weights and least numbers of levels.json, and exact backs (`twin`) behind open sheets where one could look through. Out: v, f, lab (piece per face), w, n (corner normals), twin."""
import sys, json, re, ctypes, subprocess, time, collections
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem3; from motion import *
T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); D = json.loads((H / 'levels.json').read_text()); Z_ = np.load(P / 'work/frozen/rig.npz'); V, W, FC, FP, LIN = Z_['v'].astype(float), Z_['w'].astype(float), Z_['f'], Z_['fpart'].astype(str), Z_['lin'].astype(bool)
FP = np.array(FP, 'U20'); _h = W[:, [i for i, n in enumerate(NM) if 'Hand' in n or 'Finger' in n]].sum(1); FP[(FP == 'Arms') & (_h[FC].mean(1) > .5)] = 'Paw'      # fingers have their own least number
SKIN = ('Arms', 'Head', 'Paw')
CLP = dict(np.load(P / 'work/frozen/clips.npz')); CLIPS = ('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')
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
        o += [(k, int(n * q), 0, 0) for q in ((.3,) if k in ('Standing', 'Dead') else (.05, .3, .55, .8) if k != 'Attack' else (.1, .3, .42, .5, .6, .8))]
    return o + [('Standing', 20, 30, 0), ('Standing', 20, -30, 10), ('Attack', 24, 30, 0), ('Attack', 16, -30, 0)]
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
def strips(n, wide=.0028):
    """the whiskers as flat slivers seen from both sides: root, tip"""
    X, F, R_ = [], [], []
    for u in np.unique(FC[FP == n]).reshape(-1, 7):
        a_, m_, t_ = V[u[:3]].mean(0), V[u[3:6]].mean(0), V[u[6]]; d = unit_(t_ - a_); up = unit_(np.array([0, 0, 1.]) - d * d[2]) * wide / 2; k = len(X); X += [a_ - up, a_ + up, t_ + (m_ - (a_ + t_) / 2) * .5]; F += [[k, k + 1, k + 2], [k, k + 2, k + 1]]; R_ += [W[u[0]], W[u[0]], W[u[6]]]
    return np.array(X), np.array(F), np.array(R_)
def build(level, c, verbose=True):
    sk = np.array([n.startswith(SKIN) for n in FP]); LB = np.where(sk, 'Skin', FP).astype('U20'); s0 = seen0(); keep = np.array([not pick(c['drop'], n, False) for n in FP]) & (s0 > np.array([pick(c.get('unseen', {}), n, 0) for n in FP])); hand = [n for n in PARTS if pick(c.get('prism', {}), n, None) and (FP == n).any()]; keep &= ~np.isin(FP, hand); made = [strips(n, pick(c['prism'], n, None)) for n in hand]; keep &= ~(LIN & np.array([bool(pick(c.get('sheet', {}), n, False)) for n in FP])); F, FL, WP = FC[keep], LB[keep], FP[keep]; names = sorted(set(WP)); lab = np.array([names.index(n) for n in WP]); gk = np.array([sorted(set(FL)).index(n) for n in FL])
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
