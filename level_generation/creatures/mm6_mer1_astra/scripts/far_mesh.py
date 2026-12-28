"""Far levels and shadow meshes from the near model of work/mesh.json. far_mesh.py [lod1 lod2 lod3 shadow0..3 club1..3] -> work/lod/<level>.npz (m, triangles, weights, normals, part per triangle).
Every part is collapsed by itself onto old corners (far_qem.c), the error measured over poses of all clips, so the weights are those of the near model; then the visible levels are fitted to its surface."""
import sys, ctypes, subprocess
PLAN = sys.argv[1:]; sys.argv = sys.argv[:1]
from motion import *
import fast
from collections import Counter
from scipy.sparse import coo_matrix, vstack as sv
from scipy.sparse.linalg import lsqr
S_ = Path(__file__).parent; RD = P / 'work/reduce'; LD = P / 'work/lod'; SO = RD / 'far_qem.so'
if not SO.exists() or SO.stat().st_mtime < (S_ / 'far_qem.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', str(SO), str(S_ / 'far_qem.c'), '-lm'], check=True)
QEM = ctypes.CDLL(str(SO)); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); BP = np.array(list(pos.values())); nM = np.load(P / 'work/tmp/new_M.npz')
parts_ = json.loads((P / 'work/mesh.json').read_text())[1]; WF = np.zeros((len(V), len(names))); np.add.at(WF, (np.repeat(np.arange(len(V)), J.shape[1]), J.ravel()), W.ravel())
MATS = {k: np.array(m) for k, v, f, m, *_ in parts_}
KEYS = [nM[c][i] for c, ii in (('Standing', [0]), ('Walk2', [0, 8, 16, 24]), ('Jog', [0, 5, 10, 15]), ('Attack', [8, 13, 16, 17, 19, 22, 28]), ('Hit', [4, 8]), ('Fidget', [30, 44]), ('Death', [7, 12, 18, 24, 29, 33]), ('Dead', [0])) for i in ii]
def poses(w, q): return np.stack([q] + [np.einsum('vj,jab,vjb->va', w, m[:, :3, :3], q[:, None] - BP[None]) + w @ m[:, :3, 3] for m in KEYS])
def collapse(q, f, w, goal, imp=None, lock=None):
    X = np.ascontiguousarray(poses(w, q) if w is not None else q[None], 'f8'); f = f.astype('i4').copy(order='C'); pw = np.r_[8., np.ones(len(X) - 1)]; fw = np.ascontiguousarray(np.ones(len(f)) if imp is None else imp, 'f8'); lk = np.zeros(len(q), 'u1') if lock is None else lock.astype('u1'); out = np.ones(len(f), 'u1'); err = ctypes.c_double()
    QEM.qem(len(q), len(f), len(X), ptr(X), ptr(f), ptr(fw), ptr(lk), ptr(pw), int(goal), ctypes.byref(err), ptr(out)); return f[out > 0], out > 0, err.value
def fit(f, q, NV, NF, cap, hold, rounds=3):                # least squares: the coarse surface lies on the near one, no corner moves more than cap
    u, fi = np.unique(f, return_inverse=True); f = fi.reshape(-1, 3); q = q[u].copy(); q0 = q.copy(); h_ = hold[u]; rng = np.random.default_rng(1); S = NV[NF]; a = np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]); ar = np.linalg.norm(a, axis=1); n = min(40000, max(3000, len(f) * 40)); pk = rng.choice(len(S), n, p=ar / ar.sum()); X = np.einsum('ij,ijk->ik', rng.dirichlet((1, 1, 1), n), S[pk]); XN = a[pk] / ar[pk, None]
    for _ in range(rounds):
        d, h = fast.nearest(X * .001, q * .001, f, .05); ok = h >= 0; t = q[f[h]]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; ok &= (fn * XN).sum(1) > .3; r = ((X - t[:, 0]) * fn).sum(1); ok &= abs(r) < 25; k = np.flatnonzero(ok)
        if len(k) < 10: break
        tt, nn = t[k], fn[k]; pr = X[k] - r[k, None] * nn; A_, B_, C_ = tt.transpose(1, 0, 2); A2 = np.einsum('ij,ij->i', np.cross(B_ - A_, C_ - A_), nn); x_ = np.einsum('ij,ij->i', np.cross(C_ - B_, pr - B_), nn) / A2; y_ = np.einsum('ij,ij->i', np.cross(A_ - C_, pr - C_), nn) / A2; bc = np.clip(np.c_[x_, y_, 1 - x_ - y_], 0, 1); bc /= bc.sum(1)[:, None]
        rows = np.repeat(np.arange(len(k)), 9); cols = (f[h[k]][:, :, None] * 3 + np.arange(3)).reshape(-1); M_ = coo_matrix(((bc[:, :, None] * nn[:, None, :]).reshape(-1), (rows, cols)), shape=(len(k), 3 * len(q))); reg = np.full(3 * len(q), np.sqrt(len(k) / len(q)) * .35); reg[np.repeat(h_, 3)] = 1e4
        q = q + lsqr(sv([M_, coo_matrix((reg, (np.arange(3 * len(q)),) * 2))]).tocsr(), np.r_[r[k], reg * (q0 - q).ravel() * .3], iter_lim=300)[0].reshape(-1, 3); m = np.linalg.norm(q - q0, axis=1); q = q0 + (q - q0) * np.minimum(1, cap / np.maximum(m, 1e-6))[:, None]
    return u, f, q
def importance(k, q, f):
    c = q[f].mean(1); x, y, z = c.T; w = np.ones(len(f)); m = MATS[k]; w[m == 'Lining'] = .12
    if k == 'Doublet': fan = np.bincount(f.ravel(), minlength=len(q)) >= 12; w[fan[f].any(1) & (m == 'Lining')] = .05; w[m == 'Gold'] = 2.
    if k == 'Robe': w[(m == 'Lining') & (z > 390)] = .02; w[(m != 'Lining') & (z < 420)] = 2.
    if k.endswith('Boot'): w[z > 400] = .05; w[z < 8] = .3
    if k.endswith('Palm'): w[z > pos[k[0] + '_Hand'][2] + 50] = .04
    if k == 'Face': w[z < 1425] = .1; fr = (y < -60) & (z > 1490); w[fr] = 2.5; w[(np.abs(x) > .0865 * 1000) & (y > -45) & (y < 35) & (z > 1555) & (z < 1655)] = 2.; w[(z > 1655) & (y > -90)] = .05; w[(np.abs(x) < 24) & (y < -130) & (z > 1560) & (z < 1625)] = 4.
    if k == 'Cap': n = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); w[(n[:, 2] < 0) & (np.hypot(x, y + 40) < 75)] = .05
    if k == 'Belt': n = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); w[(n[:, 0] * x + n[:, 1] * (y + 27)) < 0] = .05
    return w
def locks(k, q, lv):
    l = np.zeros(len(q), bool)
    if k.endswith('Palm') and lv < 3:                      # finger and thumb tips
        wn = np.array(names)[WF[np.flatnonzero(lab == k)].argmax(1)]
        for t in [f'{k[0]}_Finger{i}2' for i in range(4)] + [f'{k[0]}_Thumb2']: s = np.flatnonzero(wn == t); l[s[q[s, 2].argmin()]] = True
    if k == 'Face' and lv < 3: l[q[:, 1].argmin()] = True; [l.__setitem__(np.argmax(s * q[:, 0]), True) for s in (-1, 1)]
    if k.endswith('Boot'): l[q[:, 1].argmin()] = True
    return l
B1 = dict(Face=930, LEye=36, REye=36, Crop=150, Cap=120, Doublet=800, Robe=430, R_Palm=370, L_Palm=370, R_Boot=130, L_Boot=130, Collar=84, Binding=96, Belt=70, Purse=56, Flap=44, Latch=20, Stud=14, Tab1=16, Loop=24, Tail=20, Buckle=40); B1['Tab-1'] = 16
B2 = dict(Face=350, LEye=12, REye=12, Crop=56, Cap=52, Doublet=370, Robe=200, R_Palm=140, L_Palm=140, R_Boot=58, L_Boot=58, Collar=36, Binding=48, Belt=36, Purse=28, Flap=24, Latch=10, Tab1=8, Tail=12); B2['Tab-1'] = 8
B3 = dict(Face=170, LEye=6, REye=6, Crop=36, Cap=32, Doublet=226, Robe=130, R_Palm=72, L_Palm=72, R_Boot=34, L_Boot=34, Collar=24, Binding=32, Belt=22, Purse=22, Flap=16, Tail=8)
S0 = dict(Face=130, Crop=40, Cap=44, Doublet=340, Robe=180, R_Palm=130, L_Palm=130, R_Boot=56, L_Boot=56, Binding=30, Belt=24, Purse=30)
mul = lambda b, k: {a: max(8, int(c * k)) for a, c in b.items()}
SPEC = dict(lod1=(B1, 4., 1), lod2=(B2, 9., 2), lod3=(B3, 14., 3), shadow0=(S0, 0, 2), shadow1=(mul(S0, .84), 0, 2), shadow2=(mul(S0, .50), 0, 3), shadow3=(mul(S0, .29), 0, 3), club1=(dict(Club=190), 2., 1), club2=(dict(Club=94), 4., 2), club3=(dict(Club=46), 6., 3))
FALL = np.concatenate([nM['Death'], nM['Dead'][:1]])
def lift(q, w, least=.4):                                  # no corner under the floor in Death or as a corpse
    q = q.copy(); most = 0
    for _ in range(4):
        for m in FALL:
            B = np.einsum('vj,jab->vab', w, m[:, :3, :3]); z = np.einsum('vj,jb,vjb->v', w, m[:, 2, :3], q[:, None] - BP[None]) + w @ m[:, 2, 3]; k = np.flatnonzero(z < least)
            if len(k): most = max(most, least - z[k].min()); q[k] += np.linalg.solve(B[k], np.c_[0 * k, 0 * k, least - z[k]][:, :, None])[:, :, 0]
    return q, most
def inside(q, f, V1, F1, deep=2.):                         # a shadow mesh stays behind its colour level, or it throws spots on the figure
    q0 = q.copy(); b = np.vstack([np.random.default_rng(3).dirichlet((1, 1, 1), 16), np.eye(3)])
    for _ in range(25):
        X = np.einsum('sk,fkc->fsc', b, q[f]).reshape(-1, 3); d, h = fast.nearest(X * .001, V1 * .001, F1, .12); t = V1[F1[np.maximum(h, 0)]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; r = ((X - t[:, 0]) * n).sum(1); ds = (np.where(r > 0, 1, -1) * np.abs(d) * 1000).reshape(len(f), -1) + deep; push = np.zeros_like(q); wt = np.zeros(len(q))
        if not (ds > deep + 2).any(): break
        fi, si = np.nonzero(ds > 0)
        for c in range(3): m = b[si, c] * ds[fi, si]; np.add.at(push, f[fi, c], -n.reshape(len(f), -1, 3)[fi, si] * m[:, None]); np.add.at(wt, f[fi, c], b[si, c])
        q = q + push / np.maximum(wt, 1e-6)[:, None] * .6; m = np.linalg.norm(q - q0, axis=1); q = q0 + (q - q0) * np.minimum(1, 18 / np.maximum(m, 1e-6))[:, None]
    print('   shadow outside its colour level mm: 99 % of points', np.percentile(ds - deep, 99).round(1), 'worst', (ds - deep).max().round(1)); return q
def normals_of(q, f):
    t = q[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); N = np.zeros_like(q)
    for k in range(3): u, w = t[:, (k + 1) % 3] - t[:, k], t[:, (k + 2) % 3] - t[:, k]; np.add.at(N, f[:, k], fn * np.arccos(np.clip((u * w).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) + 1e-12), -1, 1))[:, None])
    l = np.linalg.norm(N, axis=1); bad = l < .15; one = np.zeros_like(q); o = np.argsort(np.linalg.norm(n, axis=1)); [one.__setitem__(f[o, k], fn[o]) for k in range(3)]; N[bad] = one[bad]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
def level(name):
    B_, cap, lv = SPEC[name]; vs, fs, ws, ids, at = [], [], [], [], 0
    for k, v, f, m, *_ in parts_:
        q, f = np.array(v, float), np.array(f); n = len(q); club = k == 'Club'; w = None if club else WF[at:at + n]; at += n
        if k not in B_: continue
        g, alive, err = collapse(q, f, w, B_[k], importance(k, q, f), locks(k, q, lv)); hold = np.zeros(n, bool)
        if k == 'Face': hold = q[:, 2] < 1440
        if k.endswith('Boot'): hold = q[:, 2] < 6
        u, h, p = fit(g, q, q, f, cap, hold) if cap else (lambda u_, i_: (u_, i_.reshape(-1, 3), q[u_]))(*np.unique(g, return_inverse=True)); fs.append(h + sum(map(len, vs))); vs.append(p); ws.append(np.zeros((len(u), len(names))) if club else w[u]); ids += [k] * len(h)
        if len(h) > B_[k] * 1.15 + 4: print('  ', name, k, 'stopped at', len(h), 'instead of', B_[k])
    q, f, w = np.vstack(vs), np.vstack(fs), np.vstack(ws)
    if name[0] != 'c':
        if name[0] == 's':
            i = int(name[-1])
            if i: z = np.load(LD / f'lod{i}.npz'); V1, F1 = z['v'] * 1000, z['f']
            else: V1, F1 = V, F
            q = inside(q, f, V1, F1)
        q, up = lift(q, w); print('  ', name, 'raised over the floor by at most mm', round(float(up), 1)); assert np.allclose(w.sum(1), 1, atol=1e-4) and (w > 0).sum(1).max() <= 4
    ar = np.linalg.norm(np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]), axis=1); keep = ar > 1e-2; f = f[keep]; ids = np.array(ids)[keep]; np.savez(LD / f'{name}.npz', v=q * .001, f=f, w=w, n=normals_of(q, f), ids=ids); print('LEVEL', name, len(f), dict(Counter(ids.tolist())), flush=True)
if __name__ == '__main__':
    for n_ in PLAN or list(SPEC): level(n_)
