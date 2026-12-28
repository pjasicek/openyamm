"""audition.py <out> <key[:m]> ...: donor clips on our clothed game mesh (m = mirrored) -> work/<out>.npz for strip.py"""
import sys
import numpy as np
import json, rt; K = json.loads((rt.P / 'work/donor_clips.json').read_text())
r = rt.Rig('work/rig.npz'); D = {}; out = {}
for a in sys.argv[2:]:
    k_, *m = a.split(':'); n, c = K[k_]; D[n] = D.get(n) or rt.Donor(r, n); R, root, t = D[n].get(c, mirror=bool(m)); p = r.fk(R, root); lo = r.skin(R[:1], p[:1])[..., 2].min(); p[..., 2] -= lo; k = k_ + ('~m' if m else ''); out[k + '|R'], out[k + '|p'] = R, p; h = p[:, r.ix['B_L_Hand']]; h2 = p[:, r.ix['B_R_Hand']]; f = lambda q: np.linalg.norm(np.diff(q, axis=0), axis=1) * 30
    print(k, round(t[-1], 2), 's; hand speed peak L', f(h).max().round(1), 'at', round(f(h).argmax() / 30, 2), 'R', f(h2).max().round(1), 'at', round(f(h2).argmax() / 30, 2))
np.savez(rt.P / f'work/{sys.argv[1]}.npz', **out)
