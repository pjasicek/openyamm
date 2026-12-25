"""audition.py <out> <donor:clip[:m]> ...: donor clips on our clothed game mesh (m = mirrored) -> work/<out>.npz for strip.py"""
import sys
import numpy as np
import rt, grip as GR
r = rt.Rig('work/rig.npz'); D = {}; out = {}
for a in sys.argv[2:]:
    n, c, *m = a.split(':'); D[n] = D.get(n) or rt.Donor(r, n); R, root, t = D[n].get(c, mirror=bool(m)); p = r.fk(R, root); lo = r.skin(R[:1], p[:1])[..., 2].min(); p[..., 2] -= lo; k = f'{n}~{c}' + ('~m' if m else ''); KR, Kp = GR.in_hand(R, p); out[k + '|R'], out[k + '|p'], out[k + '|KR'], out[k + '|Kp'] = R, p, KR, Kp; h = p[:, r.ix['B_L_Hand']]; h2 = p[:, r.ix['B_R_Hand']]; f = lambda q: np.linalg.norm(np.diff(q, axis=0), axis=1) * 30
    print(k, round(t[-1], 2), 's; hand speed peak L', f(h).max().round(1), 'at', round(f(h).argmax() / 30, 2), 'R', f(h2).max().round(1), 'at', round(f(h2).argmax() / 30, 2))
np.savez(rt.P / f'work/{sys.argv[1]}.npz', **out)
