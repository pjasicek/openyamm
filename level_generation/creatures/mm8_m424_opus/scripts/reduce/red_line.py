"""red_line.py <in> <out>: scripts/line.py with the lifts and the twin limits of env RED ("LIFT3": {...}, "LIFT2": {...}, "notwin2": {part prefix: height below which the part gets no twin}, "notwin3")."""
import json, os, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts'), str(Path(__file__).resolve().parent)]; cfg = json.loads(Path(os.environ['RED']).read_text()); s = (P / 'scripts/line.py').read_text().replace('Path(__file__)', f"Path({str(P / 'scripts/line.py')!r})")
a = "        J = I[pick]; tot"; assert a in s
s = s.replace(a, "        cy = t[:, :, 1].mean(1)\n        for _n, _h in CFG.get('notwin' + m['name'][-1], {}).items(): pick &= ~(np.char.startswith(lab.astype(str), _n) & (cy < _h))\n" + a); b = "for m in d['meshes']:\n    if 'Shadow'"; assert b in s
fitc = "        lab = fpt.far(X, I); up = np.zeros(len(X))"; assert fitc in s
s = s.replace(fitc, "        lab = fpt.far(X, I); X = FIT(m['name'][-1], X, I, lab, at); t = X[I]; up = np.zeros(len(X))")
def FIT(lv, X, I, lab, at):
    """every part's vertices onto LOD0's outer surface of the same part; a vertex shared by two parts takes the mean"""
    if lv not in cfg.get('fit', ''): return X
    import numpy as np, fit, farparts as g; from scipy.spatial import cKDTree; S = np.zeros_like(X); n = np.zeros(len(X)); lt = g.light(); say = []
    for q in np.unique(lab.astype(str)):
        if q.startswith('Eye') or q in cfg.get('nofit' + lv, []): continue
        f = I[lab.astype(str) == q]; k = (g.fp.astype(str) == q) & ~g.IN
        if len(f) < 4 or k.sum() < 4: continue
        # only the surface the far level still has: hidden skin and shirt were left out before the collapse
        T = g.V[g.F[k]]; c = T.mean(1); d = cKDTree(X[f].reshape(-1, 3)).query(c)[0]; hid = (lt[k] < .12) & (d > .06); x0, x, a, b = fit.fit(X, f, T[~hid], stiff=cfg.get('stiff', .15)); u = np.unique(f); j = cKDTree(x0).query(X[u])[1]; S[u] += x[j]; n[u] += 1; say.append('%s %.1f->%.1f' % (q, 1000 * a, 1000 * b))
    Y = np.where(n[:, None] > 0, S / np.maximum(n, 1)[:, None], X); low = X[:, 1] < .015; Y[low, 1] = X[low, 1]; so = np.unique(I[np.char.endswith(lab.astype(str), '_sole')]); so = so[X[so, 1] < .022]; Y[so, 1] = 0.; print('FIT LOD' + lv, 'moved mm mean %.1f max %.1f' % tuple(1000 * z(np.linalg.norm(Y - X, axis=1)) for z in (np.mean, np.max)), 'distance to LOD0 mm:', '; '.join(say)); return Y
s = s.replace(b, "[LIFTS[k].update(CFG.get('LIFT' + k, {})) for k in '23']\n" + b); assert 'if up.any():' in s; s = s.replace('if up.any():', 'if up.any() or CFG.get("fit"):'); exec(compile(s, 'line.py', 'exec'), dict(__name__='__main__', CFG=cfg, FIT=FIT))
