"""shape.py <level 1|2|3> <out.npz>: the shape of a far level from the frozen rig. Horns, tusks, spikes and claws are built again as clean cones from the rings of LOD0 (same axis, same base, exact tip); everything else goes through one
collapse over posed frames (qem3.py) with the weights and least numbers of levels.json. The skin stays closed under the cones; pieces' faces that no camera ever sees go first. Out: v, f, lab (piece or skin region per face), w, n (corner normals), twin (none), head (face belongs to the head texture)."""
import os, sys, json, re, ctypes, subprocess, time, collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import qem3; from scipy.spatial.transform import Rotation as Ro
P = H.parents[1]; T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); D = json.loads((H / 'levels.json').read_text())
g_ = np.load(P / 'work/frozen/rig.npz'); V, W, FC = g_['v'].astype(float), g_['w'].astype(float), g_['f'].astype(int); PARTS = [str(x) for x in g_['parts']]; NM = [str(x) for x in g_['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g_['parent'].astype(int); Bp, BR = g_['pos'], g_['R']; NJ = len(NM); FN = np.array(PARTS)[g_['part'][FC[:, 0]]]
HEAD0 = np.zeros(len(FC), bool); HEAD0[np.load(P / 'work/frozen/geo_Head.npz')['fid']] = True
CONE = re.compile('SideHorn|CrownHorn|BrowHorn|Tusk|Spine|ShoulderSpike|ElbowSpike|ToeClaw|Claw|HeelSpur')
def regions():
    c = V[FC].mean(1); s = lambda *k: W[:, [i for i, n in enumerate(NM) if any(q in n for q in k)]].sum(1)[FC].mean(1); o = np.full(len(FC), 'Skin', 'U20'); hd = HEAD0 & (c[:, 2] > 1.38); o[hd] = 'SkinHead'; o[hd & (c[:, 1] < -.07) & (np.abs(c[:, 0]) < .085)] = 'SkinFace'; o[(FN == 'Skin') & (np.abs(c[:, 0]) > .096) & (c[:, 2] > 1.5)] = 'SkinEar'
    fr = hd & (c[:, 1] < -.085); inn = np.zeros(len(FC), bool); q_ = np.load(P / 'work/frozen/geo_Head.npz'); inn[q_['fid']] = q_['inn'] > 0; o[fr & (np.abs(c[:, 0]) < .056) & (c[:, 2] > 1.436) & (c[:, 2] < 1.490)] = 'SkinLip'; o[fr & (np.abs(c[:, 0]) > .012) & (np.abs(c[:, 0]) < .066) & (c[:, 2] > 1.552) & (c[:, 2] < 1.584)] = 'SkinLid'; o[inn & (FN == 'Skin')] = 'SkinInner'
    for q in 'LR': o[s(f'_{q}_Hand', f'_{q}_Finger') > .5] = 'SkinHand.' + q; o[s(f'_{q}_Foot', f'_{q}_Toe') > .5] = 'SkinFoot.' + q
    o[s('Tail') > .5] = 'SkinTail'; return np.where(FN == 'Skin', o, FN)
FP = regions()
CLP = dict(np.load(P / 'work/frozen/clips.npz')); CLIPS = ('Standing', 'Walking', 'Walk2', 'Running', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death', 'Dead')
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
        o += [(k, int(n * q), 0, 0) for q in ((.3,) if k in ('Standing', 'Dead') else (.1, .35, .5, .62, .8) if k in ('Attack', 'Cast') else (.12, .3, .5, .8) if k == 'Death' else (.05, .3, .55, .8))]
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
    f = P / 'work/reduce/seen0.npy'; r = P / 'work/frozen/clips.npz'
    if not f.exists() or f.stat().st_mtime < r.stat().st_mtime: np.save(f, seen(V, FC, W, poses(True)[1::4] + poses()[-2:], .003))
    return np.load(f)
def rings(n):
    """the rows of a cone of LOD0 from its open base to its tip: list of (points, weights)"""
    f = FC[FN == n]; _, first, inv = np.unique(np.round(V[f].reshape(-1, 3) * 1e5).astype(int), axis=0, return_index=True, return_inverse=True); t = inv.reshape(-1, 3); x = V[f].reshape(-1, 3)[first]; w = W[f].reshape(-1, NJ)[first]
    e = np.sort(np.r_[t[:, :2], t[:, 1:], t[:, [2, 0]]], 1); u, c = np.unique(e, axis=0, return_counts=True); lv = np.full(len(x), -1); lv[np.unique(u[c == 1])] = 0; k = 0
    while (lv < 0).any():
        a = lv == k; nx = [q for i, j in u for q, z in ((i, j), (j, i)) if lv[q] < 0 and a[z]]
        if not nx: break
        k += 1; lv[nx] = k
    return [(x[lv == i], w[lv == i].mean(0)) for i in range(k + 1)]
def cone(n, K, rows, sink):
    """K sides, rows at these shares of the length, the tip exactly LOD0's; as thick as LOD0 on the average; the base goes `sink` deeper into the skin"""
    R = rings(n); m = np.array([x.mean(0) for x, _ in R]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]; s /= s[-1]; X, Wt = [], []; ref = None
    tip = R[-1][0].mean(0)
    for q in rows:
        i = min(int(np.searchsorted(s, q, 'right')) - 1, len(s) - 2); h = (q - s[i]) / (s[i + 1] - s[i]); ax = unit_(m[min(i + 1, len(m) - 1)] - m[max(i - (h < .5 and i > 0), 0)]); c = m[i] * (1 - h) + m[i + 1] * h
        if ref is None: ref = R[0][0][np.argmax(((R[0][0] - m[0]) ** 2).sum(1))] - m[0]
        e1 = unit_(ref - ax * (ref @ ax)); e2 = np.cross(ax, e1); ref = e1; th = 2 * np.pi * np.arange(K) / K; d = np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2); r = np.zeros(K)
        for z, a_ in ((i, 1 - h), (i + 1, h)):
            if len(R[z][0]) < 3: continue
            y = R[z][0] - m[z]; r += a_ * np.sqrt(np.maximum(np.einsum('kn,kn->k', d @ y.T, d @ y.T) * 2 / len(y), 0))                        # half width in this direction (exact for an ellipse)
        r *= np.sqrt(np.pi / (K / 2 * np.sin(2 * np.pi / K))) * (.88 if K == 3 else .98); X.append(c + d * r[:, None] - (ax * sink if q == 0 else 0)); w = R[i][1] * (1 - h) + R[i + 1][1] * h; Wt += [w] * K
    X = np.r_[np.concatenate(X), tip[None]]; Wt = np.array(Wt + [R[-1][1]]); F = []
    for a in range(len(rows) - 1):
        for i in range(K): j = (i + 1) % K; F += [[a * K + i, a * K + j, (a + 1) * K + j], [a * K + i, (a + 1) * K + j, (a + 1) * K + i]]
    a = (len(rows) - 1) * K; F += [[a + i, a + (i + 1) % K, len(X) - 1] for i in range(K)]; cap = [[0, i + 1, i] for i in range(1, K - 1)] if K < 5 and n.startswith(('Claw', 'ToeClaw', 'HeelSpur', 'ElbowSpike')) else []; F = np.array(F); mid = X[F].mean(1); no = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); ctr = m[cKDTree(m).query(mid)[1]]
    if (no * (mid - ctr)).sum() < 0: F = F[:, ::-1]
    if cap:                                               # a coarse finger does not cover the open base any more
        cap = np.array(cap); q = X[cap]; F = np.r_[F, cap if (np.cross(q[0, 1] - q[0, 0], q[0, 2] - q[0, 0]) @ (tip - m[0])) < 0 else cap[:, ::-1]]
    return X, F, Wt / Wt.sum(1, keepdims=True)
def normals_(x, t, piece, angle):
    n = np.zeros((len(t), 3, 3)); fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); key = np.unique(np.c_[np.unique(x[t.ravel()].round(6), axis=0, return_inverse=True)[1].ravel(), np.unique(piece, return_inverse=True)[1].repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    cs = np.cos(np.radians([pick(angle, l, 89) for l in piece]))
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] >= cs[i]]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return n
def build(level, c, verbose=True):
    s0 = seen0(); cn = np.array([bool(CONE.match(n)) for n in FN]); dr = np.array([bool(re.match(c.get('drop', '-'), n)) for n in FN]); kp = np.array([bool(re.match(c.get('keep', '-'), n)) for n in FN]); made = [(n, *cone(n, *pick(c['cones'], n, None), c['sink'])) for n in PARTS if CONE.match(n) and not re.match(c.get('drop', '-'), n)]
    for n in PARTS:
        if re.match(c.get('keep', '-'), n): f = FC[FN == n]; u, i = np.unique(f, return_inverse=True); made.append((n, V[u], i.reshape(-1, 3), W[u]))
    keep = ~cn & ~dr & ~kp & ((s0 > 0) | (FN == 'Skin')); F, WP = FC[keep], FP[keep]; FL = np.where(np.char.startswith(WP, 'Skin'), 'Skin', WP); names = sorted(set(WP)); lab = np.array([names.index(n) for n in WP]); gk = np.array([sorted(set(FL)).index(n) for n in FL])
    corner = np.c_[np.repeat(gk, 3), (V[F.ravel()] * 2e4).round().astype(int)]; _, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab = f[ok], lab[ok]
    wt = np.array([pick(c['weight'], n, 1.) for n in names]) ** 2; least = np.array([pick(c['least'], n, 4) for n in names]); target = c['target'] - sum(len(m[2]) for m in made); M = qem3.Mesh(V[vi], f, lab, W[vi], mats(poses()), wt, least); n0 = M.n; cost = M.run(target); x, t, lb, w = M.result(); lab_ = np.array(names)[lb].astype('U20')
    if verbose: print(f'LOD{level} {len(FC)} seen {n0} -> {len(t)} (wanted {target}, cones {sum(len(m[2]) for m in made)}) last cost {cost:.2e} {time.time() - T0:.0f} s')
    for n, X_, F_, w_ in made: t = np.r_[t, F_ + len(x)]; x = np.r_[x, X_]; w = np.r_[w, w_]; lab_ = np.r_[lab_, np.full(len(F_), n, 'U20')]
    pc = np.where(np.char.startswith(lab_, 'Skin'), 'Skin', lab_); n = normals_(x, t, pc, c.get('angle', {}))
    hd = np.zeros(len(t), bool); C0 = V[FC].mean(1)
    for q in np.unique(pc): a = pc == q; b = FN == q; hd[a] = HEAD0[np.flatnonzero(b)[cKDTree(C0[b]).query(x[t[a]].mean(1))[1]]]
    return dict(v=x, f=t, lab=pc, w=w, n=n, twin=np.zeros(len(t), bool), head=hd)
if __name__ == '__main__':
    lv = int(sys.argv[1]); c_ = D[str(lv)]; c_['target'] = int(os.environ.get('TARGET', c_['target'])); r = build(lv, c_); np.savez_compressed(sys.argv[2], **r); out, tot, rays, by = holes(r['v'], r['f'], r['w'], [q for q in poses() if q[0]]); cn = collections.Counter(); [cn.update({n: int(o)}) for n, o in zip(r['lab'], out)]; print('   looked through:', cn.most_common(9)); print(f"LOD{lv} {len(r['f'])} triangles, see-through {1e6 * tot / rays:.0f} ppm", by); print('  ', dict(collections.Counter(re.sub(r'\.[LR]$', '', n) for n in r['lab']).most_common())); print(f'   {time.time() - T0:.0f} s')
