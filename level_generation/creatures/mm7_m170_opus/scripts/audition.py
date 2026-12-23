"""audition.py <out> <donor:clip> ...: donor clips on our bare body -> work/<out>.npz for strip.py."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import rt
r = rt.Rig('work/aud_rig.npz'); D = {}; out = {}
for a in sys.argv[2:]:
    n, c = a.split(':'); D.setdefault(n, rt.Donor(r, n)); R, root, t = D[n].get(c); p = r.fk(R, root); lo = r.skin(R[:1], p[:1])[..., 2].min(); p[..., 2] -= lo; k = f'{n}~{c}'; out[k + '|R'], out[k + '|p'] = R, p; h = p[:, r.ix['B_L_Hand']]; h2 = p[:, r.ix['B_R_Hand']]; f = lambda q: np.linalg.norm(np.diff(q, axis=0), axis=1) * 30
    print(k, round(t[-1], 2), 's; hand speed peak L', f(h).max().round(1), 'at', round(f(h).argmax() / 30, 2), 'R', f(h2).max().round(1), 'at', round(f(h2).argmax() / 30, 2))
np.savez_compressed(rt.P / f'work/{sys.argv[1]}.npz', **out)
