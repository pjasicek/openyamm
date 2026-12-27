"""skyparts.py [step=1] <name=folder:LEVEL:count[:fit[:lip]]> ...: sky.py on the collapses: true see-through pixels inside the outline, at the size LOD3 is shown, by the part whose inside is met first; eight sides from eye height"""
import sys; specs = [a for a in sys.argv[1:] if not a.startswith('step=')]; step = ([int(a[5:]) for a in sys.argv[1:] if a.startswith('step=')] or [1])[0]; sys.argv = sys.argv[:1]
import numpy as np; from collections import Counter; import lods as L; from lods import *; from scipy import ndimage
c = np.load(P / 'work/frozen/clips.npz'); H = g['head']; clips = sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}); cell = 1 / 46; TORSO = ('mail', 'sash', 'belly', 'under', 'belt', 'trunks', 'collar', 'rag', 'straps', 'plate', 'tasset_L', 'tasset_R', 'arm_L', 'arm_R', 'thigh')
def level(spec):
    d, k, n, *o = spec.split(':'); L.W = P / d; LV[k] = (int(n), LV[k][1]); (v, f, _, _, w, src), = got(k); pt = PT[src]; v = fitted(k, v, f, pt) if 'fit' in o else v
    L.n0 = len(f)
    if 'lip' in o: L.LIP = json.loads(o[o.index('lip') + 1].replace(';', ':')) if len(o) > o.index('lip') + 1 else L.LIP; v, w, f, src = L.lip(v, w, f, src); pt = PT[src]
    return v, w[:, :WT.shape[1]], f, pt
if __name__ == '__main__':
    for s in specs:
        nme, q = s.split('=', 1); v, w, f, pt = level(q); by = Counter(); sp = Counter(); big = []; tot = 0; nf = 0; pk = 0; per = Counter()
        for k in clips:
            R, p = c[k + '|R'], c[k + '|p']
            for fr in range(0, len(R), step):
                nf += 1; J = R[fr].shape[0]; Tm = p[fr] - np.einsum('jab,jb->ja', R[fr], H); X = np.einsum('vj,vja->va', w[:, :J], np.einsum('jab,vb->vja', R[fr], v) + Tm); T = bvh.Tree(X, f); fn = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]])
                for az in range(0, 360, 45):
                    z_, e_ = np.radians(az), np.radians(5); D = np.array([np.sin(z_) * np.cos(e_), np.cos(z_) * np.cos(e_), -np.sin(e_)]); u = nrm(np.cross(D, [0, 0, 1.])); w_ = np.cross(u, D); a, b = X[f].reshape(-1, 3) @ u, X[f].reshape(-1, 3) @ w_; gx, gy = np.meshgrid(np.arange(a.min() - 2 * cell, a.max() + 2 * cell, cell), np.arange(b.min() - 2 * cell, b.max() + 2 * cell, cell)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w_ + D * ((X[f].reshape(-1, 3) @ D).min() - .1); n = len(O); lipf = np.zeros(n, bool); poke = np.zeros(n, bool); first = np.full(n, -1); solid = np.zeros(n, bool); live = np.arange(n); off = np.zeros(n)
                    for _ in range(40):
                        t, h, _x = T.trace(O[live] + D * off[live][:, None], np.tile(D, (len(live), 1)), 9., 0); m = h >= 0; live, t, h = live[m], t[m], h[m]
                        if not len(live): break
                        new = first[live] < 0; first[live[new]] = h[new]; fro = (fn[h] @ D) <= 0; il = h >= L.n0; poke[live[fro & ~il & lipf[live]]] = 1; lipf[live[fro & il]] = 1; fro &= ~il; solid[live[fro]] = 1; off[live] += t + 1e-4; live = live[~fro]
                    pk += int(poke.sum()); I = ((first >= 0) & ~solid & ~lipf).reshape(gx.shape); al = ndimage.binary_fill_holes((solid | lipf).reshape(gx.shape) | I); hull = ndimage.binary_erosion(al, np.ones((3, 3))); I &= hull; lab_, m = ndimage.label(I, np.ones((3, 3))); fl = first.reshape(gx.shape)
                    for i in range(1, m + 1):
                        y, x = np.where(lab_ == i); q_ = PN[Counter(pt[fl[y, x]].tolist()).most_common(1)[0][0]]; by[q_] += len(y); sp[q_] += 1; per[k] += len(y); tot += len(y); big.append((len(y), k, fr, az, q_))
        big.sort(reverse=True); print(f'{nme}: {len(f)} triangles, lip in front of other faces {pk} px, {nf} frames, sky pixels {tot}, spots {sum(sp.values())}; TORSO pixels {sum(by[q] for q in TORSO)} spots {sum(sp[q] for q in TORSO)} of 3+ {sum(b[0] > 2 and b[4] in TORSO for b in big)}, of 6+ {sum(b[0] > 5 and b[4] in TORSO for b in big)}; pixels/spots by part', {q: (n, sp[q]) for q, n in by.most_common(14)}, 'largest', big[:6], flush=True)
