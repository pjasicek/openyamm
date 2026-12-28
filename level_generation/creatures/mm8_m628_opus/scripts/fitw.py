"""Weights (and hidden pull-in) of the breeches in the boot cuff and of the torn hem, searched against every frame of all clips: fitw.py cuff|hem -> prints and writes work/fit_<x>.json, read by panelfix.py"""
import sys, json; WHAT = sys.argv[1]; sys.argv = [sys.argv[0], 'none']
src = open(__file__.replace('fitw.py', 'panel.py')).read().rsplit('main()', 1)[0]; exec(compile(src, 'panel.py', 'exec'))
import fitshape as FS
CL_ = ['Death', 'Hit', 'Walk', 'Run', 'Attack', 'Fidget']; D = {c: np.load(P / f'work/fin_{c}.npz') for c in CL_}; T, C_ = (IX['B_R_Thigh'], IX['B_R_Calf']) if WHAT == 'cuff' else (IX['B_L_Thigh'], IX['B_L_Calf'])
A = {}
for c in CL_:
    R, p = D[c]['R'], D[c]['p']; A[c] = [(np.einsum('nab,cb->nac', R[:, j], BR[j]), p[:, j], B[j]) for j in (T, C_)]
def pose(c, i, v, w): (M0, p0, b0), (M1, p1, b1) = A[c]; return (1 - w)[None, :, None] * (np.einsum('nab,vb->nva', M0, v - b0) + p0[:, None]) + w[None, :, None] * (np.einsum('nab,vb->nva', M1, v - b1) + p1[:, None])
def legw(i): return W[i, C_] / np.maximum(W[i, C_] + W[i, T], 1e-6)
own = lambda n: np.unique(fs(*n))
if WHAT == 'cuff':
    ia, ib = own(('Breeches.R',)), own(('Boot.shaft',)); fa, fb = fs('Breeches.R'), fs('Boot.shaft')
    ia = ia[V[ia, 2] < .80]; fa = fa[np.isin(fa, ia).all(1)]
else: ia, ib = own(('Breeches.L', 'Lining.breeches')), own(('Bone.tibia.L', 'Bone.fibula.L', 'Bone.patella.L')); ia = ia[V[ia, 2] < .80]; fa = fs('Breeches.L', 'Lining.breeches'); fa = fa[np.isin(fa, ia).all(1)]; fb = fs('Bone.tibia.L', 'Bone.fibula.L')
if WHAT == 'cuff': side = lambda q: unit((q - [-.085, 0, 0])[..., :2]); same = side(np.r_[V[ia], V[fa].mean(1)]) @ side(V[fb].mean(1)).T > .3      # the same side of the leg: a ray across the folded knee is no fault
def run(x, full=False):
    v = V.copy(); w = np.zeros(len(V)); al = np.r_[ia, ib]; w[al] = legw(al); FS.apply(WHAT, x, v, w, ia, ib); out = {}
    for c in CL_:
        q = pose(c, al, v[al], w[al]); n = len(q); r = []
        for f in range(n):
            y = np.zeros((len(V), 3)); y[al] = q[f]
            if WHAT == 'cuff':
                t = y[fb]; fn = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); ta = y[fa]; na = np.cross(ta[:, 1] - ta[:, 0], ta[:, 2] - ta[:, 0]); nv = np.zeros((len(V), 3)); np.add.at(nv, fa.ravel(), np.repeat(na, 3, 0)); o = np.r_[y[ia], ta.mean(1)]; no = unit(np.r_[nv[ia], na]); k = ((o > t.min((0, 1)) - .03) & (o < t.max((0, 1)) + .03)).all(1); h, i = rays(o[k], -no[k], t, .05); ok = np.isfinite(h) & (h > .001) & ((fn[i] * no[k]).sum(1) > .3) & same[k][np.arange(k.sum()), i]; r.append(h[ok].max() * 1000 if ok.any() else 0.)
            else: r.append(cross(y, fa, fb)[0])
        out[c] = np.array(r)
    cost = sum((np.maximum(z - 2, 0) ** 1.5).mean() + .8 * z.max() for z in out.values()) + FS.price(WHAT, x)
    return (cost, out) if full else cost
x0, step, lim = FS.start(WHAT); x0 = np.array(x0, float); step = np.array(step, float); lo, hi = np.array(lim, float).T; best, o = run(x0, True); print('start', round(best, 1), {c: round(float(z.max())) for c, z in o.items()}, flush=True); rg = np.random.default_rng(4); import time; t0 = time.time()
from multiprocessing import Pool
if __name__ == '__main__':
    with Pool(6) as pool:
        while time.time() - t0 < 110:
            X = np.clip(x0 + rg.normal(size=(18, len(x0))) * step * (rg.random((18, len(x0))) < .5), lo, hi); r = pool.map(run, list(X)); i = int(np.argmin(r))
            if r[i] < best: best, x0 = r[i], X[i]; step *= 1.05
            else: step *= .93
    b, o = run(x0, True); print('end', round(b, 1), {c: (round(float(z.max())), int(z.argmax()), int((z > 6).sum())) for c, z in o.items()}, x0.round(3).tolist()); (P / f'work/fit_{WHAT}.json').write_text(json.dumps(x0.round(4).tolist()))
