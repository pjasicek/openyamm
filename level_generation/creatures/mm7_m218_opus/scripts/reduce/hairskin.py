"""hairskin.py <LODW folder>=<budgets JSON> ...: share of the rays (1.5 mm apart, 24 directions around, 3 heights) that hit skin although hair lies within 25 mm behind it and most neighbours are hair: scalp dots in the hair. Rest pose: hair and skull follow the head joint. LOD0 is the reference."""
import json, os, sys; jobs = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus/scripts')
import lods as L, bvh, numpy as np; from scipy.ndimage import uniform_filter; from skin import load
P = L.P; hairs = ('hair', 'band')
def test(v, f, lb):
    hf = np.isin(lb, hairs); keep = v[f].mean(1)[:, 2] > 1.44; l = lb[keep]; rays = []; m = np.array([0, .01, 1.60]); n = 140; g = (np.arange(n) - n / 2) * .0015; dots = tot = 0; worst = (0,)
    for up in (-.2, .15, .6):
        for a in np.arange(0, 360, 15):
            d = -np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), up]); d /= np.linalg.norm(d); s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s); t = np.cross(s, d); O = (m - d + g[None, :, None] * s + g[:, None, None] * t).reshape(-1, 3); D = np.tile(d, (len(O), 1)); rays.append((O, D, int(a), up))
    T = bvh.Tree(v, f[keep]); A = [T.trace(O, D, 2., 0)[:2] for O, D, _, _ in rays]; T = bvh.Tree(v, f[hf]); B = [T.trace(O, D, 2., 0)[:2] for O, D, _, _ in rays]      # one tree at a time
    for (z, h), (zh, hh), (_, _, a, up) in zip(A, B, rays):
        sk = (h >= 0) & (l[np.maximum(h, 0)] == 'skin'); hr = (h >= 0) & np.isin(l[np.maximum(h, 0)], hairs); near = uniform_filter(hr.reshape(n, n).astype(float), 21).ravel() > .6; dot = sk & near & (hh >= 0) & (zh - z < .025); dots += dot.sum(); tot += hr.sum(); worst = max(worst, (int(dot.sum()), int(a), up))
    return dots, tot, worst
print('LOD0', *test(L.V, L.F, L.lab))
for j in jobs:
    w, b = j.split('=', 1)
    for k, n in json.loads(b).items():
        L.W = P / w; L.LV[k] = (n, L.LV[k][1]); V, F, B = [], [], []; o = 0
        nb = int((~L.HEADF).sum())
        for i, (v, f, _, _, _, s) in enumerate(L.got(k)): V.append(v); F.append(f + o); o += len(v); B.append(L.lab[s + (nb if i == 1 and s.max() < len(L.F) - nb else 0)])
        print(w, k, n, *test(np.vstack(V), np.vstack(F), np.concatenate(B)), flush=True)
